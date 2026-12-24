-- E03 - Drill-down by age
-- Reconstructed query

SELECT
    c.Age_Group,
    c.Age_Band,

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
    ) AS Taux_Bad_Predit

FROM dbo.Fact_Credit_Risk f

INNER JOIN dbo.Dim_Client c
    ON f.Client_SK = c.Client_SK

GROUP BY ROLLUP
(
    c.Age_Group,
    c.Age_Band
)

ORDER BY
    GROUPING(c.Age_Group),
    MIN(c.Age_Band_Order),
    GROUPING(c.Age_Band) DESC;
