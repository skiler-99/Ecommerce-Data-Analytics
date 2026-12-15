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
| Final database indexes | 21 |
| Analytical SQL views | 2 |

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

Total ingestion duration was not recorded. Query-level performance has since been measured using automated benchmarks. MySQL reported an approximate database allocation of 286.50 MiB; the reported allocation remained unchanged after index creation, so incremental index storage could not be reliably quantified (see Section 14).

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
| Indexing and query optimization | Completed |
| Analytical SQL views | Completed |
| Final documentation and version control | Pending |

The initial database ingestion, post-ingestion integrity validation, indexing, query optimization and analytical view implementation are complete. The database is ready for SQL business analytics after documentation review, application-account view access verification and version control finalization.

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

The validated relational database provided the foundation for the indexing and analytical view implementations documented in Sections 14 and 15, and supports subsequent business intelligence development.

## 14. Database Indexing and Query Optimization

An evidence-based indexing strategy was implemented in `sql/04_create_indexes.sql` to improve representative analytical query workloads without compromising database integrity.

### 14.1 Index Inventory and Implementation

The original database contained 19 visible B-tree indexes: 10 clustered primary indexes, two additional unique secondary indexes and seven non-unique secondary indexes. Existing indexes support all ten foreign key relationships; separate indexes are not required where suitable primary or unique index prefixes already exist.

Two additional non-unique composite indexes were created on `orders`.

| Index | Indexed columns (in order) | Target workload |
|---|---|---|
| `idx_orders_purchase_status` (Index A) | `order_purchase_timestamp`, `order_status` | Purchase date ranges and date-based analytics |
| `idx_orders_status_purchase` (Index B) | `order_status`, `order_purchase_timestamp` | Selective status lookups and combined status/date filtering |

The final inventory contains 21 indexes (10 clustered primary and 11 secondary indexes). Both additional indexes were retained for the measured analytical workload.

### 14.2 Benchmarking Methodology

The reusable script `scripts/benchmark_database.py` executes six representative SELECT queries using `EXPLAIN ANALYZE`. Each configuration was tested on MySQL 8.0.44 with one warm-up execution and five measured executions per query. The median root iterator completion time is used for comparison under a warm-cache methodology.

| Configuration | Command-line stage | Index count | Executions |
|---|---|---:|---:|
| Original baseline | `before` | 19 | 36 |
| Date-first index added | `after_a` | 20 | 36 |
| Both composite indexes | `after` | 21 | 36 |
| **Total** | | | **108** |

The 108 executions include 18 warm-ups and 90 measured runs. Query definitions and output row counts were maintained across the three configurations. The date-range workload uses January 2018 (inclusive lower bound and exclusive upper bound).

Benchmark evidence:

- [Baseline results](database_performance_baseline.csv)
- [Index A results](database_performance_after_a.csv)
- [Both indexes results](database_performance_after.csv)
- Complete execution plans are preserved locally in `data/exports/`, which is excluded from version control.

### 14.3 Performance Results

All timings below are median root iterator completion times in milliseconds, except where explicitly noted.

| Query | Rows returned | Baseline | Index A | Both indexes |
|---|---:|---:|---:|---:|
| Q1 — Primary key lookup | 1 | N/A | N/A | N/A |
| Q2 — Product lookup | 1 | 0.022 | 0.0227 | 0.0234 |
| Q3 — Date-range filtering | 7,269 | 79.7 | 4.52 | 4.94 |
| Q4 — Canceled orders | 625 | 192 | 206 | 5.96 |
| Q5 — Delivered orders | 96,478 | 190 | 196 | 417 |
| Q6 — Status and date filtering | 7,069 | 120 | 6.12 | 8.90 |

| Query | Time reduction (baseline to final) | Speedup (baseline / final) |
|---|---:|---:|
| Date-range filtering | 93.80% | 16.13x |
| Canceled order retrieval | 96.90% | 32.21x |
| Combined status and date filtering | 92.58% | 13.48x |

The date-range query changed from a full table scan to a covering index range scan using Index A. The canceled-orders query changed from a full table scan to an index lookup using Index B. The combined status/date query used a covering range scan on Index A in the intermediate configuration and Index B in the final configuration. Its final median remained substantially lower than the baseline, although the Index A configuration was faster for this particular benchmark.

The delivered-orders query experienced a performance regression: its median increased from 190 ms to 417 ms (119.47% increase). MySQL chose the non-covering status-first secondary index even though 96,478 of 99,441 orders match the condition. Retrieving the remaining row attributes through the clustered index can make this access path more expensive than a full table scan.

