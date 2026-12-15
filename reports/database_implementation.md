# Database Implementation Report

## E-Commerce Sales Analytics Platform

## 1. Overview

This report documents the implementation of the relational database and automated data ingestion pipeline for the E-Commerce Sales Analytics Platform.

The implementation transforms validated processed CSV datasets into a structured MySQL relational database for subsequent business analytics, visualization and application development.

## 2. Database Environment

| Component | Configuration |
|---|---|
| Database management system | MySQL |
| Server version | 8.0.44 |
| Database management tool | MySQL Workbench 8.0 CE |
| Database name | ecommerce_analytics |
| Storage engine | InnoDB |
| Character set | utf8mb4 |
| Default collation | utf8mb4_0900_ai_ci |
| Application account | ecommerce_app |
| Application privileges | SELECT, INSERT |
| Database connectivity | MySQL Connector/Python |
| Credential management | Environment variables and python-dotenv |

## 3. Physical Database Schema

| Schema attribute | Verified count |
|---|---:|
| Database tables | 10 |
| CSV column definitions | 194 |
| MySQL column definitions | 195 |
| Non-nullable database columns | 143 |
| Nullable database columns | 52 |
| Primary key constraints | 10 |
| Foreign key constraints | 10 |
| UNIQUE constraints | 2 |
| CHECK constraints | 22 |
| Total relational constraints | 44 |
| Auto-increment columns | 1 |

The additional MySQL column, geolocation_id, provides a database-generated surrogate primary key for geographical observations.

All ten tables use the InnoDB storage engine to support transactional operations and relational integrity.

## 4. Secure Database Connectivity

A reusable database connectivity module was implemented in src/data/db_connection.py.

The module provides:

- Environment-based database configuration.
- Configuration validation.
- Dedicated application account authentication.
- Explicit transaction management.
- Automatic connection cleanup.
- Exception-driven rollback.

Actual database credentials are stored locally in the excluded .env file. A version-controlled .env.example file provides a reproducible configuration template without exposing credentials.

## 5. Automated Data Ingestion Pipeline

The ingestion pipeline was implemented in src/data/ingest_data.py using a metadata-driven architecture.

The implementation includes:

- Dependency-aware table configuration.
- Dynamic MySQL schema discovery.
- CSV and database schema alignment.
- Explicit data type conversion.
- Missing-value preservation.
- Exact decimal monetary conversion.
- Generator-based CSV processing.
- Parameterized SQL generation.
- Batch insertion using executemany().
- Pre-ingestion readiness verification.
- Duplicate ingestion prevention.
- Transaction rollback and commit management.
- Command-line argument parsing.
- Independent post-commit verification.

The initial ingestion uses a default batch size of 1,000 records and a single transaction covering all ten destination tables.

## 6. Full Dry-Run Verification

Before database insertion, the complete processed dataset was validated using the ingestion conversion and batching pipeline.

| Verification metric | Actual result |
|---|---:|
| Validated tables | 10 |
| Validated records | 1,308,108 |
| Converted field values | 21,479,593 |
| Processed batches | 1,314 |
| Missing values | 158,950 |
| Columns containing missing values | 52 |
| Monetary reconciliation checks | 3/3 |
| Database insertions | 0 |

**Status: PASSED**

## 7. Controlled Pilot Ingestion

A rollback-only pilot ingestion was performed using the category_translation and geolocation_zip_lookup reference tables.

| Verification metric | Actual result |
|---|---:|
| Pilot tables | 2 |
| Inserted test records | 19,088 |
| Rolled-back records | 19,088 |
| Remaining database records | 0 |

Actual batch insertion, exception-driven transaction rollback and independent post-rollback verification were successful.

**Status: PASSED**

## 8. Full Database Ingestion

All ten processed datasets were successfully inserted and committed to MySQL.

| Database table | Expected records | Committed records |
|---|---:|---:|
| category_translation | 73 | 73 |
| geolocation_zip_lookup | 19,015 | 19,015 |
| customers | 99,441 | 99,441 |
| sellers | 3,095 | 3,095 |
| products | 32,951 | 32,951 |
| geolocation | 738,332 | 738,332 |
| orders | 99,441 | 99,441 |
| order_items | 112,650 | 112,650 |
| payments | 103,886 | 103,886 |
| reviews | 99,224 | 99,224 |
| **Total** | **1,308,108** | **1,308,108** |

Independent post-commit verification confirmed that all ten database tables matched their expected record counts.

**Status: PASSED**

## 9. Financial Integrity Reconciliation

Monetary totals were verified during the full dry run, before transaction commit and after transaction commit.

| Financial attribute | Verified total (BRL) |
|---|---:|
| order_items.price | 13,591,643.70 |
| order_items.freight_value | 2,251,909.54 |
| payments.payment_value | 16,008,872.12 |

All three aggregate monetary values matched the previously validated processed dataset benchmarks.

**Status: PASSED**

## 10. Engineering and Security Decisions

