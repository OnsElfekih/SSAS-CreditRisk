-- E05 - Financial profile cross-analysis
-- Reconstructed query

SELECT
    p.Checking_Status,
    p.Credit_History,

    SUM(f.Credit_Count) AS Credit_Count,
    SUM(f.Actual_Risk) AS Actual_Risk,
    SUM(f.Predicted_Risk) AS Predicted_Risk,

    CAST(
        100.0 * SUM(f.Actual_Risk)
        / NULLIF(SUM(f.Credit_Count), 0)
        AS DECIMAL(10,2)
    ) AS Taux_Bad_Reel,

    CAST(
        100.0 * SUM(f.Predicted_Risk)
        / NULLIF(SUM(f.Credit_Count), 0)
        AS DECIMAL(10,2)
    ) AS Taux_Bad_Predit,

    CAST(
        SUM(f.Risk_Probability)
        / NULLIF(SUM(f.Credit_Count), 0)
        AS DECIMAL(12,6)
    ) AS Probabilite_Moyenne

FROM dbo.Fact_Credit_Risk f

INNER JOIN dbo.Dim_FinancialProfile p
    ON f.Financial_Profile_SK = p.Financial_Profile_SK

GROUP BY
    p.Checking_Status,
    p.Credit_History

ORDER BY
    p.Checking_Status,
    p.Credit_History;
