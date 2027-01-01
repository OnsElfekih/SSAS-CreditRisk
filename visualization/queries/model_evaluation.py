
from config.settings import SSAS_CUBE
from config.olap_catalog import DIMENSIONS


# ==================================================
# 1. Périmètre d'évaluation
# ==================================================

TEST_MEMBER = "[Dim_Prediction].[Dataset Split].&[test]"

MODEL_MEMBER = "[Dim_Prediction].[Model Version].&[12]"


# ==================================================
# 2. Mesures d'évaluation
# ==================================================

EVALUATION_MEASURES = {
    "credit_count": "[Measures].[Credit Count]",
    "actual_risk": "[Measures].[Actual Risk]",
    "predicted_risk": "[Measures].[Predicted Risk]",
    "correct_prediction": "[Measures].[Correct Prediction]",
    "tp": "[Measures].[TP]",
    "tn": "[Measures].[TN]",
    "fp": "[Measures].[FP]",
    "fn": "[Measures].[FN]",
    "accuracy": "[Measures].[Accuracy]",
    "precision": "[Measures].[Precision]",
    "recall": "[Measures].[Recall]",
    "f1_score": "[Measures].[F1 Score]",
    "error_cost": "[Measures].[Error Cost]",
    "average_cost": "[Measures].[Cout Moyen]",
    "average_probability": "[Measures].[Probabilite Moyenne]",
}


MEASURE_SET = (
    "{"
    + ", ".join(EVALUATION_MEASURES.values())
    + "}"
)


# ==================================================
# 3. Évaluation globale sur le jeu de test
# ==================================================

MODEL_EVALUATION_QUERY = f"""
SELECT
    {MEASURE_SET} ON COLUMNS

FROM [{SSAS_CUBE}]

WHERE (
    {TEST_MEMBER},
    {MODEL_MEMBER}
)
"""


# ==================================================
# 4. Répartition Train / Test
# ==================================================

DATASET_SPLIT_QUERY = f"""
SELECT
    {{[Measures].[Credit Count]}} ON COLUMNS,

    NON EMPTY
    [Dim_Prediction].[Dataset Split].[Dataset Split].Members

    DIMENSION PROPERTIES MEMBER_CAPTION

    ON ROWS

FROM [{SSAS_CUBE}]

WHERE ({MODEL_MEMBER})
"""


# ==================================================
# 5. Évaluation dynamique par segment
# ==================================================

def build_segment_evaluation_query(dimension_key):

    if dimension_key not in DIMENSIONS:

        raise ValueError("Attribut inconnu.")

    dimension = DIMENSIONS[dimension_key]

    if dimension["dimension"] == "Dim_Prediction":

        raise ValueError(
            "Sélectionnez un attribut client, "
            "crédit ou profil financier."
        )

    return f"""
    SELECT
        {MEASURE_SET} ON COLUMNS,

        NON EMPTY
        {dimension['level']}.Members

        DIMENSION PROPERTIES MEMBER_CAPTION

        ON ROWS

    FROM [{SSAS_CUBE}]

    WHERE (
        {TEST_MEMBER},
        {MODEL_MEMBER}
    )
    """
