USE CreditRisk_DW_1M;
GO

SET STATISTICS IO ON;
SET STATISTICS TIME ON;
GO

SELECT
    c.Age_Band,
    cr.Duration_Group,

    SUM(f.Credit_Count) AS Credit_Count,

    SUM(f.Credit_Amount) AS Credit_Amount,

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
    ) AS Taux_Bad_Predit

FROM dbo.Fact_Credit_Risk f

INNER JOIN dbo.Dim_Client c
    ON f.Client_SK = c.Client_SK

INNER JOIN dbo.Dim_Credit cr
    ON f.Credit_SK = cr.Credit_SK

WHERE c.Age_Band IN ('19-24', '25-34')
  AND cr.Duration_Group IN ('Moyen', 'Long')

GROUP BY
    c.Age_Band,
    cr.Duration_Group

ORDER BY
    MIN(c.Age_Band_Order),
    MIN(cr.Duration_Group_Order);
GO

SET STATISTICS IO OFF;
SET STATISTICS TIME OFF;
GO