- Preserve original processed dataset attributes.
- Generate the geographical surrogate identifier within MySQL.
- Preserve standardized ZIP prefixes as textual identifiers.
- Use exact decimal representation for monetary values.
- Maintain enabled foreign key and unique checks.
- Use strict SQL mode.
- Avoid destructive automatic recovery operations.
- Prevent repeated ingestion into populated tables.
- Separate connection management from ingestion logic.
- Apply the principle of least privilege.
- Maintain atomicity during the initial database ingestion.

## 11. Current Implementation Limitations

The ingestion pipeline is designed for an initial database load rather than incremental synchronization.

Concurrent writes during ingestion are outside the current supported operating model.

Successful row-count and aggregate monetary reconciliation do not independently establish complete field-level equivalence between the processed CSV datasets and MySQL records.

Execution duration and storage consumption have not yet been recorded.

## 12. Implementation Status

| Implementation stage | Status |
|---|---|
| MySQL environment verification | Completed |
| Physical database design | Completed |
| Database and table creation | Completed |
| Secure Python database connectivity | Completed |
| Full dry-run verification | Completed |
| Controlled pilot ingestion | Completed |
| Full database ingestion | Completed |
| Post-commit verification | Completed |
| Comprehensive database integrity validation | Completed |
| Indexing and query optimization | Pending |
| Analytical SQL views | Pending |
| Final documentation and version control | Pending |

The automated initial database ingestion has been successfully completed. The populated relational database is ready for indexing and optimization.

## 13. Post-Ingestion Database Integrity Validation

Following successful database ingestion, comprehensive integrity validation was performed against the populated MySQL relational database.

The validation queries are maintained in `sql/03_validate_database.sql`.

### 13.1 Entity and Referential Integrity

| Validation metric | Result |
|---|---:|
| Primary key constraints validated | 10/10 |
| Additional UNIQUE constraints validated | 2/2 |
| Foreign key relationships validated | 10/10 |
| Duplicate primary key records | 0 |
| NULL primary key records | 0 |
| Orphan foreign key references | 0 |
| Legitimate optional NULL references | 895 |
| Customer records without corresponding orders | 0 |

**Status: PASSED**

### 13.2 Missing-Value and Nullability Reconciliation

Dynamic SQL was implemented using INFORMATION_SCHEMA, GROUP_CONCAT, PREPARE and EXECUTE to calculate column-level NULL counts.

The exported audit results were reconciled against the processed schema metadata using `scripts/verify_database_nullability.py`.

| Validation metric | Result |
|---|---:|
| Validated columns | 195 |
| Nullable columns | 52 |
| Non-nullable columns | 143 |
| Total NULL values | 158,950 |
| Invalid NULL values | 0 |
| Column-level mismatches | 0 |

**Status: PASSED**

### 13.3 Geographical and Category Enrichment

The geographical enrichment audit compared inherited customer and seller reference attributes against the ZIP lookup table.

| Metric | Result |
|---|---:|
| Customer ZIP references matched | 99,163 |
| Seller ZIP references matched | 3,088 |
| Unique ZIP references | 19,015 |
| Detailed geographical observations | 738,332 |
| Valid coordinate observations | 738,305 |
| Suspicious coordinate observations | 27 |
| Original category translations | 71 |
| Supplemental category translations | 2 |
| Products with original translations | 32,328 |
| Products with supplemental translations | 13 |
| Products with missing categories | 610 |

**Status: PASSED**

### 13.4 Data Quality and Analytical Eligibility

Quality indicators and selected analytical eligibility rules were audited across orders, order items, payments, reviews, products, customers, sellers and geographical ZIP references.

| Quality indicator | Preserved count |
|---|---:|
| Orders with temporal anomalies | 1,382 |
| Orders with missing timestamps | 2,980 |
| Delivered orders with unexpected missing timestamps | 23 |
| Zero-freight records | 383 |
| Payment quality issues | 11 |
| Reviews containing written feedback | 42,687 |
| Records with repeated review identifiers | 1,603 |
| Products with incomplete information | 611 |
| Products with physical measurement issues | 6 |
| Customers with geographical quality issues | 13,471 |
| Sellers with geographical quality issues | 386 |
| Distance-eligible ZIP references | 15,398 |

The executed quality and eligibility audits reported zero mismatches for the tested conditions.

**Status: PASSED**

### 13.5 Order-Level Financial Reconciliation

Order Items and Payments were independently aggregated by order_id before joining with Orders to prevent join fanout.

A financial difference exceeding BRL 0.01 in absolute value was classified as a discrepancy.

| Metric | Result |
|---|---:|
| Total orders | 99,441 |
| Orders missing item records | 775 |
| Orders missing payment records | 1 |
| Financially comparable orders | 98,665 |
| Reconciled orders | 98,362 |
| Financial discrepancies | 303 |
| Orders with insufficient financial data | 776 |
| Reconciliation rate among comparable orders | 99.6929% |

All reconciliation counts matched the previously validated processed dataset benchmarks.

Existing financial discrepancies were preserved rather than modified through unsupported adjustments.

**Status: PASSED**

