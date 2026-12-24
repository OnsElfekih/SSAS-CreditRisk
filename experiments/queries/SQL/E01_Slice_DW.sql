-- E01 - Slice on the test dataset
-- Reconstructed query

SELECT
    SUM(f.Credit_Count) AS Credit_Count,
    SUM(f.TP) AS TP,
    SUM(f.FP) AS FP,
    SUM(f.TN) AS TN,
    SUM(f.FN) AS FN,

    CAST(
        100.0 * SUM(f.Correct_Prediction)
        / NULLIF(SUM(f.Credit_Count), 0)
        AS DECIMAL(10,2)
    ) AS Accuracy,

    CAST(
        100.0 * SUM(f.TP)
        / NULLIF(SUM(f.TP) + SUM(f.FP), 0)
        AS DECIMAL(10,2)
    ) AS Precision,

    CAST(
        100.0 * SUM(f.TP)
        / NULLIF(SUM(f.TP) + SUM(f.FN), 0)
        AS DECIMAL(10,2)
    ) AS Recall,

    CAST(
        100.0 * 2 * SUM(f.TP)
        / NULLIF(2 * SUM(f.TP) + SUM(f.FP) + SUM(f.FN), 0)
        AS DECIMAL(10,2)
    ) AS F1_Score,

    SUM(f.Error_Cost) AS Error_Cost,

    CAST(
        1.0 * SUM(f.Error_Cost)
        / NULLIF(SUM(f.Credit_Count), 0)
        AS DECIMAL(10,3)
    ) AS Cout_Moyen

FROM dbo.Fact_Credit_Risk f

INNER JOIN dbo.Dim_Prediction p
    ON f.Prediction_SK = p.Prediction_SK

WHERE p.Dataset_Split = 'test'
AND p.Model_Version = 12;
