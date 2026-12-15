# Data Cleaning and Preprocessing Report

**Project:** E-Commerce Sales Analytics Platform  
**Data source:** Brazilian E-Commerce Public Dataset by Olist  
**Notebook:** `notebooks/02_data_cleaning.ipynb`  
**Tools:** Python, Pandas, NumPy and Jupyter Notebook  
**Status:** Completed — processed datasets subsequently ingested and validated in MySQL

## 1. Executive Summary

The data cleaning phase transformed nine original source datasets into nine cleaned datasets and one derived geographical reference table. The process focused on preserving transactional integrity, standardizing attributes, enriching reference data and establishing analytical eligibility rules without unsupported imputation.

| Metric | Result |
|---|---:|
| Original source datasets | 9 |
| Cleaned source datasets | 9 |
| Derived datasets | 1 |
| Original source records | 1,550,922 |
| Exact geographical duplicates removed | 261,831 |
| Supplemental translation records added | 2 |
| Cleaned source records | 1,289,093 |
| Derived lookup records | 19,015 |
| Total processed records | 1,308,108 |
| Original source columns | 52 |
| Cleaned source columns | 165 |
| Derived columns | 29 |
| Total processed columns | 194 |
| Verified CSV files | 10/10 |
| Total export size | 190.78 MiB |

Row and column totals are summed across tables; they do not represent unique business transactions or distinct features.

## 2. Cleaning Objectives and Methodology

- Preserve the raw datasets and perform transformations on independent working copies.
- Correct data types, standardize geographical attributes and resolve exact duplicate observations.
- Retain legitimate missing values and flag source anomalies instead of inventing replacements.
- Enrich business datasets using validated many-to-one joins.
- Validate structural, relational and financial integrity before export.
- Verify exported CSV contents through strict schema-aware round-trip comparison.

Reusable functions were implemented in `src/data/clean_data.py` and `src/data/load_data.py` for city normalization, ZIP standardization, Haversine distance, geographical enrichment and CSV schema restoration.

## 3. Dataset Inventory

| Dataset | Original rows | Processed rows | Original columns | Processed columns |
|---|---:|---:|---:|---:|
| Orders | 99,441 | 99,441 | 8 | 26 |
| Order Items | 112,650 | 112,650 | 7 | 8 |
| Payments | 103,886 | 103,886 | 5 | 9 |
| Reviews | 99,224 | 99,224 | 7 | 11 |
| Customers | 99,441 | 99,441 | 5 | 34 |
| Products | 32,951 | 32,951 | 9 | 26 |
| Sellers | 3,095 | 3,095 | 4 | 33 |
| Geolocation | 1,000,163 | 738,332 | 5 | 15 |
| Category Translation | 71 | 73 | 2 | 3 |
| Geolocation ZIP Lookup | — | 19,015 | — | 29 |
| **Total** | **1,550,922** | **1,308,108** | **52** | **194** |

Net source record reduction was 261,829 (16.8822%). All transactional and business entity records were retained.

## 4. Individual Dataset Transformations

| Dataset | Cleaning and enrichment outcomes |
|---|---|
| Orders | Converted five timestamp attributes; flagged 1,382 records with temporal anomalies and 2,980 with missing timestamps; created duration and on-time analysis eligibility indicators. |
| Order Items | Converted shipping deadlines to datetime; flagged 383 zero-freight records; preserved item prices and freight values. |
| Payments | Flagged zero payments, zero installments and undefined payment types; identified 11 records with combined payment quality issues. |
| Reviews | Converted two timestamps; preserved original review text; identified 42,687 records with written feedback and 1,603 records with repeated review IDs; retained the unique composite key. |
| Customers | Standardized five-digit ZIP prefixes and normalized city names; enriched geographical attributes and eligibility flags. |
| Products | Corrected two misspelled column names; flagged 610 missing categories, 611 records with incomplete product information and six records with physical measurement issues; added English category mappings. |
| Sellers | Standardized ZIP prefixes and normalized city names; enriched geographical attributes and eligibility flags. |
| Geolocation | Removed 261,831 exact duplicates; retained all 19,015 unique ZIP prefixes; screened coordinates and identified geographical ambiguity. |
| Category Translation | Preserved 71 original mappings and added two documented supplemental translations. |

