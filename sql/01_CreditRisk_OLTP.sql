:setvar DataPath "D:\ITBS\3BI\SSASProject\SSAS-CreditRisk\data"

/* =====================================================================
   Étape 2 — Base relationnelle CreditRisk_OLTP
   Source : $(DataPath)\predictions_ssas.csv (export du modèle champion v12,
            généré par src/export_predictions_ssas.py, branche eya/ssas-export)
   Exécution : SSMS, connecté à localhost -> Nouvelle requête -> F5
   Le script est ré-exécutable : il supprime et recrée les tables.
   ===================================================================== */
USE master;
GO
IF DB_ID(N'CreditRisk_OLTP') IS NULL
    CREATE DATABASE CreditRisk_OLTP;
GO
USE CreditRisk_OLTP;
GO

-- Réinitialisation (script ré-exécutable)
DROP TABLE IF EXISTS dbo.Prediction, dbo.FinancialProfile, dbo.Credit, dbo.Client;
DROP TABLE IF EXISTS stg.Predictions_SSAS;
GO
IF SCHEMA_ID(N'stg') IS NULL EXEC (N'CREATE SCHEMA stg');
GO

/* ---------- 1. Table de staging : copie brute du CSV ---------- */
CREATE TABLE stg.Predictions_SSAS (
    Credit_ID              INT            NOT NULL,
    Duration               SMALLINT       NOT NULL,
    Credit_Amount          INT            NOT NULL,
    Installment_Commitment TINYINT        NOT NULL,
    Residence_Since        TINYINT        NOT NULL,
    Age                    TINYINT        NOT NULL,
    Existing_Credits       TINYINT        NOT NULL,
    Num_Dependents         TINYINT        NOT NULL,
    Checking_Status        NVARCHAR(30)   NOT NULL,
    Credit_History         NVARCHAR(40)   NOT NULL,
    Purpose                NVARCHAR(30)   NOT NULL,
    Savings_Status         NVARCHAR(30)   NOT NULL,
    Employment             NVARCHAR(20)   NOT NULL,
    Personal_Status        NVARCHAR(30)   NOT NULL,
    Other_Parties          NVARCHAR(20)   NOT NULL,
    Property_Magnitude     NVARCHAR(30)   NOT NULL,
    Other_Payment_Plans    NVARCHAR(20)   NOT NULL,
    Housing                NVARCHAR(20)   NOT NULL,
    Job                    NVARCHAR(40)   NOT NULL,
    Own_Telephone          NVARCHAR(10)   NOT NULL,
    Foreign_Worker         NVARCHAR(10)   NOT NULL,
    Actual_Risk            TINYINT        NOT NULL,
    Predicted_Risk         TINYINT        NOT NULL,
    Risk_Probability       DECIMAL(9, 6)  NOT NULL,
    Decision_Threshold     DECIMAL(9, 6)  NOT NULL,
    Model_Version          INT            NOT NULL,
    Dataset_Split          NVARCHAR(10)   NOT NULL,
    Scored_At              DATETIME2(0)   NOT NULL
);

BULK INSERT stg.Predictions_SSAS
FROM '$(DataPath)\predictions_ssas.csv'
WITH (FORMAT = 'CSV', FIRSTROW = 2, FIELDTERMINATOR = ',', ROWTERMINATOR = '\n',
      CODEPAGE = '65001', TABLOCK);
GO

/* ---------- 2. Modèle relationnel ---------- */
-- Le demandeur (une ligne du dataset = un client)
CREATE TABLE dbo.Client (
    Client_ID          INT           NOT NULL CONSTRAINT PK_Client PRIMARY KEY,
    Age                TINYINT       NOT NULL,
    Personal_Status    NVARCHAR(30)  NOT NULL,
    Employment         NVARCHAR(20)  NOT NULL,
    Job                NVARCHAR(40)  NOT NULL,
    Housing            NVARCHAR(20)  NOT NULL,
    Property_Magnitude NVARCHAR(30)  NOT NULL,
    Residence_Since    TINYINT       NOT NULL,
    Num_Dependents     TINYINT       NOT NULL,
    Own_Telephone      NVARCHAR(10)  NOT NULL,
    Foreign_Worker     NVARCHAR(10)  NOT NULL
);

-- La demande de crédit et son issue réelle
CREATE TABLE dbo.Credit (
    Credit_ID              INT           NOT NULL CONSTRAINT PK_Credit PRIMARY KEY,
    Client_ID              INT           NOT NULL CONSTRAINT FK_Credit_Client REFERENCES dbo.Client (Client_ID),
    Purpose                NVARCHAR(30)  NOT NULL,
    Credit_Amount          INT           NOT NULL,
    Duration               SMALLINT      NOT NULL,
    Installment_Commitment TINYINT       NOT NULL,
    Other_Parties          NVARCHAR(20)  NOT NULL,
    Actual_Risk            TINYINT       NOT NULL CONSTRAINT CK_Credit_Actual CHECK (Actual_Risk IN (0, 1)),  -- 1 = bad
    Dataset_Split          NVARCHAR(10)  NOT NULL CONSTRAINT CK_Credit_Split CHECK (Dataset_Split IN (N'train', N'test'))
);

