# E-Commerce Data Model

**Project:** E-Commerce Sales Analytics Platform  
**Dataset:** Brazilian E-Commerce Public Dataset by Olist  
**Model type:** Validated logical processed relational model  
**Project phase:** Data Cleaning and Preprocessing completed; MySQL design next  
**Status:** Processed data validated and CSV round-trip verification completed  
**Implementation status:** Physical MySQL schema and constraints are proposed, not yet deployed.

## 1. Overview

This document defines the current entities, table granularity, keys, relationships and analytical join rules of the E-Commerce Sales Analytics Platform. It supersedes the earlier source-only logical model while retaining the original source inventory and important baseline findings for traceability.

The nine original Olist datasets have been cleaned and enriched, and a tenth table, `geolocation_zip_lookup`, has been derived to provide a unique ZIP-level geographical reference. The model preserves transactional records and original business attributes while adding standardized fields, translation provenance, quality flags and analytical eligibility indicators.

The processed model is the foundation for MySQL implementation, SQL business analysis, Python analytics, Power BI dashboards and the Streamlit application. Detailed column definitions belong in [Processed Schema](processed_schema.md); the methodology and validation findings belong in the [Data Cleaning Report](data_cleaning_report.md).

## 2. Entity Relationship Diagram

The following Mermaid diagram shows the **processed logical model and proposed database keys**. It includes key and selected business attributes, not every processed column. The complete column inventory is maintained separately in `processed_schema.md` and `processed_schema_metadata.csv`.

```mermaid
erDiagram
    CUSTOMERS {
        string customer_id PK
        string customer_unique_id
        string customer_zip_prefix_standardized
        string customer_city_normalized
        string customer_state
        string geolocation_zip_prefix_standardized FK
        boolean is_valid_customer_distance_analysis
    }
    ORDERS {
        string order_id PK
        string customer_id FK, UK
        string order_status
        datetime order_purchase_timestamp
        datetime order_approved_at
        datetime order_delivered_carrier_date
        datetime order_delivered_customer_date
        datetime order_estimated_delivery_date
        boolean is_valid_delivery_duration
    }
    ORDER_ITEMS {
        string order_id PK, FK
        int order_item_id PK
        string product_id FK
        string seller_id FK
        datetime shipping_limit_date
        decimal price
        decimal freight_value
    }
    PRODUCTS {
        string product_id PK
        string product_category_name FK
        string product_category_name_english
        string translation_source
        int product_name_length
        int product_description_length
        boolean is_valid_english_category_analysis
    }
    SELLERS {
        string seller_id PK
        string seller_zip_prefix_standardized
        string seller_city_normalized
        string seller_state
        string geolocation_zip_prefix_standardized FK
        boolean is_valid_seller_distance_analysis
    }
    PAYMENTS {
        string order_id PK, FK
        int payment_sequential PK
        string payment_type
        int payment_installments
        decimal payment_value
    }
    REVIEWS {
        string review_id PK
        string order_id PK, FK
        int review_score
        string review_comment_title
        string review_comment_message
        datetime review_creation_date
        datetime review_answer_timestamp
    }
    GEOLOCATION {
        bigint geolocation_id PK "Planned MySQL-only surrogate"
        string geolocation_zip_prefix_standardized FK
        float geolocation_lat
        float geolocation_lng
        string geolocation_city_normalized
        string geolocation_state
        boolean is_valid_coordinate_analysis
    }
    CATEGORY_TRANSLATION {
        string product_category_name PK
        string product_category_name_english UK
        string translation_source
    }
    GEOLOCATION_ZIP_LOOKUP {
        string geolocation_zip_prefix_standardized PK
        string reference_state
        string reference_city
        float reference_latitude
        float reference_longitude
        int reference_coordinate_count
        boolean has_geographical_quality_issue
        boolean is_valid_distance_analysis
    }

    CUSTOMERS ||..o| ORDERS : places
    ORDERS ||--o{ ORDER_ITEMS : contains
    PRODUCTS ||..o{ ORDER_ITEMS : appears_in
    SELLERS ||..o{ ORDER_ITEMS : supplies
    ORDERS ||--o{ PAYMENTS : has
    ORDERS ||--o{ REVIEWS : receives
    CATEGORY_TRANSLATION |o..o{ PRODUCTS : translates
    GEOLOCATION_ZIP_LOOKUP |o..o{ CUSTOMERS : locates
    GEOLOCATION_ZIP_LOOKUP |o..o{ SELLERS : locates
    GEOLOCATION_ZIP_LOOKUP ||..o{ GEOLOCATION : groups
```