Quality flags can overlap. Missing or anomalous records were retained unless they were exact duplicate geographical observations.

## 5. Geographical Reference Construction

The detailed Geolocation dataset contains multiple observations per ZIP prefix. A separate lookup was constructed to provide one reference record per standardized ZIP prefix.

The reference methodology used the dominant state, dominant normalized city within that state and median latitude and longitude from screened observations consistent with the selected state and city. Tied city selections were left unresolved. Haversine distance was used to measure observation dispersion around reference coordinates.

| Indicator | Result |
|---|---:|
| Unique ZIP references | 19,015 |
| ZIP state conflicts | 8 |
| ZIP city ambiguities | 547 |
| Unresolved city ties | 39 |
| ZIPs without reference coordinates | 43 |
| Suspicious detailed coordinate observations | 27 |
| Distance-eligible ZIP references | 15,398 |
| Distance-ineligible ZIP references | 3,617 |

Project-defined distance eligibility requires available reference coordinates, no state conflict or unresolved state/city tie, at least three supporting observations, coordinate support of at least 80%, median dispersion at most 2 km, 95th-percentile dispersion at most 10 km and maximum dispersion at most 25 km. Coordinate screening used approximate mainland bounds with an island exception.

These are conservative analytical rules, not externally validated geographical standards. Reference coordinates are approximate ZIP-level locations, and observation agreement percentages are not calibrated probabilities.

## 6. Customer and Seller Geographical Enrichment

Customers and Sellers were enriched through validated many-to-one left joins with the geographical lookup. Original city, state and ZIP attributes were retained.

| Indicator | Customers | Sellers |
|---|---:|---:|
| Total records | 99,441 | 3,095 |
| Matched ZIP references | 99,163 | 3,088 |
| Unmatched ZIP references | 278 | 7 |
| State disagreements | 0 | 35 |
| City disagreements | 195 | 99 |
| Matched records missing reference coordinates | 27 | 0 |
| Records with unreliable available reference coordinates | 10,872 | 222 |
| Combined geographical quality issues | 13,471 | 386 |
| State-analysis eligible | 99,441 | 3,095 |
| City-analysis eligible | 98,942 | 2,954 |
| Map-analysis eligible | 98,867 | 2,953 |
| Distance-analysis eligible | 88,232 | 2,749 |

State eligibility validates recorded state codes, not verified location accuracy. City and map eligibility impose additional agreement and availability conditions. Distance eligibility additionally requires the reference ZIP to pass conservative reliability screening. Disagreements with the reference do not establish that original locations are incorrect.

## 7. Product Category Enrichment

The original category translation dataset covered 71 of 73 known Portuguese product categories (97.2603%). Two project-defined English mappings were added:

| Portuguese category | Supplemental English category |
|---|---|
| `pc_gamer` | `gaming_pc` |
| `portateis_cozinha_e_preparadores_de_alimentos` | `portable_kitchen_appliances_and_food_processors` |

The `translation_source` attribute distinguishes `olist_original` from `manual_supplement` mappings.

| Indicator | Result |
|---|---:|
| Known category translation coverage | 100% |
| Products using original translations | 32,328 |
| Products using supplemental translations | 13 |
| Products with missing original categories | 610 |
| Known categories without translation | 0 |
| Products eligible for English category analysis | 32,341 (98.1488%) |

The supplemental translations are not official Olist mappings. Missing original categories remain missing.

## 8. Financial Integrity and Reconciliation

### 8.1 Monetary Value Preservation

All monetary amounts are expressed in Brazilian reais (BRL).

