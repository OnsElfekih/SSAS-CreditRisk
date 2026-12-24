-- E06 - Pivot by age and duration
-- Reconstructed query

WITH Segments AS
(
    SELECT
        c.Age_Band,
        cr.Duration_Group,

        CAST(
            100.0 * SUM(f.Actual_Risk)
            / NULLIF(SUM(f.Credit_Count), 0)
            AS DECIMAL(10,2)
        ) AS Taux_Bad_Reel

    FROM dbo.Fact_Credit_Risk f

    INNER JOIN dbo.Dim_Client c
        ON f.Client_SK = c.Client_SK

    INNER JOIN dbo.Dim_Credit cr
        ON f.Credit_SK = cr.Credit_SK

    GROUP BY
        c.Age_Band,
        cr.Duration_Group
)

SELECT
    Age_Band,
    [Court],
    [Moyen],
    [Long]

FROM Segments

PIVOT
(
    MAX(Taux_Bad_Reel)
    FOR Duration_Group
    IN ([Court], [Moyen], [Long])
) AS PivotResult

ORDER BY Age_Band;
