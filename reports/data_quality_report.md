# Data Quality Assessment Report

**Project:** E-Commerce Sales Analytics Platform  
**Dataset:** Brazilian E-Commerce Public Dataset by Olist  
**Assessment Phase:** Data Understanding  
**Status:** Completed — historical source-data assessment  

---

## 1. Executive Summary

This report presents the findings of a comprehensive data quality assessment conducted across nine datasets of the Olist e-commerce platform.

The assessment focused on data completeness, uniqueness, structural consistency, relational integrity, business validity and geographical accuracy.

A total of 1,550,922 source records were examined. Although the datasets demonstrate strong overall quality, several issues were identified, including temporal inconsistencies, missing product attributes, geographical anomalies, duplicate geolocation records and incomplete category translations.

These findings established the foundation for the data cleaning and preprocessing phase. This report preserves the original raw-data assessment; its counts and proposed actions describe the source layer, not the current processed datasets or MySQL database. See the [Data Cleaning and Preprocessing Report](data_cleaning_report.md) for subsequent transformations and revised quality measurements.

## 2. Dataset Overview

| Dataset | Records | Columns |
|---|---:|---:|
| Orders | 99,441 | 8 |
| Order Items | 112,650 | 7 |
| Payments | 103,886 | 5 |
| Reviews | 99,224 | 7 |
| Customers | 99,441 | 5 |
| Products | 32,951 | 9 |
| Sellers | 3,095 | 4 |
| Geolocation | 1,000,163 | 5 |
| Category Translation | 71 | 2 |
| **Total** | **1,550,922** | |

## 3. Assessment Methodology

The following validation techniques were employed:

- Dataset structure and data type inspection.
- Missing value and empty string analysis.
- Exact duplicate and key uniqueness validation.
- Primary and foreign key relationship assessment.
- Numerical range and business rule validation.
- Temporal consistency analysis.
- Geographical coordinate validation.
- Text normalization and location cross-validation.
- Record-level and transaction-level impact assessment.

Python and Pandas were used to perform the assessment in a Jupyter Notebook environment.

## 4. Dataset-wise Quality Findings

### 4.1 Orders

- Contains 99,441 order records.
- Identified 1,359 records where carrier delivery preceded order approval.
- Identified 23 records where customer delivery preceded carrier delivery.
- A total of 1,382 orders contain temporal inconsistencies, representing approximately 1.39% of the dataset.
- Missing timestamps require interpretation according to order status.

**Proposed action:** Preserve original timestamps and introduce temporal quality flags.

### 4.2 Order Items

- Contains 112,650 order-item records.
- No negative or zero product prices were identified.
- Identified 383 records with zero freight values.
- High product prices and freight values were observed.

**Proposed action:** Preserve potentially legitimate zero freight values and financial outliers.

### 4.3 Payments

- Contains 103,886 payment records.
- No negative payment values were identified.
- Nine records contain zero payment values.
- Two credit card payment records contain zero installments.
- Payment anomalies were investigated against associated orders.

**Proposed action:** Preserve payment records and introduce flags for unusual payment attributes.

### 4.4 Reviews

- Contains 99,224 review records.
- All review scores fall within the valid range of 1 to 5.
- No exact duplicate records were identified.
- Identified 789 repeated review identifiers involving 1,603 records.
- The combination of review ID and order ID remains unique.
- Missing review titles and comments represent optional customer feedback.

**Proposed action:** Preserve review records and optional missing feedback while maintaining composite key uniqueness.

### 4.5 Customers

- Contains 99,441 customer records.
- All 27 Brazilian state codes are represented.
- Identified 157 unique ZIP prefixes without corresponding geolocation records.
- Missing geographical coverage affects 278 customer records.
- No ZIP-state mismatches were identified among matched ZIP prefixes.
- Identified 24 city-name mismatches after basic normalization.

**Proposed action:** Standardize location names and flag unmatched or inconsistent geographical information.

### 4.6 Products

- Contains 32,951 product records.
- Identified 611 products with at least one missing attribute.
- Product category names are missing for 610 products.
- Two products contain missing physical measurements.
- Four products contain zero weight values.
- No negative numerical product attributes were identified.
- Two product categories lack English translations.

**Proposed action:** Handle missing attributes according to their analytical purpose, preserve affected products and flag questionable physical measurements.

### 4.7 Sellers

- Contains 3,095 seller records.
- All seller identifiers are unique.
- No missing values or exact duplicate rows were identified.
- Identified seven sellers without matching geolocation ZIP prefixes.
- Identified 35 ZIP-state mismatches.
- Among these mismatches, 32 sellers have matching normalized city names, suggesting possible state-assignment errors.
- Identified 90 additional city mismatches among sellers with matching ZIP-state combinations.

**Proposed action:** Standardize city names, retain original location attributes and investigate proposed geographical corrections before applying them.

### 4.8 Geolocation

