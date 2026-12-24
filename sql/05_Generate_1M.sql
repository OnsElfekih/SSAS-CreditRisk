:ON ERROR EXIT

/*
Reconstructed replication script - 1M.
Prerequisite: CreditRisk_OLTP_1M restored from the
original 1000-row CreditRisk_OLTP database.
*/

USE CreditRisk_OLTP_1M;
GO

SET NOCOUNT ON;
SET XACT_ABORT ON;

IF (SELECT COUNT(*) FROM dbo.Client) <> 1000
OR (SELECT COUNT(*) FROM dbo.Credit) <> 1000
OR (SELECT COUNT(*) FROM dbo.FinancialProfile) <> 1000
OR (SELECT COUNT(*) FROM dbo.Prediction) <> 1000
    THROW 50001, 'Expected 1000 original rows per table.', 1;

BEGIN TRY



    DECLARE @Copy INT = 1;
    DECLARE @Offset INT;

    WHILE @Copy <= 999
    BEGIN

        IF (@Copy - 1) % 50 = 0
            BEGIN TRANSACTION;

        SET @Offset = @Copy * 1000;

        INSERT INTO dbo.Client
        (
            Client_ID, Age, Personal_Status,
            Employment, Job, Housing,
            Property_Magnitude, Residence_Since,
            Num_Dependents, Own_Telephone,
            Foreign_Worker
        )
        SELECT
            Client_ID + @Offset,
            Age, Personal_Status,
            Employment, Job, Housing,
            Property_Magnitude, Residence_Since,
            Num_Dependents, Own_Telephone,
            Foreign_Worker
        FROM CreditRisk_OLTP.dbo.Client;

        INSERT INTO dbo.Credit
        (
            Credit_ID, Client_ID, Purpose,
            Credit_Amount, Duration,
            Installment_Commitment, Other_Parties,
            Actual_Risk, Dataset_Split
        )
        SELECT
            Credit_ID + @Offset,
            Client_ID + @Offset,
            Purpose, Credit_Amount, Duration,
            Installment_Commitment, Other_Parties,
            Actual_Risk, Dataset_Split
        FROM CreditRisk_OLTP.dbo.Credit;

        INSERT INTO dbo.FinancialProfile
        (
            Credit_ID, Checking_Status,
            Savings_Status, Credit_History,
            Existing_Credits, Other_Payment_Plans
        )
        SELECT
            Credit_ID + @Offset,
            Checking_Status, Savings_Status,
            Credit_History, Existing_Credits,
            Other_Payment_Plans
        FROM CreditRisk_OLTP.dbo.FinancialProfile;

        INSERT INTO dbo.Prediction
        (
            Credit_ID, Model_Version,
            Risk_Probability, Predicted_Risk,
            Decision_Threshold, Scored_At
        )
        SELECT
            Credit_ID + @Offset,
            Model_Version, Risk_Probability,
            Predicted_Risk, Decision_Threshold,
            Scored_At
        FROM CreditRisk_OLTP.dbo.Prediction;

        IF @Copy % 50 = 0 OR @Copy = 999
        BEGIN
            COMMIT TRANSACTION;
            CHECKPOINT;
        END;

        SET @Copy = @Copy + 1;

    END;

    IF (SELECT COUNT(*) FROM dbo.Client) <> 1000000
    OR (SELECT COUNT(*) FROM dbo.Credit) <> 1000000
    OR (SELECT COUNT(*) FROM dbo.FinancialProfile) <> 1000000
    OR (SELECT COUNT(*) FROM dbo.Prediction) <> 1000000
        THROW 50002, 'Unexpected final row count.', 1;



END TRY
BEGIN CATCH

    IF @@TRANCOUNT > 0
        ROLLBACK TRANSACTION;

    THROW;

END CATCH;
GO

SELECT 'Client' AS Table_Name, COUNT_BIG(*) AS Nb
FROM dbo.Client

UNION ALL

SELECT 'Credit', COUNT_BIG(*)
FROM dbo.Credit

UNION ALL

SELECT 'FinancialProfile', COUNT_BIG(*)
FROM dbo.FinancialProfile

UNION ALL

SELECT 'Prediction', COUNT_BIG(*)
FROM dbo.Prediction;
GO

/*
DW replication - 1M.
Prerequisite: CreditRisk_DW_1M restored from
the original CreditRisk_DW database.
*/

USE CreditRisk_DW_1M;
GO

SET NOCOUNT ON;
SET XACT_ABORT ON;

IF (SELECT COUNT(*) FROM dbo.Dim_Client) <> 1000
OR (SELECT COUNT(*) FROM dbo.Dim_Credit) <> 1000
OR (SELECT COUNT(*) FROM dbo.Fact_Credit_Risk) <> 1000
OR (SELECT COUNT(*) FROM dbo.Dim_FinancialProfile) <> 217
OR (SELECT COUNT(*) FROM dbo.Dim_Prediction) <> 15
    THROW 50003, 'Unexpected initial DW row counts.', 1;

