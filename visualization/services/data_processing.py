
import pandas as pd

COLUMN_MAPPING = {
    "[Measures].[Credit Count]": "credit_count",
    "[Measures].[Credit Amount]": "credit_amount",
    "[Measures].[Actual Risk]": "actual_risk",
    "[Measures].[Predicted Risk]": "predicted_risk",
    "[Measures].[Montant Moyen]": "average_amount",
    "[Measures].[Duree Moyenne]": "average_duration",
    "[Measures].[Taux Bad Reel]": "actual_rate",
    "[Measures].[Taux Bad Predit]": "predicted_rate",
    "[Measures].[Probabilite Moyenne]": "average_probability",

    "[Dim_Client].[Age Band].[Age Band].[MEMBER_CAPTION]":
        "age_band",

    "[Dim_Credit].[Duration Group].[Duration Group].[MEMBER_CAPTION]":
        "duration_group",

    "[Dim_Credit].[Purpose Category].[Purpose Category].[MEMBER_CAPTION]":
        "purpose_category",
}

NUMERIC_COLUMNS = [
    "credit_count",
    "credit_amount",
    "actual_risk",
    "predicted_risk",
    "average_amount",
    "average_duration",
    "actual_rate",
    "predicted_rate",
    "average_probability",
]

AGE_ORDER = [
    "19-24", "25-34", "35-44", "45-54", "55+"
]

DURATION_ORDER = [
    "Court", "Moyen", "Long"
]


def prepare_dataframe(df):
    result = df.rename(columns=COLUMN_MAPPING).copy()

    for column in NUMERIC_COLUMNS:
        if column in result.columns:
            result[column] = pd.to_numeric(
                result[column],
                errors="raise"
            )

    return result
