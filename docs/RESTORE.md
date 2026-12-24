# Database restoration and replication

## 1. Original databases

Create the original databases using:

- sql/01_CreditRisk_OLTP.sql
- sql/02_CreditRisk_DW.sql

Enable SQLCMD Mode in SSMS for the OLTP script.
Adapt the DataPath variable to your local data directory.

The original databases contain 1000 credit records.

## 2. Backup and restoration

Create a COPY_ONLY backup with CHECKSUM of each
original database using SQL Server Management Studio.

Restore each backup under the following names:

| Volume | OLTP database | DW database |
|---|---|---|
| 10K | CreditRisk_OLTP_10K | CreditRisk_DW_10K |
| 100K | CreditRisk_OLTP_100K | CreditRisk_DW_100K |
| 1M | CreditRisk_OLTP_1M | CreditRisk_DW_1M |

Use distinct physical data and log files for each database.

Do not overwrite the original databases.

## 3. Storage configuration for 1M

The experimental 1M databases used:

- Recovery model: SIMPLE
- Initial data file size: 1024 MB
- Initial log file size: 512 MB
- Data file growth: 256 MB
- Log file growth: 128 MB

Relational database files were stored on drive D.
SSAS storage remained on drive C.

Adapt these paths to your environment.

## 4. Data replication

Execute the corresponding replication script only
on databases freshly restored from the original backups.

- sql/03_Generate_10K.sql
- sql/04_Generate_100K.sql
- sql/05_Generate_1M.sql

The replication preserves the original schema,
indexes, relationships and prediction values.

The 1M replication uses 20 transactions per database,
with a CHECKPOINT after each transaction.

Replicated records are synthetic copies, not new
independent observations or new model predictions.

## 5. Harmonization and validation

Credit_Amount must use BIGINT in all Data Warehouses.

The current DW creation script already uses BIGINT.
Script 06 documents the historical harmonization.

Execute:

- sql/07_Update_Statistics.sql
- sql/08_Validation.sql

The validation script should return eight PASS results.

## 6. SSAS deployment

Open the corresponding SSAS multidimensional project.

Adapt the data source connection and deployment server.

Grant the SSAS service account read access to the
corresponding Data Warehouse.

Deploy and perform Process Full.

The Credit Amount measure and its source must use BigInt.

## 7. Reproducibility limitations

Replication and validation scripts were reconstructed
after the experiments and have not been retested.

The original benchmark scripts and final measured
results are preserved in the repository.

The reconstructed scripts must not be executed on
the existing experimental databases.

Scripts 03 through 07 require SQLCMD Mode in SSMS
to stop execution when a SQL error occurs.
