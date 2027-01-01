import math
import sys

from queries.overview import (
    GLOBAL_KPI_QUERY,
    RISK_BY_AGE_QUERY,
    RISK_BY_DURATION_QUERY,
    RISK_BY_PURPOSE_QUERY,
    RISK_HEATMAP_QUERY,
)

from services.data_loader import load_data

from services.model_evaluation_service import (
    get_model_evaluation,
    get_dataset_split,
    get_segment_evaluation,
)

from services.olap_service import (
    get_dimension_members,
)


def main():

    print("=" * 70)
    print("VALIDATION DES SERVICES DASHBOARD SNAPSHOT")
    print("=" * 70)

    # TEST 1 - Indicateurs globaux

    print("\nTEST 1 - Indicateurs globaux")

    df = load_data(GLOBAL_KPI_QUERY)

    assert df.shape == (1, 9)

    row = df.iloc[0]

    assert row["credit_count"] == 1000
    assert row["credit_amount"] == 3271258
    assert row["actual_risk"] == 300
    assert row["predicted_risk"] == 635

    assert math.isclose(
        row["actual_rate"], 0.30
    )

    assert math.isclose(
        row["predicted_rate"], 0.635
    )

    print(df.T.to_string())
    print("SUCCES")

    # TEST 2 - Analyse par age

    print("\nTEST 2 - Analyse par age")

    df = load_data(RISK_BY_AGE_QUERY)

    assert len(df) == 5
    assert "age_band" in df.columns
    assert df["credit_count"].sum() == 1000

    print(df.to_string(index=False))
    print("SUCCES")

    # TEST 3 - Analyse par duree

    print("\nTEST 3 - Analyse par duree")

    df = load_data(RISK_BY_DURATION_QUERY)

    assert len(df) == 3
    assert "duration_group" in df.columns

    assert df["credit_count"].tolist() == [
        359, 554, 87
    ]

    print(df.to_string(index=False))
    print("SUCCES")

    # TEST 4 - Analyse par objet

    print("\nTEST 4 - Analyse par objet")

    df = load_data(RISK_BY_PURPOSE_QUERY)

    assert len(df) == 5
    assert "purpose_category" in df.columns
    assert df["credit_count"].sum() == 1000
    assert df["credit_amount"].sum() == 3271258

    print(df.to_string(index=False))
    print("SUCCES")

    # TEST 5 - Heatmap

    print("\nTEST 5 - Heatmap")

    df = load_data(RISK_HEATMAP_QUERY)

    assert len(df) == 15
    assert "age_band" in df.columns
    assert "duration_group" in df.columns
    assert df["credit_count"].sum() == 1000
    assert df["actual_risk"].sum() == 300

    print(df.to_string(index=False))
    print("SUCCES")

    # TEST 6 - Evaluation du modele

    print("\nTEST 6 - Evaluation du modele")

    df = get_model_evaluation()

    assert df.shape == (1, 15)

    row = df.iloc[0]

    assert row["credit_count"] == 200
    assert row["tp"] == 53
    assert row["tn"] == 67
    assert row["fp"] == 73
    assert row["fn"] == 7
    assert row["error_cost"] == 108

    assert math.isclose(
        row["accuracy"], 0.60
    )

    assert math.isclose(
        row["precision"], 53 / 126
    )

    assert math.isclose(
        row["recall"], 53 / 60
    )

    assert math.isclose(
        row["f1_score"], 106 / 186
    )

    assert math.isclose(
        row["average_cost"], 0.54
    )

    print(df.T.to_string())
    print("SUCCES")

    # TEST 7 - Repartition Train / Test

    print("\nTEST 7 - Repartition Train / Test")

    df = get_dataset_split()

    splits = dict(zip(
        df["dataset_split"],
        df["credit_count"],
    ))

    assert splits == {
        "test": 200,
        "train": 800,
    }

    print(df.to_string(index=False))
    print("SUCCES")

    # TEST 8 - Evaluation par segment

    print("\nTEST 8 - Evaluation par segment")

    expected = {
        "age": 5,
        "duration": 3,
        "purpose": 5,
        "checking": 4,
    }

    for dimension, count in expected.items():

        df = get_segment_evaluation(dimension)

        assert len(df) == count
        assert "segment" in df.columns
        assert df["credit_count"].sum() == 200
        assert df["tp"].sum() == 53
        assert df["tn"].sum() == 67
        assert df["fp"].sum() == 73
        assert df["fn"].sum() == 7
        assert df["error_cost"].sum() == 108

        print(
            f"{dimension} : "
            f"{count} segments - SUCCES"
        )

    # TEST 9 - Independance de SSAS

    print("\nTEST 9 - Independance de SSAS")

    assert len(get_dimension_members("age")) == 5

    assert "clr" not in sys.modules

    assert (
        "services.ssas_connection"
        not in sys.modules
    )

    print("Aucune connexion SSAS chargee")
    print("Aucune dependance ADOMD.NET chargee")
    print("SUCCES")

    print("\n" + "=" * 70)
    print("VALIDATION : 9/9")
    print("=" * 70)


if __name__ == "__main__":
    main()