### 2.1 Diagram conventions

| Notation | Meaning |
|---|---|
| PK | Primary key |
| FK | Foreign key |
| UK | Unique key (proposed database constraint where indicated) |
| `||` | Exactly one |
| `o|` / `|o` | Zero or one |
| `o{` / `}o` | Zero or many |
| Solid line | Identifying relationship: parent key is part of child primary key |
| Dashed line | Non-identifying relationship |

Multiple PK attributes in an entity represent one composite primary key. Solid/dashed lines do not signify mandatory/optional references; endpoint symbols and FK nullability do.

Customers and Orders are observed to be exactly one-to-one in this dataset. The diagram uses zero-or-one Orders per Customer to show what a proposed `NOT NULL`, `UNIQUE` foreign key on `orders.customer_id` can enforce without additional participation constraints. Each order must reference exactly one customer record.

`geolocation_id` is a planned MySQL-only surrogate and does not exist in the processed CSV. Other diagram data types are illustrative logical types; the final SQL types must be checked against actual metadata and values.

## 3. Entity Inventory and Granularity

| Entity / proposed MySQL table | Source rows | Source columns | Processed rows | Processed columns | Granularity |
|---|---:|---:|---:|---:|---|
| `customers` | 99,441 | 5 | 99,441 | 34 | One order-associated customer record |
| `orders` | 99,441 | 8 | 99,441 | 26 | One order |
| `order_items` | 112,650 | 7 | 112,650 | 8 | One item sequence within an order |
| `products` | 32,951 | 9 | 32,951 | 26 | One product |
| `sellers` | 3,095 | 4 | 3,095 | 33 | One seller |
| `payments` | 103,886 | 5 | 103,886 | 9 | One payment sequence within an order |
| `reviews` | 99,224 | 7 | 99,224 | 11 | One review-order association |
| `geolocation` | 1,000,163 | 5 | 738,332 | 15 | One deduplicated geographical observation |
| `category_translation` | 71 | 2 | 73 | 3 | One Portuguese-to-English category mapping |
| `geolocation_zip_lookup` | — | — | 19,015 | 29 | One standardized ZIP prefix |
| **Total** | **1,550,922** | **52** | **1,308,108** | **194** | |

The nine cleaned source tables contain 1,289,093 rows and 165 columns. The 261,831 exact geographical duplicates removed and two supplemental translation records added explain the net source reduction of 261,829 records. The derived lookup adds 19,015 rows and 29 columns. All transactional and business entity records were retained. The counts are sums across tables, not unique transactions or distinct features. The planned database-only surrogate is excluded from the 194 processed CSV columns.

## 4. Primary, Composite and Unique Keys

### 4.1 Key definitions

| Table | Proposed primary key | Type | Processed validation |
|---|---|---|---|
| `customers` | `customer_id` | Simple | Passed |
| `orders` | `order_id` | Simple | Passed |
| `products` | `product_id` | Simple | Passed |
| `sellers` | `seller_id` | Simple | Passed |
| `order_items` | `(order_id, order_item_id)` | Composite | Passed |
| `payments` | `(order_id, payment_sequential)` | Composite | Passed |
| `reviews` | `(review_id, order_id)` | Composite | Passed |
| `category_translation` | `product_category_name` | Simple | Passed |
| `geolocation_zip_lookup` | `geolocation_zip_prefix_standardized` | Simple | Passed |
| `geolocation` | `geolocation_id` | Proposed surrogate | To be generated in MySQL |

