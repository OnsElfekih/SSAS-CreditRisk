:ON ERROR EXIT

/*
Reconstructed data type harmonization script.
Align Credit_Amount across all four Data Warehouses.
*/

USE CreditRisk_DW;
GO

ALTER TABLE dbo.Fact_Credit_Risk
ALTER COLUMN Credit_Amount BIGINT NOT NULL;
GO

USE CreditRisk_DW_10K;
GO

ALTER TABLE dbo.Fact_Credit_Risk
ALTER COLUMN Credit_Amount BIGINT NOT NULL;
GO

USE CreditRisk_DW_100K;
GO

ALTER TABLE dbo.Fact_Credit_Risk
ALTER COLUMN Credit_Amount BIGINT NOT NULL;
GO

USE CreditRisk_DW_1M;
GO

ALTER TABLE dbo.Fact_Credit_Risk
ALTER COLUMN Credit_Amount BIGINT NOT NULL;
GO

