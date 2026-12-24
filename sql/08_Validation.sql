/*
Reconstructed validation script.
Compare OLTP and DW results across all four volumes.
Read-only validation of experimental databases.
*/

USE master;
GO

SET NOCOUNT ON;

DROP TABLE IF EXISTS #Validation;

CREATE TABLE #Validation
(
    Volume INT,
    Engine VARCHAR(10),
    Credit_Count BIGINT,
    Credit_Amount BIGINT,
    Actual_Risk BIGINT,
    Predicted_Risk BIGINT,
    Mean_Probability DECIMAL(12,6)
);

DECLARE @Volume INT;
DECLARE @Suffix VARCHAR(10);
DECLARE @SQL NVARCHAR(MAX);
DECLARE @OLTP SYSNAME;
DECLARE @DW SYSNAME;

DECLARE VolumeCursor CURSOR LOCAL FAST_FORWARD FOR

SELECT Volume, Suffix
FROM
(
    VALUES
        (1000, ''),
        (10000, '_10K'),
        (100000, '_100K'),
        (1000000, '_1M')
) AS V(Volume, Suffix);

OPEN VolumeCursor;

FETCH NEXT FROM VolumeCursor
INTO @Volume, @Suffix;

WHILE @@FETCH_STATUS = 0
BEGIN

    SET @OLTP = 'CreditRisk_OLTP' + @Suffix;
    SET @DW = 'CreditRisk_DW' + @Suffix;

    SET @SQL = N'
    INSERT INTO #Validation
    SELECT
        @V,
        ''OLTP'',
        COUNT_BIG(*),
        SUM(CAST(c.Credit_Amount AS BIGINT)),
        SUM(CAST(c.Actual_Risk AS BIGINT)),
        SUM(CAST(p.Predicted_Risk AS BIGINT)),
        AVG(p.Risk_Probability)

    FROM ' + QUOTENAME(@OLTP) + N'.dbo.Credit c

    JOIN ' + QUOTENAME(@OLTP) + N'.dbo.Prediction p
        ON c.Credit_ID = p.Credit_ID

    WHERE p.Model_Version = 12;';

    EXEC sys.sp_executesql
        @SQL, N'@V INT', @V = @Volume;

    SET @SQL = N'
    INSERT INTO #Validation
    SELECT
        @V,
        ''DW'',
        SUM(CAST(f.Credit_Count AS BIGINT)),
        SUM(CAST(f.Credit_Amount AS BIGINT)),
        SUM(CAST(f.Actual_Risk AS BIGINT)),
        SUM(CAST(f.Predicted_Risk AS BIGINT)),
        SUM(f.Risk_Probability)
            / NULLIF(SUM(f.Credit_Count), 0)

    FROM ' + QUOTENAME(@DW) + N'.dbo.Fact_Credit_Risk f

    JOIN ' + QUOTENAME(@DW) + N'.dbo.Dim_Prediction p
        ON f.Prediction_SK = p.Prediction_SK

    WHERE p.Model_Version = 12;';

    EXEC sys.sp_executesql
        @SQL, N'@V INT', @V = @Volume;

    FETCH NEXT FROM VolumeCursor
    INTO @Volume, @Suffix;

END;

CLOSE VolumeCursor;
DEALLOCATE VolumeCursor;

-- Result 1: Global indicators

SELECT
    *,
    CAST(100.0 * Actual_Risk
        / NULLIF(Credit_Count, 0)
        AS DECIMAL(10,2)) AS Taux_Bad_Reel,

    CAST(100.0 * Predicted_Risk
        / NULLIF(Credit_Count, 0)
        AS DECIMAL(10,2)) AS Taux_Bad_Predit

FROM #Validation
ORDER BY Volume, Engine;

-- Result 2: Comparison with expected values

SELECT
    Volume,
    Engine,

    CASE
        WHEN Credit_Count = Volume
        AND Credit_Amount =
            CAST(3271258 AS BIGINT) * (Volume / 1000)
        AND Actual_Risk = 300 * (Volume / 1000)
        AND Predicted_Risk = 635 * (Volume / 1000)
        AND ABS(Mean_Probability - 0.446979) <= 0.000001

        THEN 'PASS'
        ELSE 'FAIL'
    END AS Validation_Status

FROM #Validation
ORDER BY Volume, Engine;
GO