All nine natural key configurations passed uniqueness and non-nullability validation. Geolocation's original observation attributes were checked for duplicate records after deduplication; its ZIP prefix is not unique and must not be used as its primary key.

### 4.2 Composite key rationale

| Table | Why the composite key is needed | Duplicate combinations |
|---|---|---:|
| Order Items | An order may contain multiple item sequences. | 0 |
| Payments | An order may have multiple payment sequences. | 0 |
| Reviews | A review identifier may occur with different orders. | 0 |

Reviews contain 789 distinct repeated review identifiers and 1,603 records belonging to repeated identifier groups. The combination `(review_id, order_id)` is unique; `review_id` alone is not.

### 4.3 Additional unique constraints

- `orders.customer_id`: proposed `UNIQUE NOT NULL`, reflecting the observed order-associated customer cardinality.
- `category_translation.product_category_name_english`: proposed `UNIQUE NOT NULL`, reflecting the validated English translation uniqueness; confirm SQL collation does not introduce collisions.
- `customers.customer_unique_id`: **not unique**; use an ordinary index if useful for customer identity analysis.

## 5. Foreign Keys and Relationship Cardinality

The following ten relationships were validated in the processed DataFrames. SQL constraints remain to be implemented.

| Child table | Child FK | Parent table | Parent key | Nullable | Parent : child |
|---|---|---|---|---|---|
| `orders` | `customer_id` | `customers` | `customer_id` | No | 1 : 0..1 (observed 1 : 1) |
| `order_items` | `order_id` | `orders` | `order_id` | No | 1 : 0..many |
| `order_items` | `product_id` | `products` | `product_id` | No | 1 : 0..many |
| `order_items` | `seller_id` | `sellers` | `seller_id` | No | 1 : 0..many |
| `payments` | `order_id` | `orders` | `order_id` | No | 1 : 0..many |
| `reviews` | `order_id` | `orders` | `order_id` | No | 1 : 0..many |
| `products` | `product_category_name` | `category_translation` | `product_category_name` | Yes | 0..1 : 0..many |
| `customers` | `geolocation_zip_prefix_standardized` | `geolocation_zip_lookup` | `geolocation_zip_prefix_standardized` | Yes | 0..1 : 0..many |
| `sellers` | `geolocation_zip_prefix_standardized` | `geolocation_zip_lookup` | `geolocation_zip_prefix_standardized` | Yes | 0..1 : 0..many |
| `geolocation` | `geolocation_zip_prefix_standardized` | `geolocation_zip_lookup` | `geolocation_zip_prefix_standardized` | No | 1 : 0..many |

The parent cardinality indicates the number of parent records each child can reference; the child cardinality indicates the number of children a parent can have. The lookup-to-detail Geolocation relationship has at least one observation per lookup ZIP in the current data, although a conventional FK does not enforce minimum child participation.

### 5.1 Referential integrity results

| Child → parent | Child records | Matched | Missing optional FK | Orphans |
|---|---:|---:|---:|---:|
| Orders → Customers | 99,441 | 99,441 | 0 | 0 |
| Order Items → Orders | 112,650 | 112,650 | 0 | 0 |
| Order Items → Products | 112,650 | 112,650 | 0 | 0 |
| Order Items → Sellers | 112,650 | 112,650 | 0 | 0 |
| Payments → Orders | 103,886 | 103,886 | 0 | 0 |
| Reviews → Orders | 99,224 | 99,224 | 0 | 0 |
| Products → Category Translation | 32,951 | 32,341 | 610 | 0 |
| Customers → ZIP Lookup | 99,441 | 99,163 | 278 | 0 |
| Sellers → ZIP Lookup | 3,095 | 3,088 | 7 | 0 |
| Geolocation → ZIP Lookup | 738,332 | 738,332 | 0 | 0 |
| **Total relationship checks** | **1,514,320** | **1,513,425** | **895** | **0** |

