# E-Commerce Data Dictionary

**Project:** E-Commerce Sales Analytics Platform  
**Dataset:** Brazilian E-Commerce Public Dataset by Olist  
**Data Layer:** Raw / Source Data  
**Project Phase:** Data Understanding

---

## 1. Overview

This document describes the structure, attributes, data types, business meanings and key constraints of the nine datasets used in the E-Commerce Sales Analytics Platform.

The data dictionary serves as a reference for data cleaning, database implementation, SQL queries, exploratory data analysis, business intelligence and application development.

## 2. Dataset Inventory

| File Name | Description | Rows | Columns |
|---|---|---:|---:|
| olist_orders_dataset.csv | Order information and lifecycle timestamps | 99,441 | 8 |
| olist_order_items_dataset.csv | Products, sellers, prices and freight associated with orders | 112,650 | 7 |
| olist_order_payments_dataset.csv | Payment methods and transaction values | 103,886 | 5 |
| olist_order_reviews_dataset.csv | Customer ratings and feedback | 99,224 | 7 |
| olist_customers_dataset.csv | Customer identifiers and locations | 99,441 | 5 |
| olist_products_dataset.csv | Product categories and physical attributes | 32,951 | 9 |
| olist_sellers_dataset.csv | Seller identifiers and locations | 3,095 | 4 |
| olist_geolocation_dataset.csv | ZIP prefixes, coordinates and geographical information | 1,000,163 | 5 |
| product_category_name_translation.csv | Portuguese-to-English product category mappings | 71 | 2 |
| **Total** | **9 datasets** | **1,550,922** | **52** |

## 3. Data Type Conventions

| Data Type | Description |
|---|---|
| String | Textual values and identifiers |
| Integer | Whole numerical values |
| Float | Decimal numerical values |
| Datetime | Date and time information |

The data types described in this document represent intended logical types. Actual Pandas and MySQL storage types may differ depending on missing values, data loading and preprocessing.

## 4. Key Conventions

| Key | Description |
|---|---|
| PK | Primary key |
| FK | Foreign key |
| CK | Composite key candidate |
| Lookup | Attribute used for mapping or enrichment |
| — | Regular attribute |

## 5. Dataset Attributes

### 5.1 Orders

**DataFrame:** `orders`

**Granularity:** One record per order.

**Primary Key:** `order_id`

| Column | Logical Type | Key | Description |
|---|---|---|---|
| order_id | String | PK | Unique identifier for an order |
| customer_id | String | FK | Customer identifier associated with the order |
| order_status | String | — | Current or final recorded order status |
| order_purchase_timestamp | Datetime | — | Date and time when the order was purchased |
| order_approved_at | Datetime | — | Date and time when the order was approved |
| order_delivered_carrier_date | Datetime | — | Date and time when the order was handed to the carrier |
| order_delivered_customer_date | Datetime | — | Actual date and time of customer delivery |
| order_estimated_delivery_date | Datetime | — | Estimated delivery date |

#### Order Status Values

| Status | Description |
|---|---|
| delivered | Order delivered to the customer |
| shipped | Order shipped |
| canceled | Order canceled |
| unavailable | Order unavailable |
| invoiced | Order invoiced |
| processing | Order under processing |
| created | Order created |
| approved | Order approved |

**Data Quality Notes:** Missing timestamps may depend on order status. Temporal inconsistencies require quality flags.

### 5.2 Order Items

**DataFrame:** `order_items`

**Granularity:** One record per order item.

**Composite Key Candidate:** `order_id`, `order_item_id`

| Column | Logical Type | Key | Description |
|---|---|---|---|
| order_id | String | FK, CK | Identifier of the associated order |
| order_item_id | Integer | CK | Sequential item identifier within an order |
| product_id | String | FK | Identifier of the purchased product |
| seller_id | String | FK | Identifier of the seller supplying the item |
| shipping_limit_date | Datetime | — | Deadline for handing the item to the logistics partner |
| price | Float | — | Recorded item price in Brazilian reais |
| freight_value | Float | — | Freight charge allocated to the order item in Brazilian reais |

**Data Quality Notes:** Zero freight values and high-value observations require business interpretation rather than automatic removal.

### 5.3 Payments