### 13.6 Validation Techniques

The database validation implementation includes:

- Common Table Expressions (CTEs).
- Conditional aggregation.
- Primary and composite key uniqueness checks.
- SQL anti-joins.
- NULL-safe equality comparisons.
- Dynamic SQL and prepared statements.
- SQL window functions.
- Order-level pre-aggregation.
- GROUP BY WITH ROLLUP.
- Python-based metadata reconciliation.
- Consolidated baseline regression checks.

### 13.7 Validation Scope and Limitations

All validation operations were non-destructive.

The audits verify relational integrity, missing-value counts, enrichment consistency, selected quality and eligibility rules, and aggregate financial reconciliation.

These checks do not constitute exhaustive field-by-field equivalence testing or independent verification of real-world geographical accuracy.

The validated relational database provides the foundation for subsequent indexing, query optimization, analytical SQL views and business intelligence development.

## 14. Database Indexing and Query Optimization

An evidence-based indexing strategy was implemented to improve analytical query performance while preserving database integrity.

### 14.1 Index Implementation

The database originally contained 19 indexes, including 10 clustered primary indexes and 9 secondary indexes.

Two additional composite indexes were implemented on the `orders` table.

| Index | Indexed columns |
|---|---|
| idx_orders_purchase_status | order_purchase_timestamp, order_status |
| idx_orders_status_purchase | order_status, order_purchase_timestamp |

The final database contains 21 indexes.

### 14.2 Benchmarking Methodology

Automated performance benchmarking was implemented in `scripts/benchmark_database.py`.

The methodology includes:

- Six representative SQL queries.
- One warm-up execution per query.
- Five measured executions per query.
- Median-based performance comparison.
- EXPLAIN ANALYZE execution plans.
- Three staged index configurations.
- Preservation of raw execution plans and benchmark results.

A total of 108 benchmark executions were performed across the three configurations.

### 14.3 Performance Results

All execution times are reported in milliseconds.

| Query | Baseline | Index A | Both indexes |
|---|---:|---:|---:|
| Primary key lookup | N/A | N/A | N/A |
| Product lookup | 0.022 | 0.0227 | 0.0234 |
| Date-range filtering | 79.7 | 4.52 | 4.94 |
| Canceled orders | 192 | 206 | 5.96 |
| Delivered orders | 190 | 196 | 417 |
| Status and date filtering | 120 | 6.12 | 8.90 |

| Optimized query | Execution time reduction | Speedup |
|---|---:|---:|
| Date-range filtering | 93.80% | 16.13x |
| Canceled orders | 96.90% | 32.21x |
| Status and date filtering | 92.58% | 13.48x |

The delivered-orders query experienced a performance regression because the optimizer selected a non-covering secondary index for a condition matching approximately 97% of order records.

An alternative query using IGNORE INDEX restored full-table-scan access and completed in 211 ms during a single execution.

Both composite indexes were retained because of their demonstrated benefits for selective analytical workloads.

### 14.4 Storage and Regression Validation

The reported database allocation was 286.50 MiB, including approximately 194.22 MiB of clustered data and 92.28 MiB of secondary index storage.

The reported storage measurements remained unchanged after index creation. Therefore, the incremental storage cost of the new indexes could not be reliably quantified.

All 13 consolidated database health checks passed following index implementation.

### 14.5 Benchmark Limitations

The measurements represent instrumented server-side execution times under warm-cache conditions.

Performance improvements apply to the selected benchmark workload and should not be generalized to every possible analytical query.

Primary key lookup timing was excluded from representative comparisons because MySQL retrieved the record before iterator execution.

**Status: COMPLETED**

## 15. Analytical SQL Views

Two reusable analytical views were implemented in `sql/05_create_views.sql`.

### 15.1 Order-Level Financial View

**View name:** `vw_order_financials`

**Granularity:** One record per order.

The view provides order-level customer information, purchase timestamps, item totals, freight charges, payment totals and financial reconciliation status.

Order items and payments are independently aggregated before joining to prevent join fanout.

Missing financial information is preserved as NULL.

### 15.2 Order-Item Analytical View

**View name:** `vw_order_item_details`

**Granularity:** One record per order item.

The view combines order items with their corresponding orders, customers, products and sellers.

It provides reusable attributes for product, category, seller, geographical and financial analysis.

### 15.3 View Validation

| Validation metric | Actual result |
|---|---:|
| Order-level records | 99,441 |
| Unique orders | 99,441 |
| Order-item records | 112,650 |
| Unique order items | 112,650 |
| Total item prices (BRL) | 13,591,643.70 |
| Total freight (BRL) | 2,251,909.54 |
| Total payments (BRL) | 16,008,872.12 |
| Reconciled orders | 98,362 |
| Financial discrepancies | 303 |
| Insufficient financial data | 776 |

All view validation results matched the established database integrity benchmarks.

Both views use SQL SECURITY INVOKER and provide a reusable analytical foundation for SQL business analysis, Python analytics, Power BI and Streamlit.

**Status: COMPLETED**