All seven mandatory relationships and all three optional relationships passed. The six original core relationships retain 100% coverage. Missing optional references are legitimate SQL NULL candidates, not orphan keys. Complete FK coverage does not require every parent to have a child. These totals count checks across relationships, so a child row can contribute more than once.

## 6. Customer Identity and Cardinality Model

| Attribute | Purpose |
|---|---|
| `customer_id` | Identifies the customer record associated with an order and joins Customers to Orders |
| `customer_unique_id` | Identifies a customer across purchases; used for repeat purchase, segmentation, retention and RFM analysis |

| Validation metric | Result |
|---|---:|
| Customer records | 99,441 |
| Unique customer IDs | 99,441 |
| Unique customer identities | 96,096 |
| Unique customer IDs in Orders | 99,441 |
| Repeated customer IDs in Orders | 0 |
| Observed Customers–Orders cardinality | 1 : 1 |
| Additional customer-record occurrences beyond first per identity | 3,345 |

```mermaid
flowchart TD
    A[Customer identity: customer_unique_id] --> B[Customer record A: customer_id]
    A --> C[Customer record B: customer_id]
    B --> D[Order A]
    C --> E[Order B]
```

The identity node is conceptual, not a separate processed table. The 3,345 additional occurrences do not equal the number of repeat customers because a customer may make more than two purchases. Use distinct `customer_unique_id` values for customer counts and `order_id` for order counts.

## 7. Product Category Translation Model

Products reference Category Translation through the original Portuguese `product_category_name`. The enrichment was a validated many-to-one left join.

| Metric | Source | Processed |
|---|---:|---:|
| Known non-missing product categories | 73 | 73 |
| Translation records | 71 | 73 |
| Untranslated known categories | 2 | 0 |
| Category-level translation coverage | 97.2603% | 100% |
| Unused mappings | 0 | 0 |
| Duplicate Portuguese / English names | 0 / 0 | 0 / 0 |

| Portuguese category | Supplemental English mapping |
|---|---|
| `pc_gamer` | `gaming_pc` |
| `portateis_cozinha_e_preparadores_de_alimentos` | `portable_kitchen_appliances_and_food_processors` |

The two supplemental mappings affect 13 products, 24 order items, 22 unique orders and R$5,514.48 of recorded item value. They are project-defined, not official Olist translations. The `translation_source` attribute distinguishes `olist_original` from `manual_supplement`.

Of 32,951 products, 32,328 use original mappings, 13 use supplemental mappings and 610 have missing original categories. English category analysis is available for 32,341 products (98.1488%). A missing category is not the same as an untranslated known category. The missing category FK and its enriched values remain NULL in the proposed database; a reporting-layer label such as Unknown Category may be used without changing the source record.

## 8. Geographical Reference Architecture

### 8.1 Source model versus processed model

The raw Geolocation table contains repeated ZIP prefixes, so a direct join from Customers or Sellers to raw geographical observations may multiply business records. The processed model uses a unique ZIP lookup instead.

```mermaid
flowchart TD
    A[Raw Geolocation: 1000163 observations] --> B[Remove exact duplicates]
    B --> C[Standardize ZIP and normalize city]
    C --> D[Screen coordinates and flag ambiguity]
    D --> E[Processed Geolocation: 738332 observations]
    E --> F[Dominant state and city selection]
    F --> G[Median reference coordinates and dispersion]
    G --> H[ZIP Lookup: 19015 unique prefixes]
    H --> I[Customers: many-to-one left join]
    H --> J[Sellers: many-to-one left join]
```

The detailed table retains 738,332 observations after exact duplicate removal. The ZIP lookup selects a dominant state and normalized city within that state, then derives median latitude and longitude using screened observations consistent with the selected state and city. Unresolved ties remain flagged. Reference agreement, coordinate support and Haversine-based dispersion are recorded.

