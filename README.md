# SSAS Credit Risk Analysis

## Authors

- Ons ELFEKIH
- Eya GUIZANI

## Project overview

This project integrates machine learning credit risk
predictions into a multidimensional OLAP cube using
SQL Server Analysis Services (SSAS).

The objective is to evaluate the analytical and
performance benefits of SSAS compared with relational
SQL architectures.

The project does not aim to retrain or improve the
machine learning model.

## Interactive Visualization

**CreditRisk Analytics**

[Open the public application](https://creditrisk-analytics-713179526225.europe-west1.run.app)

The Streamlit application provides six interactive pages:

- Credit risk overview.
- Multidimensional risk analysis.
- OLAP explorer with Slice, Dice, Drill-down, Roll-up and Pivot.
- Machine learning model evaluation.
- SQL Server and SSAS performance comparison.
- Project architecture and contributions.

### Application versions

| Feature | Native version | Public version |
|---|---|---|
| Git branch | main | cloud-deployment |
| Data source | Live SSAS cube | SSAS snapshot |
| Analytical engine | SSAS / MDX | Python / Pandas |
| ADOMD.NET required | Yes | No |
| Hosting | Local Windows environment | Google Cloud Run |

The public application uses a snapshot exported from the original SSAS cube. It does not execute live MDX queries.

The snapshot contains 1,000 observations, 39 columns,
17 OLAP attributes and metadata for three hierarchies.

The snapshot engine supports 12 base measures and
10 calculated measures.

### Validation

- 39/39 standalone snapshot tests passed.
- 12/12 direct SSAS versus snapshot parity test groups passed.
- 9/9 public application functional checks passed.
- Access with the local computer powered off was verified.

The performance benchmark displayed in the application
uses the original SQL Server and SSAS experimental
results, not Cloud Run execution times.

See the [visualization documentation](visualization/README.md)
for installation, testing, snapshot extraction and
deployment instructions.

The public service is subject to Google Cloud availability
and billing conditions.


## Architecture

German Credit Dataset
    -> MLflow / ONNX predictions
    -> CSV export
    -> SQL Server OLTP
    -> Data Warehouse
    -> SSAS Multidimensional Cube
    -> MDX Analysis

The project uses SQL scripts for data integration,
without SSIS or Power BI.

## Dataset and machine learning model

- Dataset: German Credit
- Original observations: 1,000
- Training set: 800
- Test set: 200
- Model version: 12
- Model alias: champion
- Decision threshold: 0.3182
- Positive class: Bad credit risk

Dataset source:
https://doi.org/10.24432/C5NC77

## Data Warehouse

The dimensional model follows a star schema.

Fact table:

- Fact_Credit_Risk

Dimensions:

- Dim_Client
- Dim_Credit
- Dim_FinancialProfile
- Dim_Prediction

The fact table stores one credit application per
model version.

## SSAS cube

Cube name: CreditRisk_Cube

The cube contains four dimensions, twelve base
measures and ten calculated measures.

Calculated measures include:

- Average credit amount
- Average duration
- Actual Bad rate
- Predicted Bad rate
- Average risk probability
- Accuracy
- Precision
- Recall
- F1 Score
- Average error cost

Hierarchies support navigation by age, credit purpose
and credit duration.

## OLAP experiments

| ID | Experiment | Objective |
|---|---|---|
| E01 | Slice | Evaluate predictions on the test set |
| E02 | Dice | Analyze selected age and duration segments |
| E03 | Drill-down | Navigate through age hierarchy levels |
| E04 | Roll-up | Aggregate credit purpose categories |
| E05 | Cross-analysis | Analyze financial profile segments |
| E06 | Pivot | Exchange analytical axes |

SQL and MDX queries are available in
experiments/queries/.

## Model evaluation

Results on the original test set:

| Metric | Value |
|---|---:|
| Test observations | 200 |
| True positives | 53 |
| True negatives | 67 |
| False positives | 73 |
| False negatives | 7 |
| Accuracy | 60.00% |
| Precision | 42.06% |
| Recall | 88.33% |
| F1 Score | 56.99% |
| Error cost | 108 |

## Performance benchmark

Three architectures are compared:

- SQL Server OLTP
- SQL Server Data Warehouse
- SSAS Multidimensional

The benchmark uses the E02 Dice query.

Four data volumes are evaluated:

- 1,000 records
- 10,000 records
- 100,000 records
- 1,000,000 records

Each architecture is evaluated under warm and cold
cache conditions with 20 measurements per condition.

Total measured executions: 480.

## Final performance results

Mean execution time in milliseconds.

| Volume | Cache | OLTP | DW | SSAS |
|---|---|---:|---:|---:|
| 1K | Warm | 7.93 | 6.60 | 6.09 |
| 1K | Cold | 9.22 | 9.91 | 8.37 |
| 10K | Warm | 35.01 | 28.89 | 6.04 |
| 10K | Cold | 43.65 | 31.92 | 10.32 |
| 100K | Warm | 48.82 | 51.27 | 5.31 |
| 100K | Cold | 96.13 | 110.46 | 23.41 |
| 1M | Warm | 427.90 | 436.02 | 5.86 |
| 1M | Cold | 474.41 | 507.23 | 34.84 |

At one million records, SSAS achieves:

- 73.08x speedup over OLTP with warm cache.
- 74.47x speedup over DW with warm cache.
- 13.62x speedup over OLTP with cold cache.
- 14.56x speedup over DW with cold cache.

SSAS achieves the lowest mean execution time in all
eight tested volume and cache combinations.

The relational Data Warehouse does not consistently
outperform the transactional database.

## Repository structure

    data/
        Original dataset and exported predictions

    sql/
        Database creation, replication and validation

    ssas/
        Multidimensional projects for all four volumes

    experiments/
        PowerShell benchmark scripts
        queries/
            SQL and MDX analytical queries
        final_results/
            Final CSV benchmark results
        execution_plans/
            SQL execution plans and SSAS traces

    docs/
        Database restoration and reproduction guide

    visualization/
        Streamlit application
        SSAS snapshot and metadata
        Analytical services and validation tests

    Dockerfile
        Public application container

    .dockerignore
        Docker build context exclusions


## Requirements

- Microsoft SQL Server
- SQL Server Analysis Services in Multidimensional mode
- SQL Server Management Studio
- Visual Studio with Analysis Services Projects
- Windows PowerShell 5.1
- Microsoft ADOMD.NET

## Reproduction

1. Clone the repository.
2. Configure the local dataset path.
3. Create the OLTP database.
4. Create the Data Warehouse.
5. Restore and replicate databases for larger volumes.
6. Update SQL Server statistics.
7. Validate relational data.
8. Configure and deploy the SSAS projects.
9. Process the cubes.
10. Execute the analytical queries.
11. Run the benchmark scripts.

See [Database restoration guide](docs/RESTORE.md).

Adapt server names, database connections, local paths
and the ADOMD.NET library path before execution.

The original environment uses ASUS_ONS for SQL Server
and ASUS_ONS\SSASDEV for Analysis Services.

Cold-cache benchmarks require administrative
permissions and should run on an isolated test instance.

## Limitations

- Larger volumes contain synthetic copies of the
  original 1,000 observations.
- Replication may influence compression and caching.
- Performance measurements focus on the E02 query.
- SQL and SSAS cache-clearing mechanisms differ.
- Results depend on the local hardware configuration.
- SQL indexes were not optimized after the benchmark.
- Cube processing time is excluded from query timings.
- No statistical significance tests were performed.
- Reconstructed SQL and MDX scripts have not been
  retested after repository preparation.

## Conclusion

The experiments demonstrate how multidimensional
modeling supports credit risk analysis through reusable
measures, hierarchies and OLAP operations.

The benchmark demonstrates the query performance
benefits of SSAS for the tested analytical workload.

## Scientific Article

The article presents the proposed architecture,
OLAP experiments, SQL Server and SSAS performance
comparison, execution plan analysis, contributions
and limitations.

Authors: Ons ELFEKIH and Eya GUIZANI.

[Read the scientific article (PDF)](docs/article/article_SSAS.pdf)