| Financial attribute | Original total (BRL) | Processed total (BRL) | Difference |
|---|---:|---:|---:|
| Item price | 13,591,643.70 | 13,591,643.70 | 0.00 |
| Freight value | 2,251,909.54 | 2,251,909.54 | 0.00 |
| Payment value | 16,008,872.12 | 16,008,872.12 | 0.00 |

Record-level, aggregate and order-level financial preservation checks passed. Order Items and Payments were aggregated separately by `order_id` before joining to Orders, preventing many-to-many join fanout.

### 8.2 Order-Level Financial Reconciliation

Financial difference = total recorded payment − (total item price + total freight).

Orders with both item and payment records were considered comparable. A difference greater than R$0.01 in absolute value after rounding to cents was classified as a discrepancy.

| Indicator | Orders | Percentage of all orders |
|---|---:|---:|
| Total orders | 99,441 | 100.0000% |
| Missing item records | 775 | 0.7794% |
| Missing payment records | 1 | 0.0010% |
| Financially comparable | 98,665 | 99.2196% |
| Financial discrepancies | 303 | 0.3047% |
| Financially reconciled | 98,362 | 98.9149% |

Among comparable orders, 99.6929% reconciled and 0.3071% had discrepancies.

### 8.3 Reconciliation by Order Status

| Status | Orders | Missing items | Missing payments | Comparable | Discrepancies | Reconciled |
|---|---:|---:|---:|---:|---:|---:|
| approved | 2 | 0 | 0 | 2 | 0 | 2 |
| canceled | 625 | 164 | 0 | 461 | 2 | 459 |
| created | 5 | 5 | 0 | 0 | 0 | 0 |
| delivered | 96,478 | 0 | 1 | 96,477 | 299 | 96,178 |
| invoiced | 314 | 2 | 0 | 312 | 0 | 312 |
| processing | 301 | 0 | 0 | 301 | 0 | 301 |
| shipped | 1,107 | 1 | 0 | 1,106 | 2 | 1,104 |
| unavailable | 609 | 603 | 0 | 6 | 0 | 6 |
| **Total** | **99,441** | **775** | **1** | **98,665** | **303** | **98,362** |

The 303 discrepancies are source-level reconciliation findings, not evidence of cleaning-induced changes. No financial values were modified. Recorded item prices and payments across all order statuses must not automatically be interpreted as realized revenue, profit or net sales.

## 9. Consolidated Integrity Validation

| Validation stage | Result |
|---|---|
| Dataset inventory and structure | Passed |
| Primary and composite keys | Passed |
| Cross-dataset referential integrity | Passed |
| Financial integrity | Passed |
| Geographical and category relationships | Passed |

Nine natural-key configurations were validated. Detailed Geolocation had no natural primary key established at the cleaning stage. The subsequent MySQL implementation introduced `geolocation_id` as a `BIGINT AUTO_INCREMENT` surrogate primary key; this identifier is not part of the processed CSV. All ten configured foreign-key relationships passed, with no orphan references. The 895 missing optional references consist of 610 missing product categories, 278 unmatched customer ZIP references and seven unmatched seller ZIP references.

The observed Customers–Orders one-to-one relationship uses `customer_id`, not `customer_unique_id`. Optional geographical foreign keys use the nullable enriched reference ZIP rather than the original standardized business ZIP.

## 10. Processed Data Export

All ten CSV files were exported to `data/processed/` using UTF-8 encoding, comma delimiters, column headers, no DataFrame index, empty fields for missing values and second-resolution datetime formatting. Floating-point values were not deliberately rounded during export.