| Processed reference metric | Result |
|---|---:|
| Unique ZIP prefixes | 19,015 |
| ZIP state conflicts | 8 |
| ZIP city ambiguities | 547 |
| Unresolved city ties | 39 |
| ZIPs without reference coordinates | 43 |
| Suspicious detailed coordinates | 27 |
| Distance-eligible ZIPs | 15,398 |
| Distance-ineligible ZIPs | 3,617 |

### 8.2 Geographical FK strategy

| Entity | Original standardized ZIP (retained) | Matched FK to ZIP Lookup |
|---|---|---|
| Customers | `customer_zip_prefix_standardized` | `geolocation_zip_prefix_standardized` (nullable) |
| Sellers | `seller_zip_prefix_standardized` | `geolocation_zip_prefix_standardized` (nullable) |
| Geolocation | `geolocation_zip_prefix_standardized` | Same attribute (mandatory) |

Unmatched original ZIP values must not be subjected to a strict FK to the lookup. Instead, Customers and Sellers use the nullable matched reference key, retaining their original ZIP, city and state attributes even when no reference exists. Enriched reference attributes are derived from the lookup, not independently verified business locations.

### 8.3 Geographical coverage and eligibility

| Metric | Customers | Sellers |
|---|---:|---:|
| Total records | 99,441 | 3,095 |
| Matched ZIP references | 99,163 | 3,088 |
| Unmatched ZIP references | 278 | 7 |
| State disagreements | 0 | 35 |
| City disagreements (with available matching states) | 195 | 99 |
| Matched records without reference coordinates | 27 | 0 |
| Combined geographical quality issues | 13,471 | 386 |
| State-analysis eligible | 99,441 | 3,095 |
| City-analysis eligible | 98,942 | 2,954 |
| Map-analysis eligible | 98,867 | 2,953 |
| Distance-analysis eligible | 88,232 | 2,749 |

The original Data Understanding assessment recorded 24 additional customer city disagreements and 90 seller city disagreements under its raw-reference matching method. These historical counts are not directly comparable to the processed dominant-reference method. The current table supersedes them for analytical use, without changing original geographical values.

### 8.4 Reliability rules and limitations

A ZIP is distance-eligible only when reference coordinates exist, no state conflict or unresolved state/city tie applies, at least three observations support its coordinates, coordinate support is at least 80%, median dispersion is at most 2 km, 95th-percentile dispersion is at most 10 km and maximum dispersion is at most 25 km. These are project-defined screening rules; see the cleaning report for their derivation.

State eligibility checks valid recorded Brazilian state codes, not verified accuracy. City eligibility also requires matched ZIP and agreement of normalized city and state with available references. Map eligibility additionally requires reference coordinates and no ZIP state conflict. Distance eligibility adds the lookup reliability rule. A quality flag is not a confirmed location error.

ZIP reference coordinates approximate areas, not exact customer or seller addresses. Haversine distance estimates straight-line separation, not road distance, shipping route or carrier travel distance. For item-level distance analysis, join Order Items to Orders, Customers and Sellers and require both entity distance eligibility flags. Orders with multiple sellers may have different item-level distances; define aggregation explicitly.

## 9. Analytical Join Strategy

### 9.1 Granularity and join fanout

Orders, Order Items, Payments and Reviews have different grains. Directly joining one order with three items, two payment records and two review records on `order_id` produces 3 × 2 × 2 = 12 rows. Summing the resulting monetary values or counting review rows would inflate metrics.

```mermaid
flowchart TD
    A[Order Items] --> B[Aggregate by order_id]
    C[Payments] --> D[Aggregate by order_id]
    E[Reviews] --> F[Aggregate by order_id as needed]
    B --> G[Orders: one row per order]
    D --> G
    F --> G
    G --> H[Order-level analytical dataset]
```

