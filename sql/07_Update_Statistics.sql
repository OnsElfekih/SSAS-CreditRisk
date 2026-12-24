:ON ERROR EXIT

/*
Update statistics before the performance benchmark.
Run after creating and loading all experimental databases.
*/

USE CreditRisk_OLTP;
GO

UPDATE STATISTICS dbo.Client WITH FULLSCAN;
UPDATE STATISTICS dbo.Credit WITH FULLSCAN;
UPDATE STATISTICS dbo.FinancialProfile WITH FULLSCAN;
UPDATE STATISTICS dbo.Prediction WITH FULLSCAN;
GO

USE CreditRisk_DW;
GO

UPDATE STATISTICS dbo.Dim_Client WITH FULLSCAN;
UPDATE STATISTICS dbo.Dim_Credit WITH FULLSCAN;
UPDATE STATISTICS dbo.Dim_FinancialProfile WITH FULLSCAN;
UPDATE STATISTICS dbo.Dim_Prediction WITH FULLSCAN;
UPDATE STATISTICS dbo.Fact_Credit_Risk WITH FULLSCAN;
GO
/*
Update statistics before the performance benchmark.
Run after creating and loading all experimental databases.
*/

USE CreditRisk_OLTP_10K;
GO

UPDATE STATISTICS dbo.Client WITH FULLSCAN;
UPDATE STATISTICS dbo.Credit WITH FULLSCAN;
UPDATE STATISTICS dbo.FinancialProfile WITH FULLSCAN;
UPDATE STATISTICS dbo.Prediction WITH FULLSCAN;
GO

USE CreditRisk_DW_10K;
GO

UPDATE STATISTICS dbo.Dim_Client WITH FULLSCAN;
UPDATE STATISTICS dbo.Dim_Credit WITH FULLSCAN;
UPDATE STATISTICS dbo.Dim_FinancialProfile WITH FULLSCAN;
UPDATE STATISTICS dbo.Dim_Prediction WITH FULLSCAN;
UPDATE STATISTICS dbo.Fact_Credit_Risk WITH FULLSCAN;
GO

/*
Update statistics before the performance benchmark.
Run after creating and loading all experimental databases.
*/

USE CreditRisk_OLTP_100K;
GO

UPDATE STATISTICS dbo.Client WITH FULLSCAN;
UPDATE STATISTICS dbo.Credit WITH FULLSCAN;
UPDATE STATISTICS dbo.FinancialProfile WITH FULLSCAN;
UPDATE STATISTICS dbo.Prediction WITH FULLSCAN;
GO

USE CreditRisk_DW_100K;
GO

UPDATE STATISTICS dbo.Dim_Client WITH FULLSCAN;
UPDATE STATISTICS dbo.Dim_Credit WITH FULLSCAN;
UPDATE STATISTICS dbo.Dim_FinancialProfile WITH FULLSCAN;
UPDATE STATISTICS dbo.Dim_Prediction WITH FULLSCAN;
UPDATE STATISTICS dbo.Fact_Credit_Risk WITH FULLSCAN;
GO

/*
Update statistics before the performance benchmark.
Run after creating and loading all experimental databases.
*/

USE CreditRisk_OLTP_1M;
GO

UPDATE STATISTICS dbo.Client WITH FULLSCAN;
UPDATE STATISTICS dbo.Credit WITH FULLSCAN;
UPDATE STATISTICS dbo.FinancialProfile WITH FULLSCAN;
UPDATE STATISTICS dbo.Prediction WITH FULLSCAN;
GO

USE CreditRisk_DW_1M;
GO

UPDATE STATISTICS dbo.Dim_Client WITH FULLSCAN;
UPDATE STATISTICS dbo.Dim_Credit WITH FULLSCAN;
UPDATE STATISTICS dbo.Dim_FinancialProfile WITH FULLSCAN;
UPDATE STATISTICS dbo.Dim_Prediction WITH FULLSCAN;
UPDATE STATISTICS dbo.Fact_Credit_Risk WITH FULLSCAN;
GO


