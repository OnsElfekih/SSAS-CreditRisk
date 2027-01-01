import json
from functools import lru_cache
from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).resolve().parents[1]
SNAPSHOT_DIR = BASE_DIR / "snapshot"


# ==================================================
# 1. Mesures physiques
# ==================================================

PHYSICAL_MEASURES = [
    "credit_count",
    "credit_amount",
    "duration_months",
    "risk_probability",
    "actual_risk",
    "predicted_risk",
    "correct_prediction",
    "tp",
    "fp",
    "tn",
    "fn",
    "error_cost",
]


# ==================================================
# 2. Mesures calculees
# ==================================================

CALCULATED_MEASURES = [
    "average_amount",
    "average_duration",
    "actual_rate",
    "predicted_rate",
    "average_probability",
    "accuracy",
    "precision",
    "recall",
    "f1_score",
    "average_cost",
]

ALL_MEASURES = (
    PHYSICAL_MEASURES + CALCULATED_MEASURES
)


# ==================================================
# 3. Chargement des fichiers JSON
# ==================================================

@lru_cache(maxsize=None)
def load_json(filename):

    path = SNAPSHOT_DIR / filename

    if not path.is_file():
        raise FileNotFoundError(
            f"Fichier Snapshot introuvable : {path}"
        )

    return json.loads(
        path.read_text(encoding="utf-8")
    )


def get_snapshot_metadata():

    return load_json("metadata.json")


def get_members_metadata():

    return load_json("members.json")


def get_hierarchies_metadata():

    return load_json("hierarchies.json")


# ==================================================
# 4. Chargement des donnees
# ==================================================

@lru_cache(maxsize=1)
def _load_snapshot_data():

    metadata = get_snapshot_metadata()

    path = SNAPSHOT_DIR / "cube_data.csv"

    df = pd.read_csv(
        path,
        dtype=str,
        keep_default_na=False,
        encoding="utf-8",
    )

    expected_shape = (
        metadata["row_count"],
        metadata["column_count"],
    )

    if df.shape != expected_shape:

        raise ValueError(
            f"Dimensions incorrectes : {df.shape}"
        )

    if df.columns.tolist() != metadata["columns"]:

        raise ValueError(
            "Colonnes Snapshot incompatibles."
        )

    for column, dtype in metadata[
        "column_types"
    ].items():

        if dtype in ("int64", "float64"):

            df[column] = pd.to_numeric(
                df[column],
                errors="raise",
            ).astype(dtype)

    return df


def load_snapshot_data():

    return _load_snapshot_data().copy()


def clear_snapshot_cache():

    _load_snapshot_data.cache_clear()
    load_json.cache_clear()


# ==================================================
# 5. Division securisee
# ==================================================

def safe_divide(numerator, denominator):

    if (
        pd.isna(numerator)
        or pd.isna(denominator)
        or denominator == 0
    ):
        return float("nan")

    return float(numerator / denominator)


# ==================================================
# 6. Calcul des mesures
# ==================================================

def calculate_measures(df):

    if df.empty:

        return {
            key: float("nan")
            for key in ALL_MEASURES
        }

    values = {}

    # Agregation des mesures physiques

    for key in PHYSICAL_MEASURES:

        value = df[key].sum()

        if key == "risk_probability":

            values[key] = float(value)

        else:

            values[key] = int(value)

    count = values["credit_count"]

    # Volume et montant

    values["average_amount"] = safe_divide(
        values["credit_amount"],
        count,
    )

    values["average_duration"] = safe_divide(
        values["duration_months"],
        count,
    )

    # Risque

    values["actual_rate"] = safe_divide(
        values["actual_risk"],
        count,
    )

    values["predicted_rate"] = safe_divide(
        values["predicted_risk"],
        count,
    )

    values["average_probability"] = safe_divide(
        values["risk_probability"],
        count,
    )

    # Evaluation du modele

    values["accuracy"] = safe_divide(
        values["correct_prediction"],
        count,
    )

    values["precision"] = safe_divide(
        values["tp"],
        values["tp"] + values["fp"],
    )

    values["recall"] = safe_divide(
        values["tp"],
        values["tp"] + values["fn"],
    )

    precision = values["precision"]
    recall = values["recall"]

    values["f1_score"] = safe_divide(
        2 * precision * recall,
        precision + recall,
    )

    values["average_cost"] = safe_divide(
        values["error_cost"],
        count,
    )

    return values


# ==================================================
# 7. Filtrage des donnees
# ==================================================

def filter_snapshot(df, filters=None):

    filters = filters or {}

    result = df.copy()

    for column, selected_values in filters.items():

        if column not in result.columns:

            raise ValueError(
                f"Attribut inconnu : {column}"
            )

        if isinstance(selected_values, str):

            selected_values = [selected_values]

        if not selected_values:

            raise ValueError(
                f"Filtre vide : {column}"
            )

        selected_values = [
            str(value)
            for value in selected_values
        ]

        result = result[
            result[column]
            .astype(str)
            .isin(selected_values)
        ]

    return result


# ==================================================
# 8. Agregation globale ou par segment
# ==================================================

def aggregate_snapshot(
    df,
    group_columns=None,
    measure_keys=None,
):

    group_columns = list(group_columns or [])

    if measure_keys is None:

        measure_keys = ALL_MEASURES.copy()

    else:

        measure_keys = list(measure_keys)

    if not measure_keys:

        raise ValueError(
            "Selectionnez au moins une mesure."
        )

    for key in measure_keys:

        if key not in ALL_MEASURES:

            raise ValueError(
                f"Mesure inconnue : {key}"
            )

    for column in group_columns:

        if column not in df.columns:

            raise ValueError(
                f"Attribut inconnu : {column}"
            )

    if len(set(group_columns)) != len(group_columns):

        raise ValueError(
            "Attributs de regroupement dupliques."
        )

    # Agregation globale

    if not group_columns:

        values = calculate_measures(df)

        return pd.DataFrame([{
            key: values[key]
            for key in measure_keys
        }])

    # Agregation par segment

    rows = []

    grouped = df.groupby(
        group_columns,
        sort=False,
        observed=True,
        dropna=False,
    )

    for group_values, segment in grouped:

        if not isinstance(group_values, tuple):

            group_values = (group_values,)

        row = dict(
            zip(group_columns, group_values)
        )

        values = calculate_measures(segment)

        row.update({
            key: values[key]
            for key in measure_keys
        })

        rows.append(row)

    return pd.DataFrame(
        rows,
        columns=group_columns + measure_keys,
    )