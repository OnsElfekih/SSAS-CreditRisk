import json
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from config.settings import SSAS_CUBE, SSAS_DATABASE
from config.olap_catalog import DIMENSIONS
from services.ssas_connection import execute_mdx


BASE_DIR = Path(__file__).resolve().parents[1]
SNAPSHOT_DIR = BASE_DIR / "snapshot"


# ==================================================
# 1. Correspondance des attributs
# ==================================================

ATTRIBUTE_MAPPING = {
    "[$Dim_Client].[Client SK]": "client_sk",
    "[$Dim_Credit].[Credit SK]": "credit_sk",
    "[$Dim_FinancialProfile].[Financial Profile SK]":
        "financial_profile_sk",
    "[$Dim_Prediction].[Prediction SK]": "prediction_sk",
}

ATTRIBUTE_MAPPING.update({
    item["hierarchy"].replace("[Dim_", "[$Dim_", 1): key
    for key, item in DIMENSIONS.items()
})

ATTRIBUTE_MAPPING.update({
    "[$Dim_Client].[Age Group]": "age_group",
    "[$Dim_Client].[Age]": "age_exact",
    "[$Dim_Credit].[Duration Band]": "duration_band",
    "[$Dim_Credit].[Purpose]": "purpose_detail",
    "[$Dim_Prediction].[Model Version]": "model_version",
    "[$Dim_Prediction].[Decision Threshold]":
        "decision_threshold",
})


# ==================================================
# 2. Correspondance des mesures physiques
# ==================================================

MEASURE_MAPPING = {
    "[Fact Credit Risk].[Credit Count]": "credit_count",
    "[Fact Credit Risk].[Credit Amount]": "credit_amount",
    "[Fact Credit Risk].[Duration Months]": "duration_months",
    "[Fact Credit Risk].[Risk Probability]": "risk_probability",
    "[Fact Credit Risk].[Actual Risk]": "actual_risk",
    "[Fact Credit Risk].[Predicted Risk]": "predicted_risk",
    "[Fact Credit Risk].[Correct Prediction]":
        "correct_prediction",
    "[Fact Credit Risk].[TP]": "tp",
    "[Fact Credit Risk].[FP]": "fp",
    "[Fact Credit Risk].[TN]": "tn",
    "[Fact Credit Risk].[FN]": "fn",
    "[Fact Credit Risk].[Error Cost]": "error_cost",
}

COLUMN_MAPPING = {
    **ATTRIBUTE_MAPPING,
    **MEASURE_MAPPING,
}


# ==================================================
# 3. Extraction depuis SSAS
# ==================================================

def extract_snapshot():

    return_columns = ",\n        ".join(
        COLUMN_MAPPING.keys()
    )

    query = f"""
    DRILLTHROUGH MAXROWS 2000
    SELECT
        {{[Measures].[Credit Count]}} ON COLUMNS
    FROM [{SSAS_CUBE}]
    RETURN
        {return_columns}
    """

    df = execute_mdx(query)

    assert df.columns.is_unique
    assert set(df.columns) == set(COLUMN_MAPPING)

    df = df.rename(columns=COLUMN_MAPPING)

    df = df[list(COLUMN_MAPPING.values())]

    return df


# ==================================================
# 4. Normalisation des types
# ==================================================

def normalize_snapshot(df):

    df = df.copy()

    integer_columns = [
        "client_sk",
        "credit_sk",
        "financial_profile_sk",
        "prediction_sk",
        "age_exact",
        "existing_credits",
        "model_version",
        "credit_count",
        "credit_amount",
        "duration_months",
        "actual_risk",
        "predicted_risk",
        "correct_prediction",
        "tp",
        "fp",
        "tn",
        "fn",
        "error_cost",
    ]

    float_columns = [
        "risk_probability",
        "decision_threshold",
    ]

    for column in integer_columns:

        values = pd.to_numeric(
            df[column],
            errors="raise",
        )

        assert values.notna().all()
        assert (values % 1 == 0).all()

        df[column] = values.astype("int64")

    for column in float_columns:
        df[column] = pd.to_numeric(
            df[column],
            errors="raise",
        ).astype("float64")

    return df.sort_values(
        ["credit_sk", "model_version"]
    ).reset_index(drop=True)


# ==================================================
# 5. Validation des donnees
# ==================================================