An alternative SELECT using `IGNORE INDEX (idx_orders_status_purchase)` returned the same 96,478 rows with a full table scan and a root completion time of 211 ms. This is a single diagnostic execution, not a five-run median. It demonstrates an alternative plan for this workload, rather than a permanent optimizer fix. The original benchmark query and its regression remain documented.

### 14.4 Storage and Regression Validation

| Reported allocation | Baseline (MiB) | After Index A (MiB) | Final (MiB) |
|---|---:|---:|---:|
| Clustered index and table data | 194.22 | 194.22 | 194.22 |
| Secondary indexes | 92.28 | 92.28 | 92.28 |
| **Total** | **286.50** | **286.50** | **286.50** |

The figures are approximate allocations reported through `INFORMATION_SCHEMA.TABLES`, not a complete measure of MySQL server disk usage. The final measurement was requested with the session metadata statistics cache disabled. The reported values remained unchanged, so the incremental storage cost of the two indexes could not be reliably quantified; this does not imply that additional indexes consume no space.

All 13 checks in Section 17 of `sql/03_validate_database.sql` passed after index implementation: ten table record-count checks and three exact monetary total checks. All six benchmark query output row counts were preserved.

### 14.5 Benchmark Scope and Limitations

- Measurements include `EXPLAIN ANALYZE` instrumentation overhead and are not end-to-end application latency.
- The primary key lookup median is unavailable because the record was fetched before iterator execution; raw timings were retained but are not representative of full lookup cost.
- The benchmark covers selected read workloads on one local server; performance varies with workload, cache state, hardware and optimizer statistics.
- Insert/update/delete maintenance overhead and concurrent workload performance were not benchmarked.
- The regression check validates baseline counts and monetary aggregates, not exhaustive field-by-field equality.

**Status: COMPLETED**

## 15. Analytical SQL Views

Two reusable analytical views were implemented in `sql/05_create_views.sql`. Ordinary views store query definitions, not separate materialized copies of the result sets. Both preserve the existing base tables and establish explicit analytical granularity.

### 15.1 Order-Level Financial View

**View name:** `vw_order_financials`  
**Granularity:** One record per order.

The view joins Orders with Customers and separately aggregates Order Items and Payments by `order_id` before joining. It exposes purchase date attributes, customer identity and state, order status, item and freight totals, payment totals, financial differences and reconciliation status.

Independent pre-aggregation prevents multiplication of financial values when an order contains multiple items and payment sequences. LEFT JOIN preserves orders lacking either transactional component; missing financial information remains NULL rather than being interpreted as a recorded zero. Reconciliation uses the established BRL 0.01 absolute tolerance.

### 15.2 Order-Item Analytical View

**View name:** `vw_order_item_details`  
**Granularity:** One record per `(order_id, order_item_id)`.

The view joins Order Items with Orders, Products, Sellers and Customers through their validated relationships. It exposes item price, freight, total item charge, purchase date, status, category translations and provenance, customer and seller location attributes, and selected quality and eligibility flags.

The item-level view does not join Payments directly, avoiding duplication of order-level payment amounts. It supports product, category, seller and geographical sales analysis. Recorded values are not automatically realized revenue, and metric-specific status and eligibility filters remain necessary.

### 15.3 View Validation

| Validation metric | Expected | Actual |
|---|---:|---:|
| Order-level records | 99,441 | 99,441 |
| Unique orders | 99,441 | 99,441 |
| Order-item records | 112,650 | 112,650 |
| Unique order-item keys | 112,650 | 112,650 |
| Order-view total item prices (BRL) | 13,591,643.70 | 13,591,643.70 |
| Order-view total freight (BRL) | 2,251,909.54 | 2,251,909.54 |
| Order-view total payments (BRL) | 16,008,872.12 | 16,008,872.12 |
| Item-view total item prices (BRL) | 13,591,643.70 | 13,591,643.70 |
| Item-view total freight (BRL) | 2,251,909.54 | 2,251,909.54 |
| Reconciled orders | 98,362 | 98,362 |
| Financial discrepancies | 303 | 303 |
| Insufficient financial data | 776 | 776 |

All results matched the established integrity benchmarks. No record-count or monetary aggregate fanout was detected by the view validation queries.

### 15.4 Application-Account Access Verification

Both analytical views were successfully queried through the reusable Python database connectivity module using the restricted `ecommerce_app@localhost` account.

| Verification metric | Actual result |
|---|---|
| Authenticated account | ecommerce_app@localhost |
| Connected database | ecommerce_analytics |
| Order financial view records | 99,441 |
| Order item view records | 112,650 |
| Database-level privileges | SELECT, INSERT |
| Application-account verification | PASSED |

The verification confirms that subsequent analytical applications can access both views without administrative privileges.