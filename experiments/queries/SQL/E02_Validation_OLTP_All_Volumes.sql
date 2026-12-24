USE master;
GO

DROP TABLE IF EXISTS #E02_OLTP_Validation;

CREATE TABLE #E02_OLTP_Validation
(
    Volume INT,
    Age_Band VARCHAR(20),
    Duration_Group NVARCHAR(30),
    Credit_Count BIGINT,
    Credit_Amount BIGINT,
    Actual_Risk BIGINT,
    Predicted_Risk BIGINT,
    Taux_Bad_Reel DECIMAL(10,2),
    Taux_Bad_Predit DECIMAL(10,2)
);

DECLARE @Database SYSNAME;
DECLARE @Volume INT;
DECLARE @SQL NVARCHAR(MAX);

DECLARE VolumeCursor CURSOR LOCAL FAST_FORWARD FOR

SELECT Database_Name, Volume
FROM
(
    VALUES
        ('CreditRisk_OLTP', 1000),
        ('CreditRisk_OLTP_10K', 10000),
        ('CreditRisk_OLTP_100K', 100000),
        ('CreditRisk_OLTP_1M', 1000000)

) AS V(Database_Name, Volume);

OPEN VolumeCursor;

FETCH NEXT FROM VolumeCursor
INTO @Database, @Volume;

WHILE @@FETCH_STATUS = 0
BEGIN

    SET @SQL = N'
    USE ' + QUOTENAME(@Database) + N';

    ;WITH CreditSegments AS
    (
        SELECT

            CASE
                WHEN cl.Age < 25 THEN ''19-24''
                WHEN cl.Age < 35 THEN ''25-34''
                WHEN cl.Age < 45 THEN ''35-44''
                WHEN cl.Age < 55 THEN ''45-54''
                ELSE ''55+''
            END AS Age_Band,

            CASE
                WHEN cr.Duration <= 12 THEN ''Court''
                WHEN cr.Duration <= 36 THEN ''Moyen''
                ELSE ''Long''
            END AS Duration_Group,

            cr.Credit_Amount,
            cr.Actual_Risk,
            p.Predicted_Risk

        FROM dbo.Credit AS cr

        INNER JOIN dbo.Client AS cl
            ON cr.Client_ID = cl.Client_ID

        INNER JOIN dbo.Prediction AS p
            ON cr.Credit_ID = p.Credit_ID

        WHERE p.Model_Version = 12
    )

    INSERT INTO #E02_OLTP_Validation

    SELECT

        @CurrentVolume,
        Age_Band,
        Duration_Group,

        COUNT_BIG(*),

        SUM(CAST(Credit_Amount AS BIGINT)),

        SUM(CAST(Actual_Risk AS BIGINT)),

        SUM(CAST(Predicted_Risk AS BIGINT)),

        CAST(
            100.0 * SUM(CAST(Actual_Risk AS BIGINT))
            / NULLIF(COUNT_BIG(*), 0)
            AS DECIMAL(10,2)
        ),

        CAST(
            100.0 * SUM(CAST(Predicted_Risk AS BIGINT))
            / NULLIF(COUNT_BIG(*), 0)
            AS DECIMAL(10,2)
        )

    FROM CreditSegments

    WHERE Age_Band IN (''19-24'', ''25-34'')

    AND Duration_Group IN (''Moyen'', ''Long'')

    GROUP BY
        Age_Band,
        Duration_Group;';

    EXEC sys.sp_executesql
        @SQL,
        N'@CurrentVolume INT',
        @CurrentVolume = @Volume;

    FETCH NEXT FROM VolumeCursor
    INTO @Database, @Volume;

END;

CLOSE VolumeCursor;
DEALLOCATE VolumeCursor;


-- RESULTAT 1 : Detail des segments

SELECT *
FROM #E02_OLTP_Validation

ORDER BY
    Volume,
    Age_Band,
    CASE Duration_Group
        WHEN 'Moyen' THEN 1
        WHEN 'Long' THEN 2
    END;


-- RESULTAT 2 : Synthese par volume

SELECT

    Volume,

    COUNT(*) AS Nombre_Segments,

    SUM(Credit_Count) AS Total_Credits,

    SUM(Credit_Amount) AS Total_Montant,

    SUM(Actual_Risk) AS Total_Bad_Reels,

    SUM(Predicted_Risk) AS Total_Bad_Predits

FROM #E02_OLTP_Validation

GROUP BY Volume

ORDER BY Volume;