BEGIN TRY



    DECLARE @Copy INT = 1;
    DECLARE @Offset INT;

    WHILE @Copy <= 999
    BEGIN

        IF (@Copy - 1) % 50 = 0
            BEGIN TRANSACTION;

        SET @Offset = @Copy * 1000;

        INSERT INTO dbo.Dim_Client
        (
            Client_ID, Age, Age_Band, Age_Band_Order,
            Age_Group, Sex, Personal_Status,
            Employment, Job, Housing,
            Property_Magnitude, Residence_Since,
            Num_Dependents, Own_Telephone,
            Foreign_Worker
        )
        SELECT
            Client_ID + @Offset,
            Age, Age_Band, Age_Band_Order,
            Age_Group, Sex, Personal_Status,
            Employment, Job, Housing,
            Property_Magnitude, Residence_Since,
            Num_Dependents, Own_Telephone,
            Foreign_Worker
        FROM CreditRisk_DW.dbo.Dim_Client;

        INSERT INTO dbo.Dim_Credit
        (
            Credit_ID, Purpose, Purpose_Category,
            Amount_Group, Amount_Group_Order,
            Duration_Band, Duration_Band_Order,
            Duration_Group, Duration_Group_Order,
            Installment_Commitment, Other_Parties
        )
        SELECT
            Credit_ID + @Offset,
            Purpose, Purpose_Category,
            Amount_Group, Amount_Group_Order,
            Duration_Band, Duration_Band_Order,
            Duration_Group, Duration_Group_Order,
            Installment_Commitment, Other_Parties
        FROM CreditRisk_DW.dbo.Dim_Credit;

        INSERT INTO dbo.Fact_Credit_Risk
        (
            Client_SK, Credit_SK,
            Financial_Profile_SK, Prediction_SK,
            Credit_Count, Credit_Amount,
            Duration_Months, Risk_Probability,
            Actual_Risk, Predicted_Risk,
            Correct_Prediction,
            TP, FP, TN, FN, Error_Cost
        )
        SELECT
            nc.Client_SK,
            ncr.Credit_SK,
            f.Financial_Profile_SK,
            f.Prediction_SK,
            f.Credit_Count,
            f.Credit_Amount,
            f.Duration_Months,
            f.Risk_Probability,
            f.Actual_Risk,
            f.Predicted_Risk,
            f.Correct_Prediction,
            f.TP, f.FP, f.TN, f.FN,
            f.Error_Cost

        FROM CreditRisk_DW.dbo.Fact_Credit_Risk f

        JOIN CreditRisk_DW.dbo.Dim_Client oc
            ON f.Client_SK = oc.Client_SK

        JOIN CreditRisk_DW.dbo.Dim_Credit ocr
            ON f.Credit_SK = ocr.Credit_SK

        JOIN dbo.Dim_Client nc
            ON nc.Client_ID = oc.Client_ID + @Offset

        JOIN dbo.Dim_Credit ncr
            ON ncr.Credit_ID = ocr.Credit_ID + @Offset;

        IF @Copy % 50 = 0 OR @Copy = 999
        BEGIN
            COMMIT TRANSACTION;
            CHECKPOINT;
        END;

        SET @Copy = @Copy + 1;

    END;

    IF (SELECT COUNT(*) FROM dbo.Dim_Client) <> 1000000
    OR (SELECT COUNT(*) FROM dbo.Dim_Credit) <> 1000000
    OR (SELECT COUNT(*) FROM dbo.Fact_Credit_Risk) <> 1000000
    OR (SELECT COUNT(*) FROM dbo.Dim_FinancialProfile) <> 217
    OR (SELECT COUNT(*) FROM dbo.Dim_Prediction) <> 15
        THROW 50004, 'Unexpected final DW row counts.', 1;



END TRY
BEGIN CATCH

    IF @@TRANCOUNT > 0
        ROLLBACK TRANSACTION;

    THROW;

END CATCH;
GO

SELECT 'Dim_Client' AS Table_Name, COUNT_BIG(*) AS Nb
FROM dbo.Dim_Client

UNION ALL
SELECT 'Dim_Credit', COUNT_BIG(*)
FROM dbo.Dim_Credit

UNION ALL
SELECT 'Dim_FinancialProfile', COUNT_BIG(*)
FROM dbo.Dim_FinancialProfile

UNION ALL
SELECT 'Dim_Prediction', COUNT_BIG(*)
FROM dbo.Dim_Prediction

UNION ALL
SELECT 'Fact_Credit_Risk', COUNT_BIG(*)
FROM dbo.Fact_Credit_Risk

UNION ALL
SELECT 'Ref_Model', COUNT_BIG(*)
FROM dbo.Ref_Model;
GO



