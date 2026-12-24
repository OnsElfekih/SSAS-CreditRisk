-- E04 - Roll-up by credit purpose
-- Reconstructed query

SELECT
    c.Purpose_Category,
    c.Purpose,

    SUM(f.Credit_Count) AS Credit_Count,
    SUM(f.Credit_Amount) AS Credit_Amount,
    SUM(f.Actual_Risk) AS Actual_Risk,

    CAST(
        1.0 * SUM(f.Credit_Amount)
        / NULLIF(SUM(f.Credit_Count), 0)
        AS DECIMAL(18,2)
    ) AS Montant_Moyen,

    CAST(
        100.0 * SUM(f.Actual_Risk)
        / NULLIF(SUM(f.Credit_Count), 0)
        AS DECIMAL(10,2)
    ) AS Taux_Bad_Reel

FROM dbo.Fact_Credit_Risk f

INNER JOIN dbo.Dim_Credit c
    ON f.Credit_SK = c.Credit_SK

GROUP BY ROLLUP
(
    c.Purpose_Category,
    c.Purpose
)

ORDER BY
    GROUPING(c.Purpose_Category),
    c.Purpose_Category,
    GROUPING(c.Purpose),
    c.Purpose;
