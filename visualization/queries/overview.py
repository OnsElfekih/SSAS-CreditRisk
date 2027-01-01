
from config.settings import SSAS_CUBE

GLOBAL_KPI_QUERY = f"""
SELECT
{{
    [Measures].[Credit Count],
    [Measures].[Credit Amount],
    [Measures].[Actual Risk],
    [Measures].[Predicted Risk],
    [Measures].[Montant Moyen],
    [Measures].[Duree Moyenne],
    [Measures].[Taux Bad Reel],
    [Measures].[Taux Bad Predit],
    [Measures].[Probabilite Moyenne]
}} ON COLUMNS
FROM [{SSAS_CUBE}]
"""

RISK_BY_AGE_QUERY = f"""
SELECT
{{
    [Measures].[Credit Count],
    [Measures].[Actual Risk],
    [Measures].[Predicted Risk],
    [Measures].[Taux Bad Reel],
    [Measures].[Taux Bad Predit]
}} ON COLUMNS,
NON EMPTY
    [Dim_Client].[Age Band].[Age Band].Members
ON ROWS
FROM [{SSAS_CUBE}]
"""

RISK_BY_DURATION_QUERY = f"""
SELECT
{{
    [Measures].[Credit Count],
    [Measures].[Actual Risk],
    [Measures].[Predicted Risk],
    [Measures].[Taux Bad Reel],
    [Measures].[Taux Bad Predit]
}} ON COLUMNS,
NON EMPTY
    [Dim_Credit].[Duration Group].[Duration Group].Members
ON ROWS
FROM [{SSAS_CUBE}]
"""

RISK_BY_PURPOSE_QUERY = f"""
SELECT
{{
    [Measures].[Credit Count],
    [Measures].[Credit Amount],
    [Measures].[Actual Risk],
    [Measures].[Taux Bad Reel]
}} ON COLUMNS,
NON EMPTY
    [Dim_Credit].[Purpose Category].[Purpose Category].Members
ON ROWS
FROM [{SSAS_CUBE}]
"""

RISK_HEATMAP_QUERY = f"""
SELECT
{{
    [Measures].[Credit Count],
    [Measures].[Actual Risk],
    [Measures].[Taux Bad Reel]
}} ON COLUMNS,
NON EMPTY
CrossJoin(
    [Dim_Client].[Age Band].[Age Band].Members,
    [Dim_Credit].[Duration Group].[Duration Group].Members
) ON ROWS
FROM [{SSAS_CUBE}]
"""