-- La situation financière au moment de la demande
CREATE TABLE dbo.FinancialProfile (
    Credit_ID           INT           NOT NULL CONSTRAINT PK_FinancialProfile PRIMARY KEY
                                      CONSTRAINT FK_FinancialProfile_Credit REFERENCES dbo.Credit (Credit_ID),
    Checking_Status     NVARCHAR(30)  NOT NULL,
    Savings_Status      NVARCHAR(30)  NOT NULL,
    Credit_History      NVARCHAR(40)  NOT NULL,
    Existing_Credits    TINYINT       NOT NULL,
    Other_Payment_Plans NVARCHAR(20)  NOT NULL
);

-- La prédiction du modèle (une par crédit et par version de modèle)
CREATE TABLE dbo.Prediction (
    Prediction_ID      INT IDENTITY(1, 1) NOT NULL CONSTRAINT PK_Prediction PRIMARY KEY,
    Credit_ID          INT           NOT NULL CONSTRAINT FK_Prediction_Credit REFERENCES dbo.Credit (Credit_ID),
    Model_Version      INT           NOT NULL,
    Risk_Probability   DECIMAL(9, 6) NOT NULL,
    Predicted_Risk     TINYINT       NOT NULL CONSTRAINT CK_Prediction_Pred CHECK (Predicted_Risk IN (0, 1)),
    Decision_Threshold DECIMAL(9, 6) NOT NULL,
    Scored_At          DATETIME2(0)  NOT NULL,
    CONSTRAINT UQ_Prediction_Credit_Version UNIQUE (Credit_ID, Model_Version)
);
GO

/* ---------- 3. Chargement depuis le staging ---------- */
INSERT INTO dbo.Client
SELECT Credit_ID, Age, Personal_Status, Employment, Job, Housing, Property_Magnitude,
       Residence_Since, Num_Dependents, Own_Telephone, Foreign_Worker
FROM stg.Predictions_SSAS;

INSERT INTO dbo.Credit
SELECT Credit_ID, Credit_ID, Purpose, Credit_Amount, Duration, Installment_Commitment,
       Other_Parties, Actual_Risk, Dataset_Split
FROM stg.Predictions_SSAS;

INSERT INTO dbo.FinancialProfile
SELECT Credit_ID, Checking_Status, Savings_Status, Credit_History, Existing_Credits, Other_Payment_Plans
FROM stg.Predictions_SSAS;

INSERT INTO dbo.Prediction (Credit_ID, Model_Version, Risk_Probability, Predicted_Risk, Decision_Threshold, Scored_At)
SELECT Credit_ID, Model_Version, Risk_Probability, Predicted_Risk, Decision_Threshold, Scored_At
FROM stg.Predictions_SSAS;
GO

/* ---------- 4. Contrôles ---------- */
-- Attendu : 1000 lignes partout
SELECT 'stg' AS Table_Name, COUNT(*) AS Nb FROM stg.Predictions_SSAS
UNION ALL SELECT 'Client', COUNT(*) FROM dbo.Client
UNION ALL SELECT 'Credit', COUNT(*) FROM dbo.Credit
UNION ALL SELECT 'FinancialProfile', COUNT(*) FROM dbo.FinancialProfile
UNION ALL SELECT 'Prediction', COUNT(*) FROM dbo.Prediction;

-- Attendu : 300 mauvais crédits réels, 635 prédits, montant total 3 271 258
SELECT SUM(c.Actual_Risk) AS Bad_Reels, SUM(p.Predicted_Risk) AS Bad_Predits,
       SUM(CAST(c.Credit_Amount AS BIGINT)) AS Montant_Total
FROM dbo.Credit c JOIN dbo.Prediction p ON p.Credit_ID = c.Credit_ID;

-- Attendu (jeu de test, = reports/metrics.json) : TN 67, FP 73, FN 7, TP 53
SELECT SUM(CASE WHEN c.Actual_Risk = 0 AND p.Predicted_Risk = 0 THEN 1 ELSE 0 END) AS TN,
       SUM(CASE WHEN c.Actual_Risk = 0 AND p.Predicted_Risk = 1 THEN 1 ELSE 0 END) AS FP,
       SUM(CASE WHEN c.Actual_Risk = 1 AND p.Predicted_Risk = 0 THEN 1 ELSE 0 END) AS FN,
       SUM(CASE WHEN c.Actual_Risk = 1 AND p.Predicted_Risk = 1 THEN 1 ELSE 0 END) AS TP
FROM dbo.Credit c JOIN dbo.Prediction p ON p.Credit_ID = c.Credit_ID
WHERE c.Dataset_Split = N'test';
