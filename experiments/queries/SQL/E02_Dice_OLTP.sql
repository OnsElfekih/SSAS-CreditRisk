WITH CreditSegments AS
(
    SELECT
        cr.Credit_ID,
        cr.Credit_Amount,
        cr.Actual_Risk,
        p.Predicted_Risk,

        CASE
            WHEN c.Age BETWEEN 19 AND 24 THEN '19-24'
            WHEN c.Age BETWEEN 25 AND 34 THEN '25-34'
            WHEN c.Age BETWEEN 35 AND 44 THEN '35-44'
            WHEN c.Age BETWEEN 45 AND 54 THEN '45-54'
            ELSE '55+'
        END AS Age_Band,

        CASE
            WHEN cr.Duration <= 12 THEN 'Court'
            WHEN cr.Duration <= 36 THEN 'Moyen'
            ELSE 'Long'
        END AS Duration_Group

    FROM dbo.Credit cr

    INNER JOIN dbo.Client c
        ON cr.Client_ID = c.Client_ID

    INNER JOIN dbo.Prediction p
        ON cr.Credit_ID = p.Credit_ID

    WHERE p.Model_Version = 12
)

SELECT
    Age_Band,
    Duration_Group,
    COUNT(*) AS Credit_Count,
    SUM(Credit_Amount) AS Credit_Amount,
    SUM(CAST(Actual_Risk AS INT)) AS Actual_Risk,
    SUM(CAST(Predicted_Risk AS INT)) AS Predicted_Risk,

    CAST(
        100.0 * SUM(CAST(Actual_Risk AS INT))
        / NULLIF(COUNT(*), 0)
        AS DECIMAL(10,2)
    ) AS Taux_Bad_Reel,

    CAST(
        100.0 * SUM(CAST(Predicted_Risk AS INT))
        / NULLIF(COUNT(*), 0)
        AS DECIMAL(10,2)
    ) AS Taux_Bad_Predit

FROM CreditSegments

WHERE Age_Band IN ('19-24', '25-34')
AND Duration_Group IN ('Moyen', 'Long')

GROUP BY
    Age_Band,
    Duration_Group

ORDER BY
    Age_Band,
    CASE Duration_Group
        WHEN 'Moyen' THEN 1
        WHEN 'Long' THEN 2
    END;