Aggregate each child table to the intended analysis grain before joining. Start from Orders and use left joins when all orders must be retained. Validate cardinality and compare monetary totals before and after joining. For product or seller analysis, retain item grain and avoid attaching an entire order's payment value to every item or seller without an explicitly documented allocation rule. Use the unique ZIP lookup rather than joining business records to detailed Geolocation on repeated ZIP values.

### 9.2 Financial interpretation

All recorded item prices, freight charges and payment values were preserved at record and aggregate levels. Order-level reconciliation aggregates items and payments separately and compares recorded payment totals with item price plus freight. A source discrepancy is not evidence of a cleaning-induced change. Recorded values across all statuses are not automatically realized revenue, profit or net sales; KPI definitions must specify status and eligibility filters.

### 9.3 Business analytical model

| Analytical domain | Primary tables | Grain / guardrail |
|---|---|---|
| Sales and product analysis | Orders, Order Items, Products, Category Translation | Item grain for category sales; distinct orders where required |
| Customer behavior and RFM | Customers, Orders, aggregated Order Items or Payments | Customer identity via `customer_unique_id` |
| Seller performance | Sellers, Order Items, Orders | Seller-item grain; avoid duplicated order totals |
| Payment analysis | Payments, Orders | Payment sequence or pre-aggregated order grain |
| Delivery performance | Orders, Customers, Sellers, ZIP Lookup | Order duration versus item-seller distance; use eligibility flags |
| Customer satisfaction | Reviews, Orders | Review-order grain; aggregate reviews before joining to items |
| Geographical analysis | ZIP Lookup, Customers, Sellers, Geolocation | Unique lookup for business joins; detail for coordinate quality |

Quality and eligibility flags should be applied per metric rather than used to delete records globally. For on-time delivery analysis, compare delivery and estimated delivery calendar dates when the metric is defined at date grain. The Power BI fact/dimension model and analytical views will be designed separately.

## 10. Proposed MySQL Physical Model

### 10.1 Data types and constraints

Use InnoDB and a consistent `utf8mb4` character set and appropriate collation. The following are initial design conventions, not executable DDL or verified server settings.

| Attribute type | Proposed SQL representation | Implementation consideration |
|---|---|---|
| Olist identifiers | `CHAR(32)` | Verify identifier lengths, compatible collation and matching FK types |
| Standardized ZIP prefixes | `CHAR(5)` | Preserve leading zeros; allow NULL for unmatched reference FK only where appropriate |
| Monetary fields | Fixed-point `DECIMAL(p,2)` | Select precision from actual values; reconcile with processed schema recommendations before DDL |
| Coordinates and dispersion | `DOUBLE` | Preserve useful numeric precision |
| Timestamps | `DATETIME` | Preserve observed precision and legitimate missing timestamps |
| Boolean flags | `BOOLEAN` | Map True/False to 1/0; preserve nullable reference flags |
| Counts and sequences | `INT` or `BIGINT` | Verify observed ranges and nullability |
| Names and categories | `VARCHAR(n)` | Determine lengths from actual values and use compatible FK definitions |
| Review text | `TEXT` or larger if required | Verify byte lengths and preserve Unicode, quotes and newlines |
| Geolocation surrogate | `BIGINT AUTO_INCREMENT PRIMARY KEY` | Database-generated; not loaded from CSV |

The earlier model proposed `DECIMAL(12,2)`; the final precision should be selected consistently with the actual processed schema and observed values. Observed absence of missing values alone does not establish a business-required `NOT NULL` constraint. Primary keys must be non-null, mandatory FKs must be non-null, and optional FKs must accept NULL. Do not impose blanket non-nullability on reference or quality attributes.

Reference columns duplicated in enriched tables are intentional analytical snapshots. Keep them consistent with their parent tables on future refreshes; a FK alone cannot validate all copied attributes. Prefer a documented refresh process rather than independently editing derived fields.

### 10.2 Proposed referential actions

Use restrictive parent-delete and key-update behavior initially, rather than automatic cascading deletions of transactional history. Nullable relationships can be populated with NULL for unmatched records at ingestion. Any later use of `SET NULL` or cascading updates must be an explicit design choice, including handling of copied reference attributes. Final referential actions will be recorded in the SQL schema.