def validate_snapshot(df):

    assert df.shape == (1000, 39)

    assert df.isna().sum().sum() == 0

    assert df.columns.is_unique

    assert not df.duplicated(
        ["credit_sk", "model_version"]
    ).any()

    assert df["credit_sk"].nunique() == 1000
    assert df["client_sk"].nunique() == 1000

    assert df["credit_count"].eq(1).all()

    assert df["model_version"].eq(12).all()

    assert df["decision_threshold"].sub(
        0.3182
    ).abs().lt(1e-9).all()

    assert df["risk_probability"].between(0, 1).all()

    binary_columns = [
        "actual_risk",
        "predicted_risk",
        "correct_prediction",
        "tp",
        "fp",
        "tn",
        "fn",
    ]

    for column in binary_columns:
        assert df[column].isin([0, 1]).all()

    assert df["credit_amount"].gt(0).all()
    assert df["duration_months"].gt(0).all()

    actual = df["actual_risk"]
    predicted = df["predicted_risk"]

    assert df["tp"].eq(
        (actual.eq(1) & predicted.eq(1)).astype(int)
    ).all()

    assert df["tn"].eq(
        (actual.eq(0) & predicted.eq(0)).astype(int)
    ).all()

    assert df["fp"].eq(
        (actual.eq(0) & predicted.eq(1)).astype(int)
    ).all()

    assert df["fn"].eq(
        (actual.eq(1) & predicted.eq(0)).astype(int)
    ).all()

    assert df["correct_prediction"].eq(
        df["tp"] + df["tn"]
    ).all()

    assert df["error_cost"].eq(
        5 * df["fn"] + df["fp"]
    ).all()

    assert df["actual_label"].eq(
        actual.map({0: "good", 1: "bad"})
    ).all()

    assert df["predicted_label"].eq(
        predicted.map({0: "good", 1: "bad"})
    ).all()

    assert df["outcome"].eq(
        df[["tp", "tn", "fp", "fn"]]
        .idxmax(axis=1)
        .str.upper()
    ).all()

    assert df["credit_count"].sum() == 1000
    assert df["credit_amount"].sum() == 3271258
    assert df["duration_months"].sum() == 20903
    assert df["actual_risk"].sum() == 300
    assert df["predicted_risk"].sum() == 635

    assert df["dataset_split"].value_counts().to_dict() == {
        "train": 800,
        "test": 200,
    }

    test = df[df["dataset_split"] == "test"]

    assert test["tp"].sum() == 53
    assert test["tn"].sum() == 67
    assert test["fp"].sum() == 73
    assert test["fn"].sum() == 7
    assert test["correct_prediction"].sum() == 120
    assert test["error_cost"].sum() == 108

    print("SUCCES : tous les controles sont valides.")


# ==================================================
# 6. Export des fichiers
# ==================================================

def save_snapshot(df):

    SNAPSHOT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    csv_path = SNAPSHOT_DIR / "cube_data.csv"
    metadata_path = SNAPSHOT_DIR / "metadata.json"

    df.to_csv(
        csv_path,
        index=False,
        encoding="utf-8",
        float_format="%.6f",
    )

    metadata = {
        "snapshot_version": 1,
        "source": "SSAS Multidimensional",
        "extraction_method": "MDX DRILLTHROUGH",
        "database": SSAS_DATABASE,
        "cube": SSAS_CUBE,
        "exported_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "row_count": len(df),
        "column_count": len(df.columns),
        "dimension_count": 4,
        "olap_attribute_count": 17,
        "hierarchy_count": 3,
        "physical_measure_count": 12,
        "calculated_measure_count": 10,
        "model_version": 12,
        "decision_threshold": 0.3182,
        "train_count": 800,
        "test_count": 200,
        "error_cost_formula": "5 * FN + FP",
        "columns": df.columns.tolist(),
        "column_types": {
            column: str(dtype)
            for column, dtype in df.dtypes.items()
        },
        "column_mapping": COLUMN_MAPPING,
    }

    metadata_path.write_text(
        json.dumps(
            metadata,
            indent=4,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    print("\nFichiers generes :")

    for path in [csv_path, metadata_path]:
        print(
            f"{path.name} : "
            f"{path.stat().st_size / 1024:.2f} Ko"
        )


# ==================================================
# 7. Execution principale
# ==================================================

def main():

    print("=" * 70)
    print("EXPORT DU SNAPSHOT SSAS")
    print("=" * 70)

    print("\n1. Extraction depuis SSAS")
    df = extract_snapshot()

    print(f"Lignes   : {len(df)}")
    print(f"Colonnes : {len(df.columns)}")

    print("\n2. Normalisation des types")
    df = normalize_snapshot(df)

    print("\n3. Validation des donnees")
    validate_snapshot(df)

    print("\n4. Indicateurs globaux")
    print(f"Credits : {df['credit_count'].sum()}")
    print(f"Montant : {df['credit_amount'].sum()}")
    print(f"Bad reels : {df['actual_risk'].sum()}")
    print(f"Bad predits : {df['predicted_risk'].sum()}")

    test = df[df["dataset_split"] == "test"]

    print("\n5. Indicateurs du jeu de test")

    for column in ["tp", "tn", "fp", "fn", "error_cost"]:
        print(f"{column.upper()} : {test[column].sum()}")

    print("\n6. Export des fichiers")
    save_snapshot(df)

    print("\n" + "=" * 70)
    print("EXPORT SNAPSHOT TERMINE AVEC SUCCES")
    print("=" * 70)


if __name__ == "__main__":
    main()