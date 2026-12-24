/* =====================================================================
   Étape 3 — Data Warehouse CreditRisk_DW (schéma en étoile)
   Source : CreditRisk_OLTP (étape 2, 01_CreditRisk_OLTP.sql)
   Grain  : une demande de crédit pour une version du modèle
            -> analyser une version à la fois (Dim_Prediction.Model_Version)
   Exécution : SSMS, connecté à localhost -> Nouvelle requête -> F5
   Le script est ré-exécutable : il supprime et recrée les tables.
   ===================================================================== */
USE master;
GO
IF DB_ID(N'CreditRisk_DW') IS NULL
    CREATE DATABASE CreditRisk_DW;
GO
USE CreditRisk_DW;
GO

-- Réinitialisation (la table de faits d'abord, à cause des clés étrangères)
DROP TABLE IF EXISTS dbo.Fact_Credit_Risk;
DROP TABLE IF EXISTS dbo.Dim_Client, dbo.Dim_Credit, dbo.Dim_FinancialProfile,
                     dbo.Dim_Prediction, dbo.Ref_Model;
GO

/* ---------- 0. Référentiel des modèles (traçabilité MLflow) ----------
   Valeurs de packaging/model/metadata.json (export ONNX du champion v12).
   Ajouter une ligne ici pour chaque nouvelle version chargée. */
CREATE TABLE dbo.Ref_Model (
    Model_Version   INT           NOT NULL CONSTRAINT PK_Ref_Model PRIMARY KEY,
    Model_Name      NVARCHAR(50)  NOT NULL,
    Model_Alias     NVARCHAR(20)  NOT NULL,
    Model_Run_ID    CHAR(32)      NOT NULL,
    Exported_At     DATETIME2(0)  NOT NULL
);
INSERT INTO dbo.Ref_Model VALUES
    (12, N'scoring-model', N'champion', '7cc420fd5031420e8ef9bf7fb92308ca', '2026-11-14T19:42:02');
GO

/* ---------- 1. Dimensions ---------- */

-- Client : hiérarchie Groupe d'âge (<25 / >=25, attribut sensible du Lab 8) > Tranche d'âge > Âge
CREATE TABLE dbo.Dim_Client (
    Client_SK          INT IDENTITY(1, 1) NOT NULL CONSTRAINT PK_Dim_Client PRIMARY KEY,
    Client_ID          INT           NOT NULL CONSTRAINT UQ_Dim_Client UNIQUE,   -- clé métier (OLTP)
    Age                TINYINT       NOT NULL,
    Age_Band           NVARCHAR(10)  NOT NULL,   -- 19-24, 25-34, 35-44, 45-54, 55+
    Age_Band_Order     TINYINT       NOT NULL,   -- ordre de tri pour SSAS (OrderBy = Key)
    Age_Group          NVARCHAR(10)  NOT NULL,   -- <25 / >=25
    Sex                NVARCHAR(10)  NOT NULL,   -- déduit de Personal_Status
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

-- Crédit : hiérarchies Catégorie > Objet, Durée (groupe > tranche), Montant (tranche)
CREATE TABLE dbo.Dim_Credit (
    Credit_SK              INT IDENTITY(1, 1) NOT NULL CONSTRAINT PK_Dim_Credit PRIMARY KEY,
    Credit_ID              INT           NOT NULL CONSTRAINT UQ_Dim_Credit UNIQUE,  -- clé métier (OLTP)
    Purpose                NVARCHAR(30)  NOT NULL,
    Purpose_Category       NVARCHAR(20)  NOT NULL,   -- Véhicule, Équipement, Formation, Professionnel, Autre
    Amount_Group            NVARCHAR(15)  NOT NULL,   -- <1000, 1000-2499, 2500-4999, 5000-9999, 10000+
    Amount_Group_Order      TINYINT       NOT NULL,
    Duration_Band          NVARCHAR(10)  NOT NULL,   -- <=12, 13-24, 25-36, 37-48, >48 (mois)
    Duration_Band_Order    TINYINT       NOT NULL,
    Duration_Group         NVARCHAR(10)  NOT NULL,   -- Court (<=12), Moyen (13-36), Long (>36)
    Duration_Group_Order   TINYINT       NOT NULL,
    Installment_Commitment TINYINT       NOT NULL,
    Other_Parties          NVARCHAR(20)  NOT NULL
);

-- Profil financier : dimension « junk » (une ligne par combinaison distincte)
CREATE TABLE dbo.Dim_FinancialProfile (
    Financial_Profile_SK INT IDENTITY(1, 1) NOT NULL CONSTRAINT PK_Dim_FinancialProfile PRIMARY KEY,
    Checking_Status      NVARCHAR(30)  NOT NULL,
    Savings_Status       NVARCHAR(30)  NOT NULL,
    Credit_History       NVARCHAR(40)  NOT NULL,
    Existing_Credits     TINYINT       NOT NULL,
    Other_Payment_Plans  NVARCHAR(20)  NOT NULL,
    CONSTRAINT UQ_Dim_FinancialProfile UNIQUE
        (Checking_Status, Savings_Status, Credit_History, Existing_Credits, Other_Payment_Plans)
);

-- Prédiction : version du modèle, jeu, niveau de risque, classes réelle / prédite, résultat
CREATE TABLE dbo.Dim_Prediction (
    Prediction_SK      INT IDENTITY(1, 1) NOT NULL CONSTRAINT PK_Dim_Prediction PRIMARY KEY,
    Model_Version      INT           NOT NULL,
    Model_Run_ID       CHAR(32)      NOT NULL,
    Decision_Threshold DECIMAL(9, 6) NOT NULL,
    Dataset_Split      NVARCHAR(10)  NOT NULL,   -- train / test (métriques ML : test uniquement)
    Risk_Level         NVARCHAR(10)  NOT NULL,   -- Faible (<0,30), Moyen (0,30-0,70), Élevé (>=0,70)
    Risk_Level_Order   TINYINT       NOT NULL,
    Actual_Label       NVARCHAR(10)  NOT NULL,   -- good / bad
    Predicted_Label    NVARCHAR(10)  NOT NULL,   -- good / bad
    Outcome            NCHAR(2)      NOT NULL,   -- TP, FP, TN, FN (classe positive = bad)
    Is_Correct         NVARCHAR(10)  NOT NULL,   -- Correct / Erreur
    CONSTRAINT UQ_Dim_Prediction UNIQUE
        (Model_Version, Dataset_Split, Risk_Level, Actual_Label, Predicted_Label)
);
GO

/* ---------- 2. Table de faits ---------- */
CREATE TABLE dbo.Fact_Credit_Risk (
    Fact_ID              INT IDENTITY(1, 1) NOT NULL CONSTRAINT PK_Fact_Credit_Risk PRIMARY KEY,
    Client_SK            INT           NOT NULL CONSTRAINT FK_Fact_Client    REFERENCES dbo.Dim_Client (Client_SK),
    Credit_SK            INT           NOT NULL CONSTRAINT FK_Fact_Credit    REFERENCES dbo.Dim_Credit (Credit_SK),
    Financial_Profile_SK INT           NOT NULL CONSTRAINT FK_Fact_Profile   REFERENCES dbo.Dim_FinancialProfile (Financial_Profile_SK),
    Prediction_SK        INT           NOT NULL CONSTRAINT FK_Fact_Prediction REFERENCES dbo.Dim_Prediction (Prediction_SK),
    -- Mesures additives
    Credit_Count         INT           NOT NULL,   -- toujours 1 : base de tous les taux
    Credit_Amount        BIGINT        NOT NULL,
    Duration_Months      SMALLINT      NOT NULL,
    Risk_Probability     DECIMAL(9, 6) NOT NULL,   -- additive pour calculer une moyenne (somme / nombre)
    Actual_Risk          TINYINT       NOT NULL,   -- 1 si mauvais crédit réel
    Predicted_Risk       TINYINT       NOT NULL,   -- 1 si mauvais crédit prédit
    Correct_Prediction   TINYINT       NOT NULL,
    TP                   TINYINT       NOT NULL,
    FP                   TINYINT       NOT NULL,
    TN                   TINYINT       NOT NULL,
    FN                   TINYINT       NOT NULL,
    Error_Cost           TINYINT       NOT NULL    -- coût métier : FN = 5, FP = 1 (dataset.yaml)
);
GO

/* ---------- 3. Alimentation des dimensions depuis CreditRisk_OLTP ---------- */
INSERT INTO dbo.Dim_Client
    (Client_ID, Age, Age_Band, Age_Band_Order, Age_Group, Sex, Personal_Status, Employment, Job,
     Housing, Property_Magnitude, Residence_Since, Num_Dependents, Own_Telephone, Foreign_Worker)
SELECT c.Client_ID, c.Age,
       CASE WHEN c.Age < 25 THEN N'19-24' WHEN c.Age < 35 THEN N'25-34' WHEN c.Age < 45 THEN N'35-44'
            WHEN c.Age < 55 THEN N'45-54' ELSE N'55+' END,
       CASE WHEN c.Age < 25 THEN 1 WHEN c.Age < 35 THEN 2 WHEN c.Age < 45 THEN 3
            WHEN c.Age < 55 THEN 4 ELSE 5 END,
       CASE WHEN c.Age < 25 THEN N'<25' ELSE N'>=25' END,
       CASE WHEN c.Personal_Status LIKE N'female%' THEN N'Femme' ELSE N'Homme' END,
       c.Personal_Status, c.Employment, c.Job, c.Housing, c.Property_Magnitude,
       c.Residence_Since, c.Num_Dependents, c.Own_Telephone, c.Foreign_Worker
FROM CreditRisk_OLTP.dbo.Client AS c;

INSERT INTO dbo.Dim_Credit
    (Credit_ID, Purpose, Purpose_Category, Amount_Group, Amount_Group_Order, Duration_Band,
     Duration_Band_Order, Duration_Group, Duration_Group_Order, Installment_Commitment, Other_Parties)
SELECT cr.Credit_ID, cr.Purpose,
       CASE WHEN cr.Purpose IN (N'new car', N'used car') THEN N'Véhicule'
            WHEN cr.Purpose IN (N'furniture/equipment', N'radio/tv', N'domestic appliance', N'repairs') THEN N'Équipement'
            WHEN cr.Purpose IN (N'education', N'retraining') THEN N'Formation'
            WHEN cr.Purpose = N'business' THEN N'Professionnel'
            ELSE N'Autre' END,
       CASE WHEN cr.Credit_Amount < 1000 THEN N'<1000' WHEN cr.Credit_Amount < 2500 THEN N'1000-2499'
            WHEN cr.Credit_Amount < 5000 THEN N'2500-4999' WHEN cr.Credit_Amount < 10000 THEN N'5000-9999'
            ELSE N'10000+' END,
       CASE WHEN cr.Credit_Amount < 1000 THEN 1 WHEN cr.Credit_Amount < 2500 THEN 2
            WHEN cr.Credit_Amount < 5000 THEN 3 WHEN cr.Credit_Amount < 10000 THEN 4 ELSE 5 END,
       CASE WHEN cr.Duration <= 12 THEN N'<=12' WHEN cr.Duration <= 24 THEN N'13-24'
            WHEN cr.Duration <= 36 THEN N'25-36' WHEN cr.Duration <= 48 THEN N'37-48' ELSE N'>48' END,
       CASE WHEN cr.Duration <= 12 THEN 1 WHEN cr.Duration <= 24 THEN 2
            WHEN cr.Duration <= 36 THEN 3 WHEN cr.Duration <= 48 THEN 4 ELSE 5 END,
       CASE WHEN cr.Duration <= 12 THEN N'Court' WHEN cr.Duration <= 36 THEN N'Moyen' ELSE N'Long' END,
       CASE WHEN cr.Duration <= 12 THEN 1 WHEN cr.Duration <= 36 THEN 2 ELSE 3 END,
       cr.Installment_Commitment, cr.Other_Parties
FROM CreditRisk_OLTP.dbo.Credit AS cr;

INSERT INTO dbo.Dim_FinancialProfile
    (Checking_Status, Savings_Status, Credit_History, Existing_Credits, Other_Payment_Plans)
SELECT DISTINCT f.Checking_Status, f.Savings_Status, f.Credit_History, f.Existing_Credits, f.Other_Payment_Plans
FROM CreditRisk_OLTP.dbo.FinancialProfile AS f;

-- Toutes les combinaisons observées (version, jeu, niveau de risque, réel, prédit)
WITH p AS (
    SELECT pr.Model_Version, pr.Decision_Threshold, cr.Dataset_Split,
           CASE WHEN pr.Risk_Probability < 0.30 THEN N'Faible'
                WHEN pr.Risk_Probability < 0.70 THEN N'Moyen' ELSE N'Élevé' END AS Risk_Level,
           CASE WHEN pr.Risk_Probability < 0.30 THEN 1
                WHEN pr.Risk_Probability < 0.70 THEN 2 ELSE 3 END AS Risk_Level_Order,
           cr.Actual_Risk, pr.Predicted_Risk
    FROM CreditRisk_OLTP.dbo.Prediction AS pr
    JOIN CreditRisk_OLTP.dbo.Credit AS cr ON cr.Credit_ID = pr.Credit_ID
)
INSERT INTO dbo.Dim_Prediction
    (Model_Version, Model_Run_ID, Decision_Threshold, Dataset_Split, Risk_Level, Risk_Level_Order,
     Actual_Label, Predicted_Label, Outcome, Is_Correct)
SELECT DISTINCT p.Model_Version, m.Model_Run_ID, p.Decision_Threshold, p.Dataset_Split,
       p.Risk_Level, p.Risk_Level_Order,
       CASE WHEN p.Actual_Risk = 1 THEN N'bad' ELSE N'good' END,
       CASE WHEN p.Predicted_Risk = 1 THEN N'bad' ELSE N'good' END,
       CASE WHEN p.Actual_Risk = 1 AND p.Predicted_Risk = 1 THEN N'TP'
            WHEN p.Actual_Risk = 0 AND p.Predicted_Risk = 1 THEN N'FP'
            WHEN p.Actual_Risk = 0 AND p.Predicted_Risk = 0 THEN N'TN'
            ELSE N'FN' END,
       CASE WHEN p.Actual_Risk = p.Predicted_Risk THEN N'Correct' ELSE N'Erreur' END
FROM p
JOIN dbo.Ref_Model AS m ON m.Model_Version = p.Model_Version;   -- la version doit exister dans Ref_Model, sinon ses lignes sont ignorées
GO

/* ---------- 4. Alimentation de la table de faits ---------- */
INSERT INTO dbo.Fact_Credit_Risk
    (Client_SK, Credit_SK, Financial_Profile_SK, Prediction_SK, Credit_Count, Credit_Amount,
     Duration_Months, Risk_Probability, Actual_Risk, Predicted_Risk, Correct_Prediction,
     TP, FP, TN, FN, Error_Cost)
SELECT dc.Client_SK, dcr.Credit_SK, dfp.Financial_Profile_SK, dp.Prediction_SK,
       1, cr.Credit_Amount, cr.Duration, pr.Risk_Probability,
       cr.Actual_Risk, pr.Predicted_Risk,
       CASE WHEN cr.Actual_Risk = pr.Predicted_Risk THEN 1 ELSE 0 END,
       CASE WHEN cr.Actual_Risk = 1 AND pr.Predicted_Risk = 1 THEN 1 ELSE 0 END,
       CASE WHEN cr.Actual_Risk = 0 AND pr.Predicted_Risk = 1 THEN 1 ELSE 0 END,
       CASE WHEN cr.Actual_Risk = 0 AND pr.Predicted_Risk = 0 THEN 1 ELSE 0 END,
       CASE WHEN cr.Actual_Risk = 1 AND pr.Predicted_Risk = 0 THEN 1 ELSE 0 END,
       CASE WHEN cr.Actual_Risk = 1 AND pr.Predicted_Risk = 0 THEN 5
            WHEN cr.Actual_Risk = 0 AND pr.Predicted_Risk = 1 THEN 1 ELSE 0 END
FROM CreditRisk_OLTP.dbo.Prediction AS pr
JOIN CreditRisk_OLTP.dbo.Credit           AS cr ON cr.Credit_ID = pr.Credit_ID
JOIN CreditRisk_OLTP.dbo.FinancialProfile AS f  ON f.Credit_ID = pr.Credit_ID
JOIN dbo.Dim_Client AS dc  ON dc.Client_ID = cr.Client_ID
JOIN dbo.Dim_Credit AS dcr ON dcr.Credit_ID = cr.Credit_ID
JOIN dbo.Dim_FinancialProfile AS dfp
     ON  dfp.Checking_Status = f.Checking_Status AND dfp.Savings_Status = f.Savings_Status
     AND dfp.Credit_History = f.Credit_History AND dfp.Existing_Credits = f.Existing_Credits
     AND dfp.Other_Payment_Plans = f.Other_Payment_Plans
JOIN dbo.Dim_Prediction AS dp
     ON  dp.Model_Version = pr.Model_Version AND dp.Dataset_Split = cr.Dataset_Split
     AND dp.Risk_Level = CASE WHEN pr.Risk_Probability < 0.30 THEN N'Faible'
                              WHEN pr.Risk_Probability < 0.70 THEN N'Moyen' ELSE N'Élevé' END
     AND dp.Actual_Label = CASE WHEN cr.Actual_Risk = 1 THEN N'bad' ELSE N'good' END
     AND dp.Predicted_Label = CASE WHEN pr.Predicted_Risk = 1 THEN N'bad' ELSE N'good' END;
GO

/* ---------- 5. Index sur les clés étrangères (requêtes SQL du benchmark) ---------- */
CREATE INDEX IX_Fact_Client     ON dbo.Fact_Credit_Risk (Client_SK);
CREATE INDEX IX_Fact_Credit     ON dbo.Fact_Credit_Risk (Credit_SK);
CREATE INDEX IX_Fact_Profile    ON dbo.Fact_Credit_Risk (Financial_Profile_SK);
CREATE INDEX IX_Fact_Prediction ON dbo.Fact_Credit_Risk (Prediction_SK);
GO

/* ---------- 6. Contrôles ---------- */
-- Attendu : 1000 clients, 1000 crédits, 217 profils financiers, 15 combinaisons de prédiction, 1000 faits
SELECT 'Dim_Client' AS Table_Name, COUNT(*) AS Nb FROM dbo.Dim_Client
UNION ALL SELECT 'Dim_Credit', COUNT(*) FROM dbo.Dim_Credit
UNION ALL SELECT 'Dim_FinancialProfile', COUNT(*) FROM dbo.Dim_FinancialProfile
UNION ALL SELECT 'Dim_Prediction', COUNT(*) FROM dbo.Dim_Prediction
UNION ALL SELECT 'Fact_Credit_Risk', COUNT(*) FROM dbo.Fact_Credit_Risk;

-- Attendu : mêmes totaux que l'OLTP -> 1000 crédits, 300 réels, 635 prédits, 3 271 258
SELECT SUM(Credit_Count) AS Nb_Credits, SUM(Actual_Risk) AS Bad_Reels, SUM(Predicted_Risk) AS Bad_Predits,
       SUM(CAST(Credit_Amount AS BIGINT)) AS Montant_Total
FROM dbo.Fact_Credit_Risk;

-- Attendu (jeu de test, = reports/metrics.json) : TN 67, FP 73, FN 7, TP 53 ; coût 108 ; recall 0,8833 ; accuracy 0,6000
SELECT SUM(f.TN) AS TN, SUM(f.FP) AS FP, SUM(f.FN) AS FN, SUM(f.TP) AS TP,
       SUM(f.Error_Cost) AS Cout_Metier,
       CAST(1.0 * SUM(f.TP) / NULLIF(SUM(f.TP) + SUM(f.FN), 0) AS DECIMAL(6, 4)) AS Recall,
       CAST(1.0 * SUM(f.Correct_Prediction) / SUM(f.Credit_Count) AS DECIMAL(6, 4)) AS Accuracy
FROM dbo.Fact_Credit_Risk AS f
JOIN dbo.Dim_Prediction AS dp ON dp.Prediction_SK = f.Prediction_SK
WHERE dp.Dataset_Split = N'test';

-- Aperçu : taux de mauvais crédits réel et prédit par tranche d'âge (Q3 du plan)
SELECT dc.Age_Group, dc.Age_Band, SUM(f.Credit_Count) AS Nb,
       CAST(1.0 * SUM(f.Actual_Risk)    / SUM(f.Credit_Count) AS DECIMAL(5, 3)) AS Taux_Bad_Reel,
       CAST(1.0 * SUM(f.Predicted_Risk) / SUM(f.Credit_Count) AS DECIMAL(5, 3)) AS Taux_Bad_Predit
FROM dbo.Fact_Credit_Risk AS f
JOIN dbo.Dim_Client AS dc ON dc.Client_SK = f.Client_SK
GROUP BY dc.Age_Group, dc.Age_Band, dc.Age_Band_Order
ORDER BY dc.Age_Band_Order;