**DataFrame:** `payments`

**Granularity:** One record per payment sequence within an order.

**Composite Key Candidate:** `order_id`, `payment_sequential`

| Column | Logical Type | Key | Description |
|---|---|---|---|
| order_id | String | FK, CK | Identifier of the associated order |
| payment_sequential | Integer | CK | Sequence number of a payment within an order |
| payment_type | String | — | Payment method used |
| payment_installments | Integer | — | Number of payment installments |
| payment_value | Float | — | Recorded payment amount in Brazilian reais |

#### Payment Types

| Type | Description |
|---|---|
| credit_card | Credit card payment |
| debit_card | Debit card payment |
| boleto | Brazilian payment slip |
| voucher | Voucher-based payment |
| not_defined | Undefined payment method |

**Data Quality Notes:** Zero payment values and zero installment records have been identified.

### 5.4 Reviews

**DataFrame:** `reviews`

**Granularity:** One recorded review-order association.

**Composite Key:** `review_id`, `order_id`

| Column | Logical Type | Key | Description |
|---|---|---|---|
| review_id | String | CK | Identifier of the review |
| order_id | String | FK, CK | Identifier of the reviewed order |
| review_score | Integer | — | Customer satisfaction rating from 1 to 5 |
| review_comment_title | String | — | Optional review title |
| review_comment_message | String | — | Optional written customer feedback |
| review_creation_date | Datetime | — | Date when the review survey was created |
| review_answer_timestamp | Datetime | — | Date and time when the customer answered the review survey |

**Data Quality Notes:** Review identifiers are not individually unique. Missing review titles and messages are optional information and should be preserved.

### 5.5 Customers

**DataFrame:** `customers`

**Granularity:** One record per customer identifier.

**Primary Key:** `customer_id`

| Column | Logical Type | Key | Description |
|---|---|---|---|
| customer_id | String | PK | Identifier used to associate a customer record with an order |
| customer_unique_id | String | — | Identifier used to recognize the same customer across multiple orders |
| customer_zip_code_prefix | Integer | Lookup | First five digits of the customer postal code |
| customer_city | String | — | Recorded customer city or locality |
| customer_state | String | — | Two-character Brazilian state or federal district code |

**Data Quality Notes:** Customer identifiers and unique customer identifiers represent different analytical concepts. Some ZIP prefixes lack geolocation coverage.

### 5.6 Products

**DataFrame:** `products`

**Granularity:** One record per product.

**Primary Key:** `product_id`

| Column | Logical Type | Key | Description |
|---|---|---|---|
| product_id | String | PK | Unique product identifier |
| product_category_name | String | Lookup | Original Portuguese product category |
| product_name_lenght | Integer | — | Number of characters in the product name |
| product_description_lenght | Integer | — | Number of characters in the product description |
| product_photos_qty | Integer | — | Number of product photographs |
| product_weight_g | Integer | — | Product weight in grams |
| product_length_cm | Integer | — | Product length in centimeters |
| product_height_cm | Integer | — | Product height in centimeters |
| product_width_cm | Integer | — | Product width in centimeters |

**Data Quality Notes:** Missing product categories, missing physical attributes and zero weights were identified. The original source spelling of `lenght` is intentionally retained in this dictionary.

### 5.7 Sellers

**DataFrame:** `sellers`

**Granularity:** One record per seller.

**Primary Key:** `seller_id`

| Column | Logical Type | Key | Description |
|---|---|---|---|
| seller_id | String | PK | Unique seller identifier |
| seller_zip_code_prefix | Integer | Lookup | First five digits of the seller postal code |
| seller_city | String | — | Recorded seller city or locality |
| seller_state | String | — | Two-character Brazilian state or federal district code |

**Data Quality Notes:** ZIP-state mismatches, city-name inconsistencies and incomplete geographical coverage require further handling during cleaning.

### 5.8 Geolocation

**DataFrame:** `geolocation`

**Granularity:** One recorded geographical observation.

**Primary Key:** No unique primary key established in the raw dataset.