### 10.3 Ingestion order

| Order | Table | Depends on |
|---:|---|---|
| 1 | `category_translation` | — |
| 2 | `geolocation_zip_lookup` | — |
| 3 | `customers` | ZIP Lookup (optional) |
| 4 | `sellers` | ZIP Lookup (optional) |
| 5 | `products` | Category Translation (optional) |
| 6 | `geolocation` | ZIP Lookup |
| 7 | `orders` | Customers |
| 8 | `order_items` | Orders, Products, Sellers |
| 9 | `payments` | Orders |
| 10 | `reviews` | Orders |

This sequence respects parent-before-child dependencies and permits foreign-key checking during ingestion. The processed CSVs are the import inputs; raw datasets remain unchanged. Parse ZIPs as strings, missing values as SQL NULL where applicable, and Boolean text as valid SQL Boolean values. Use a CSV-aware loader for quoted and multiline review text. Generate the Geolocation surrogate in MySQL instead of adding it to the verified CSVs.

### 10.4 Indexing strategy

Primary and unique keys provide key indexes; ensure foreign-key columns have suitable indexes, accounting for composite index leftmost columns. Candidate analytical indexes include `orders.order_purchase_timestamp`, `orders.order_status`, `customers.customer_unique_id`, customer/seller state and product category. Reviews may need an order-based index because its composite PK starts with `review_id`. Evaluate candidates using actual query patterns and execution plans; avoid redundant indexes.

### 10.5 Database implementation acceptance checks

Before declaring the physical model complete, verify column compatibility, table counts, key uniqueness, referential integrity, nullable references, monetary totals, ZIP formatting, timestamp and Boolean conversions, Unicode text and representative analytical joins. Confirm the imported data reconciles with the verified CSVs. Document actual DDL, indexes, load procedures and validation results in the MySQL phase.

## 11. Model Validation and Current Status

| Validation area | Result |
|---|---|
| Source entities / columns documented | 9 / 52 |
| Processed tables / CSV columns | 10 / 194 |
| Total processed rows | 1,308,108 |
| Natural primary-key configurations validated | 9 (6 simple, 3 composite) |
| Detailed Geolocation surrogate key | Planned in MySQL |
| Foreign-key relationships validated | 10 (7 mandatory, 3 optional) |
| Missing mandatory FKs / orphan references | 0 / 0 |
| Missing optional FKs | 895 |
| Customers–Orders observed cardinality | 1 : 1 |
| Known category translation coverage | 100% |
| Record-level and aggregate financial integrity | Passed |
| Geographical and category attribute consistency | Passed |
| Exported CSV round-trip verification | 10 / 10 passed |
| Logical processed model | Completed |
| Physical MySQL constraints and imported-data validation | Pending implementation |

The model satisfies the implemented notebook quality rules. This does not imply all source anomalies were corrected, all geographical estimates are accurate, or database constraints are already enforced.

## 12. Conclusion and Supporting Documentation

The validated processed model preserves the original core business relationships while resolving incomplete category translation coverage and replacing non-unique geographical lookup joins with a unique ZIP reference. Its ten-table architecture is ready for relational database design and ingestion. The next phase will implement the physical MySQL schema and validate actual database contents before SQL business analysis.

- [Original Data Dictionary](data_dictionary.md)
- [Source Data Quality Assessment Report](data_quality_report.md)
- [Data Cleaning and Preprocessing Report](data_cleaning_report.md)
- [Processed Schema](processed_schema.md)
- [Processed Schema Metadata](processed_schema_metadata.csv)
- [Data Understanding Notebook](../notebooks/01_data_understanding.ipynb)
- [Data Cleaning Notebook](../notebooks/02_data_cleaning.ipynb)

*Maintain this document as the logical model evolves. Record implemented MySQL definitions separately and update this model when validated relationships or analytical grain change.*