| Filename | Rows | Columns | Size (MiB) |
|---|---:|---:|---:|
| `orders_cleaned.csv` | 99,441 | 26 | 26.4652 |
| `order_items_cleaned.csv` | 112,650 | 8 | 14.9725 |
| `payments_cleaned.csv` | 103,886 | 9 | 7.8493 |
| `reviews_cleaned.csv` | 99,224 | 11 | 15.5825 |
| `customers_cleaned.csv` | 99,441 | 34 | 27.3445 |
| `products_cleaned.csv` | 32,951 | 26 | 6.2035 |
| `sellers_cleaned.csv` | 3,095 | 33 | 0.7529 |
| `geolocation_cleaned.csv` | 738,332 | 15 | 87.3904 |
| `category_translation_cleaned.csv` | 73 | 3 | 0.0037 |
| `geolocation_zip_lookup.csv` | 19,015 | 29 | 4.2186 |
| **Total** | **1,308,108** | **194** | **190.78** |

Individual sizes are rounded. The notebook labels the size column `File_Size_MB`, but its calculation divides bytes by 1,048,576; MiB is therefore the correct unit.

## 11. CSV Round-Trip Verification

The reusable `load_processed_csv()` function restored the original schema using reference DataFrame data types. The loader preserves string identifiers and ZIP prefixes, parses datetime and Boolean attributes, restores categorical types and uses round-trip floating-point parsing.

A restoration defect was detected when object-type Boolean values were loaded as strings. The function was corrected to detect these columns, parse them as nullable Booleans and restore their original object representation while preserving missing values. No CSV re-export was required for this correction.

All ten files passed strict round-trip verification of dimensions, column order, data types, missing-value positions and exact values using `pandas.testing.assert_frame_equal()`.

| Verification metric | Result |
|---|---:|
| Files verified | 10 |
| Files passed | 10 |
| Files failed | 0 |
| Success rate | 100% |
| Database ingestion readiness flag | True |

## 12. Known Data Limitations

- Source timestamps include missing values and temporal inconsistencies; metric-specific eligibility rules must be applied.
- Financial discrepancies and missing payment or item records remain present and require context-specific analytical treatment.
- ZIP-derived coordinates are approximate and should not be treated as exact addresses or road travel distances.
- Geographical disagreements and low-support reference coordinates are not independently confirmed errors.
- Missing product categories and other incomplete product metadata remain unfilled.
- CSV does not embed data types and cannot generally distinguish empty strings from missing fields under the chosen convention. The verified files passed the implemented round-trip tests, but schema-aware loading remains necessary.
- Internal integrity validation does not guarantee external correctness or eliminate every source data limitation.

## 13. Database Ingestion Readiness and Conclusion

The cleaning and preprocessing phase is complete. All five consolidated validation stages passed, all ten processed CSV files passed strict round-trip verification, and the final database ingestion readiness flag is `True`.

The processed data model contains 1,308,108 records across ten tables and occupies approximately 190.78 MiB. At the end of the cleaning phase, these verified CSVs were ready for database-specific compatibility checks and ingestion. ZIP prefixes must remain five-character strings; monetary fields require appropriate fixed-point types.

### Subsequent MySQL implementation update

The ten processed CSV datasets were subsequently ingested into MySQL 8.0.44 using the automated ingestion pipeline. All 1,308,108 records were committed, and post-ingestion audits confirmed primary and foreign key integrity, column-level missing-value counts, geographical and category enrichment consistency, selected quality and eligibility rules, and aggregate and order-level financial reconciliation.

The physical database contains 195 base-table columns: the original 194 processed CSV column definitions plus the database-generated `geolocation_id`. The database preserves five-character standardized ZIP prefixes and uses `DECIMAL(14,2)` for monetary fields. The cleaning-stage inventory and findings above remain unchanged.

These database checks do not constitute exhaustive field-by-field equivalence testing between the processed CSVs and MySQL records. The implementation, validation results and limitations are documented separately in the [Database Implementation Report](database_implementation.md). See also the [Data Model](data_model.md) for the implemented relational design.

**Evidence:** `notebooks/02_data_cleaning.ipynb`, final documentation statistics, consolidated validation summaries and CSV verification outputs. Earlier raw-data findings are retained in `reports/data_quality_report.md` and `reports/data_dictionary.md`.
