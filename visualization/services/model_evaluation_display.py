
import pandas as pd

from services.formatting import (
    format_number,
    format_percent,
)


# ==================================================
# 1. Libellés
# ==================================================

EVALUATION_LABELS = {
    "credit_count": "Nombre de crédits",
    "actual_risk": "Crédits Bad réels",
    "predicted_risk": "Crédits Bad prédits",
    "correct_prediction": "Prédictions correctes",
    "tp": "Vrais positifs",
    "tn": "Vrais négatifs",
    "fp": "Faux positifs",
    "fn": "Faux négatifs",
    "accuracy": "Exactitude",
    "precision": "Précision",
    "recall": "Rappel",
    "f1_score": "F1-Score",
    "error_cost": "Coût total",
    "average_cost": "Coût moyen",
    "average_probability": "Probabilité moyenne",
}


PERCENT_MEASURES = [
    "accuracy",
    "precision",
    "recall",
    "f1_score",
    "average_probability",
]


# ==================================================
# 2. Gestion des mesures indéfinies
# ==================================================

def prepare_segment_metrics(df):

    result = df.copy()

    # La précision est indéfinie si aucun
    # crédit n'est prédit Bad.

    result.loc[
        result["tp"] + result["fp"] == 0,
        "precision",
    ] = float("nan")

    # Le rappel est indéfini si aucun
    # crédit réel n'appartient à la classe Bad.

    result.loc[
        result["tp"] + result["fn"] == 0,
        "recall",
    ] = float("nan")

    # Le F1-Score est indéfini si son
    # dénominateur est nul.

    result.loc[
        (
            2 * result["tp"]
            + result["fp"]
            + result["fn"]
        ) == 0,
        "f1_score",
    ] = float("nan")

    return result


# ==================================================
# 3. Formatage des mesures
# ==================================================

def format_evaluation_value(value, key):

    if pd.isna(value):

        return "N/D"

    if key in PERCENT_MEASURES:

        return format_percent(value)

    if key == "average_cost":

        return format_number(value, 2)

    return format_number(value)


# ==================================================
# 4. Tableau d'évaluation par segment
# ==================================================

def prepare_segment_table(
    df,
    dimension_label,
    measure_keys,
):

    result = df[
        ["segment"] + measure_keys
    ].copy()

    for key in measure_keys:

        result[key] = result[key].map(
            lambda value: format_evaluation_value(
                value,
                key,
            )
        )

    labels = {
        "segment": dimension_label,
        **EVALUATION_LABELS,
    }

    return result.rename(columns=labels)