| Column | Logical Type | Key | Description |
|---|---|---|---|
| geolocation_zip_code_prefix | Integer | Lookup | First five digits of the postal code |
| geolocation_lat | Float | — | Geographical latitude in decimal degrees |
| geolocation_lng | Float | — | Geographical longitude in decimal degrees |
| geolocation_city | String | — | Recorded city or locality name |
| geolocation_state | String | — | Two-character Brazilian state or federal district code |

**Data Quality Notes:** Repeated ZIP prefixes, exact duplicates, suspicious coordinates and conflicting location mappings were identified. The raw ZIP prefix is not unique and must not be treated as a primary key.

### 5.9 Category Translation

**DataFrame:** `category_translation`

**Granularity:** One Portuguese-to-English category mapping.

**Primary Key:** `product_category_name`

| Column | Logical Type | Key | Description |
|---|---|---|---|
| product_category_name | String | PK | Original Portuguese category name |
| product_category_name_english | String | — | Corresponding English category translation |

**Data Quality Notes:** Both columns are unique and contain no missing values. Two product categories are absent from the original translation dataset.

## 6. Units and Measurement Standards

| Attribute Type | Unit |
|---|---|
| Product price | Brazilian real (BRL) |
| Payment value | Brazilian real (BRL) |
| Freight value | Brazilian real (BRL) |
| Product weight | Grams |
| Product dimensions | Centimeters |
| Latitude and longitude | Decimal degrees |
| Review score | Integer scale from 1 to 5 |
| Product text lengths | Character count |
| ZIP prefix | Five-digit postal code prefix |

ZIP prefixes may require leading-zero preservation when converted to strings.

## 7. Supporting Documentation

- [Data Model](data_model.md)
- [Data Quality Assessment Report](data_quality_report.md)
- [Data Understanding Notebook](../notebooks/01_data_understanding.ipynb)
- [Database Implementation Report](database_implementation.md)

## 8. Document Maintenance

This dictionary describes the original source datasets. Renamed columns, derived attributes, quality flags and additional processed tables introduced during data cleaning are documented separately in the processed schema and related reports. The implemented MySQL schema is maintained in `sql/02_create_tables.sql` and described in the Database Implementation Report.

---

## Processed Data Schema

Following the completion of the Data Cleaning and
Preprocessing phase, the original Olist datasets have
been cleaned, standardized, validated and enriched.

The processed data model consists of:

- 9 cleaned source datasets.
- 1 derived geographical reference dataset.
- 10 processed CSV files.
- 1,308,108 total processed records.
- 194 processed column definitions.

The original attribute definitions documented above
are retained for source data traceability.

### Processed Data Documentation

| Document | Description |
|---|---|
| [Processed Schema](processed_schema.md) | Processed attributes, data types and constraints |
| [Schema Metadata](processed_schema_metadata.csv) | Machine-readable column metadata |
| [Data Cleaning Report](data_cleaning_report.md) | Cleaning methodology, transformations and validation |
| [Data Model](data_model.md) | Dataset relationships and relational architecture |
| [Data Quality Report](data_quality_report.md) | Original source data quality assessment |
| [Database Implementation Report](database_implementation.md) | Implemented MySQL schema, ingestion, validation, indexes and analytical views |

### Schema Evolution

The processed data model introduces:

- Standardized geographical ZIP prefixes.
- Normalized geographical city names.
- Data quality flags.
- Analytical eligibility indicators.
- English product category translations.
- Translation provenance.
- Geographical reference attributes.
- A derived ZIP-level geographical lookup table.
- Corrected product attribute column names.

All original source datasets remain unchanged in
the raw data directory.

Refer to the processed schema documentation for the final processed attribute definitions used in MySQL ingestion and analytical workflows.

### Implemented MySQL Schema

The ten processed CSV files were successfully ingested into the `ecommerce_analytics` MySQL database, preserving all 1,308,108 records. The physical schema contains 195 column definitions: the 194 processed CSV attributes plus `geolocation.geolocation_id`, a database-generated `BIGINT AUTO_INCREMENT` surrogate primary key. This additional column is not part of the raw or processed CSV dictionaries.

The raw logical types above remain unchanged for source traceability. For actual SQL types, nullability and constraints, refer to the [physical table definitions](../sql/02_create_tables.sql), the [Data Model](data_model.md) and the [Database Implementation Report](database_implementation.md).