- Contains 1,000,163 records.
- No missing values were identified.
- Identified 261,831 redundant exact duplicate rows.
- Contains 19,015 unique ZIP prefixes.
- All coordinates satisfy global latitude and longitude limits.
- Identified 42 records outside approximate mainland Brazil screening boundaries.
- Eleven Fernando de Noronha records represent geographical exceptions, while the remaining 31 records contain suspicious coordinates.
- Eight ZIP prefixes contain conflicting state mappings.
- City-name normalization reduced unique textual city names from 8,011 to 5,967.
- ZIP prefixes associated with multiple city names decreased from 8,556 to 549 after normalization.

**Proposed action:** Remove redundant exact duplicates in processed data, standardize city names, flag suspicious coordinates and develop a reliable ZIP-level geographical lookup.

### 4.9 Category Translation

- Contains 71 Portuguese-to-English category mappings.
- No missing values, empty strings or duplicate records were identified.
- Portuguese and English category names maintain a one-to-one mapping.
- Of 73 product categories, 71 have English translations.

The untranslated categories are:

| Portuguese Category | Proposed English Translation |
|---|---|
| pc_gamer | gaming_pc |
| portateis_cozinha_e_preparadores_de_alimentos | portable_kitchen_appliances_and_food_processors |

**Proposed action:** Add documented English translations while preserving original Portuguese category names.

## 5. Cross-Dataset Geographical Validation

| Validation Metric | Customers | Sellers |
|---|---:|---:|
| Total records | 99,441 | 3,095 |
| Unique ZIP prefixes | 14,994 | 2,246 |
| Unmatched unique ZIP prefixes | 157 | 7 |
| Records without ZIP coverage | 278 | 7 |
| ZIP-state mismatches | 0 | 35 |
| Additional city mismatches | 24 | 90 |
| Fully matched location records | 99,139 | 2,963 |
| ZIP record coverage | 99.72% | 99.77% |
| Complete location match rate | 99.70% | 95.74% |

Customer geographical information demonstrates stronger agreement with the Geolocation dataset than Seller geographical information.

However, discrepancies do not necessarily establish which dataset contains the correct location.

## 6. Business Impact Assessment

| Identified Issue | Affected Records | Potential Impact |
|---|---|---|
| Order timeline anomalies | 1,382 orders | Delivery performance and duration calculations |
| Zero freight values | 383 order items | Freight cost analysis |
| Zero payment values | 9 payments | Payment analysis |
| Missing product attributes | 611 products | Product segmentation and physical attribute analysis |
| Missing customer geolocation | 278 customer records | Geographical analysis |
| Missing seller geolocation | 7 sellers | Seller distribution and delivery distance analysis |
| Suspicious coordinates | 31 geolocation records | Distance calculations and map accuracy |
| Missing category translations | 13 products and 24 order items | Category-level sales analysis |

### 6.1 Missing Product Measurements

Six products with missing or zero weight values are associated with:

- 26 order-item records.
- R$ 3,446.50 in recorded item sales value.

### 6.2 Missing Category Translations

The two untranslated product categories affect:

- 13 products.
- 24 order-item records.
- 22 unique orders.
- R$ 5,514.48 in recorded item sales value.
- Approximately 0.0406% of total item sales value.

These monetary values represent recorded item prices, excluding freight and without order-status filtering. They should not be interpreted directly as realized revenue.

## 7. Data Cleaning Strategy

The cleaning phase will follow these principles:

1. Preserve all original raw datasets.
2. Remove redundant duplicates only where justified.
3. Avoid unnecessary deletion of transactional records.
4. Handle missing values according to business meaning.
5. Preserve potentially legitimate numerical outliers.
6. Standardize textual and geographical attributes.
7. Introduce data quality flags for unresolved anomalies.
8. Maintain primary key and referential integrity.
9. Prevent unintended record multiplication during joins.
10. Validate all datasets before and after transformation.
11. Document cleaning decisions and their justification.
12. Store processed datasets separately from raw data.

## 8. Assessment Limitations

- Approximate geographical boundaries do not represent exact national borders.
- City-name discrepancies may represent legitimate differences between districts, localities and municipalities.
- Majority-based geographical mappings provide supporting evidence rather than definitive proof.
- Proposed category translations are manually suggested mappings.
- Not all geographical discrepancies have been independently verified against authoritative geographical sources.
- The identified issues represent findings from the performed validation checks and do not guarantee the absence of other data quality problems.

## 9. Conclusion

The data understanding and validation phase has been completed across all nine datasets.

The assessment identified specific structural, temporal, geographical and semantic inconsistencies that may affect downstream analysis.

The assessment informed the subsequent cleaning and enrichment phase, which produced ten validated processed datasets containing 1,308,108 records. These datasets were subsequently ingested into MySQL and passed post-ingestion integrity validation. The original findings and proposed actions above are retained for historical traceability; they should not be interpreted as unresolved implementation tasks. Refer to the [Data Cleaning and Preprocessing Report](data_cleaning_report.md) and [Database Implementation Report](database_implementation.md) for the results of those phases.

## 10. Supporting Documentation

- [Data Dictionary](data_dictionary.md)
- [Data Model](data_model.md)
- [Data Understanding Notebook](../notebooks/01_data_understanding.ipynb)
- [Data Cleaning and Preprocessing Report](data_cleaning_report.md)
- [Processed Schema](processed_schema.md)
- [Database Implementation Report](database_implementation.md)
