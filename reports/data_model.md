# E-Commerce Data Model

**Project:** E-Commerce Sales Analytics Platform  
**Dataset:** Brazilian E-Commerce Public Dataset by Olist  
**Model Type:** Logical Source Data Model  
**Project Phase:** Data Understanding  
**Status:** Validation Completed

---

## 1. Overview

This document describes the entities, attributes, keys, cardinalities and relationships used in the E-Commerce Sales Analytics Platform.

The data model was developed after inspecting the dataset structures, validating primary and composite keys, examining foreign-key relationships and conducting detailed data quality assessments.

The source data model consists of nine datasets covering:

- Customers
- Orders
- Order Items
- Products
- Sellers
- Payments
- Reviews
- Geolocation
- Product Category Translation

The model serves as the foundation for data cleaning, relational database implementation, SQL analysis, Python analytics, Power BI dashboards and Streamlit application development.

---

## 2. Entity Relationship Diagram

```mermaid
erDiagram

    CUSTOMERS {
        string customer_id PK
        string customer_unique_id
        int customer_zip_code_prefix
        string customer_city
        string customer_state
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
    }

    ORDER_ITEMS {
        string order_id PK, FK
        int order_item_id PK
        string product_id FK
        string seller_id FK
        datetime shipping_limit_date
        float price
        float freight_value
    }

    PRODUCTS {
        string product_id PK
        string product_category_name
        int product_name_lenght
        int product_description_lenght
        int product_photos_qty
        int product_weight_g
        int product_length_cm
        int product_height_cm
        int product_width_cm
    }

    SELLERS {
        string seller_id PK
        int seller_zip_code_prefix
        string seller_city
        string seller_state
    }

    PAYMENTS {
        string order_id PK, FK
        int payment_sequential PK
        string payment_type
        int payment_installments
        float payment_value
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
        int geolocation_zip_code_prefix
        float geolocation_lat
        float geolocation_lng
        string geolocation_city
        string geolocation_state
    }

    CATEGORY_TRANSLATION {
        string product_category_name PK
        string product_category_name_english UK
    }

    CUSTOMERS ||..|| ORDERS : references
    ORDERS ||--o{ ORDER_ITEMS : contains
    PRODUCTS ||..o{ ORDER_ITEMS : included_in
    SELLERS ||..o{ ORDER_ITEMS : supplies
    ORDERS ||--o{ PAYMENTS : has
    ORDERS ||--o{ REVIEWS : receives

    CATEGORY_TRANSLATION |o..o{ PRODUCTS : translates
    GEOLOCATION }o..o{ CUSTOMERS : zip_lookup
    GEOLOCATION }o..o{ SELLERS : zip_lookup
```

### 2.1 Diagram Conventions

| Symbol | Meaning |
|---|---|
| PK | Primary key |
| FK | Foreign key |
| UK | Unique key |
| Exactly one | Mandatory single entity |
| Zero or one | Optional single entity |
| Zero or many | Optional multiple entities |
| Solid relationship line | Identifying relationship |
| Dashed relationship line | Non-identifying relationship |

Multiple PK attributes within an entity represent a composite primary key rather than separate primary keys.

The Geolocation and Category Translation associations represent logical lookup relationships in the source model and are not currently enforced database foreign-key constraints.

The diagram represents logical keys and intended relationships. Physical database constraints will be implemented after data cleaning and final non-null key validation.

---

## 3. Entity Inventory and Granularity

| Entity | Records | Attributes | Granularity |
|---|---:|---:|---|
| Customers | 99,441 | 5 | One customer record |
| Orders | 99,441 | 8 | One order |
| Order Items | 112,650 | 7 | One item within an order |
| Products | 32,951 | 9 | One product |
| Sellers | 3,095 | 4 | One seller |
| Payments | 103,886 | 5 | One payment sequence within an order |
| Reviews | 99,224 | 7 | One review-order association |
| Geolocation | 1,000,163 | 5 | One geographical observation |
| Category Translation | 71 | 2 | One Portuguese-to-English category mapping |
| **Total** | **1,550,922** | **52** | |

Understanding entity granularity is essential for preventing incorrect joins, duplicate records and inflated analytical metrics.

---

## 4. Primary and Composite Key Model

### 4.1 Entity Key Definitions

| Entity | Primary Key or Logical Key | Key Type |
|---|---|---|
| Customers | customer_id | Single |
| Orders | order_id | Single |
| Products | product_id | Single |
| Sellers | seller_id | Single |
| Order Items | order_id + order_item_id | Composite |
| Payments | order_id + payment_sequential | Composite |
| Reviews | review_id + order_id | Composite |
| Category Translation | product_category_name | Single |
| Geolocation | Not established | No unique source key |

The raw Geolocation dataset does not contain a unique geographical identifier. Its ZIP prefixes are repeated and cannot be treated as primary keys.

### 4.2 Composite Key Validation

The uniqueness of the following composite key combinations was validated during data understanding.

| Entity | Composite Key | Duplicate Combinations | Result |
|---|---|---:|---|
| Order Items | order_id, order_item_id | 0 | Unique |
| Payments | order_id, payment_sequential | 0 | Unique |
| Reviews | review_id, order_id | 0 | Unique |

The results confirm that no duplicate composite key combinations were identified.

Key-column nullability will also be verified before enforcing primary-key constraints in MySQL.

### 4.3 Order Items Composite Key

```text
PRIMARY KEY (order_id, order_item_id)
```

An order may contain multiple items. Therefore, `order_id` alone cannot uniquely identify an order-item record.

The combination of order identifier and item sequence uniquely identifies each order item.

### 4.4 Payments Composite Key

```text
PRIMARY KEY (order_id, payment_sequential)
```

An order may contain multiple payment records.

The combination of order identifier and payment sequence uniquely identifies each payment record.

### 4.5 Reviews Composite Key

```text
PRIMARY KEY (review_id, order_id)
```

Individual review identifiers are not unique in the source dataset.

The assessment identified:

- 789 distinct repeated review identifiers.
- 1,603 records belonging to repeated review identifier groups.
- Zero duplicate review-order key combinations.

Therefore, the combination of review identifier and order identifier is used as the logical composite key.

---

## 5. Validated Core Relationships

| Parent Entity | Child Entity | Join Attribute | Relationship | FK Match Rate |
|---|---|---|---|---:|
| Customers | Orders | customer_id | 1 : 1 | 100% |
| Orders | Order Items | order_id | 1 : Many | 100% |
| Products | Order Items | product_id | 1 : Many | 100% |
| Sellers | Order Items | seller_id | 1 : Many | 100% |
| Orders | Payments | order_id | 1 : Many | 100% |
| Orders | Reviews | order_id | 1 : Many | 100% |

All six core foreign-key relationships achieved complete matching coverage during the original referential integrity assessment.

The Customers-to-Orders relationship was subsequently confirmed as one-to-one through additional customer identifier uniqueness validation.

---

## 6. Referential Integrity Findings

The six validated core relationships achieved a 100% foreign-key match rate.

This confirms that:

- Every order references an existing customer record.
- Every order item references an existing order.
- Every order item references an existing product.
- Every order item references an existing seller.
- Every payment references an existing order.
- Every review references an existing order.

No orphan foreign-key records were identified in these six validated relationships.

However, complete foreign-key coverage does not mean that every parent record necessarily has a corresponding child record.

Lookup relationships involving Geolocation and Category Translation contain incomplete matching coverage and require separate handling.

---

## 7. Customer Identity and Cardinality Model

### 7.1 Customer Identifier Definitions

The Customers dataset contains two distinct customer identifiers.

| Attribute | Purpose |
|---|---|
| customer_id | Identifies the customer record associated with an order |
| customer_unique_id | Identifies a customer across multiple purchases |

The `customer_id` attribute is used to join Customers and Orders.

The `customer_unique_id` attribute is used for customer behavior analysis, customer segmentation and repeat purchase identification.

### 7.2 Customer Cardinality Validation

| Validation Metric | Result |
|---|---:|
| Total customer records | 99,441 |
| Unique customer IDs | 99,441 |
| Unique customer identities | 96,096 |
| Unique customer IDs in Orders | 99,441 |
| Repeated customer IDs in Orders | 0 |
| Observed Customers-to-Orders relationship | 1 : 1 |

Both Customers and Orders contain 99,441 unique customer identifiers.

No repeated customer identifiers were identified in the Orders dataset.

Combined with complete foreign-key coverage, these findings confirm an observed one-to-one relationship through `customer_id`.

### 7.3 Customer Identity Relationship

A customer identity can be associated with multiple customer records across different purchases.

```text
Customer Identity
(customer_unique_id)
         |
         | One-to-Many
         |
    +----+----+
    |         |
Customer    Customer
Record A    Record B
    |         |
    | 1:1     | 1:1
    |         |
 Order A    Order B
```

The dataset contains 3,345 additional customer-record occurrences beyond the first occurrence of each unique customer identity.

This difference does not directly represent the number of repeat customers, because individual customers may make more than two purchases.

### 7.4 Analytical Applications

The customer identity model supports:

- Unique customer counts.
- Repeat purchase analysis.
- Customer retention analysis.
- Customer segmentation.
- Customer lifetime value estimation.
- Customer purchase frequency analysis.
- RFM analysis.

---

## 8. Detailed Core Relationships

### 8.1 Customers and Orders

```text
CUSTOMERS (1) ────────── (1) ORDERS
```

Each customer record is associated with one order in the observed source dataset.

**Join attribute:** customer_id

### 8.2 Orders and Order Items

```text
ORDERS (1) ──────────< ORDER_ITEMS (Many)
```

An order can contain multiple order-item records.

**Join attribute:** order_id

### 8.3 Products and Order Items

```text
PRODUCTS (1) ──────────< ORDER_ITEMS (Many)
```

A product can appear in multiple order-item records.

**Join attribute:** product_id

### 8.4 Sellers and Order Items

```text
SELLERS (1) ──────────< ORDER_ITEMS (Many)
```

A seller can supply multiple order items across different orders.

**Join attribute:** seller_id

### 8.5 Orders and Payments

```text
ORDERS (1) ──────────< PAYMENTS (Many)
```

An order can have multiple associated payment records.

**Join attribute:** order_id

### 8.6 Orders and Reviews

```text
ORDERS (1) ──────────< REVIEWS (Many)
```

An order can have zero, one or multiple associated review records.

**Join attribute:** order_id

---

## 9. Product Category Translation Relationship

The Products dataset is associated with Category Translation through the original Portuguese category name.

```text
CATEGORY_TRANSLATION (1) ──────────< PRODUCTS (Many)
```

A product may have no matching translation because its category is missing or absent from the translation table.

### 9.1 Join Attributes

```text
products.product_category_name
    → category_translation.product_category_name
```

### 9.2 Translation Coverage Validation

| Validation Metric | Result |
|---|---:|
| Unique non-missing product categories | 73 |
| Available category translations | 71 |
| Matched categories | 71 |
| Untranslated categories | 2 |
| Unused translations | 0 |
| Category translation coverage | 97.26% |
| Duplicate Portuguese categories | 0 |
| Duplicate English categories | 0 |

Both Portuguese and English category names are unique in the source translation dataset.

### 9.3 Untranslated Categories

| Portuguese Category | Proposed English Translation |
|---|---|
| pc_gamer | gaming_pc |
| portateis_cozinha_e_preparadores_de_alimentos | portable_kitchen_appliances_and_food_processors |

The untranslated categories affect:

- 13 products.
- 24 order-item records.
- 22 unique orders.
- R$ 5,514.48 in recorded item sales value.

The proposed translations will be documented and introduced during data cleaning.

### 9.4 Join Strategy

A left join from Products to Category Translation should be used to prevent product record loss.

Missing product categories and untranslated categories must be handled separately.

---

## 10. Geolocation Relationships

The Geolocation dataset provides geographical information for Customers and Sellers.

It supports location-based business analysis, geographical visualizations and approximate delivery distance estimation.

### 10.1 Customer Geolocation Association

```text
customers.customer_zip_code_prefix
    → geolocation.geolocation_zip_code_prefix
```

### 10.2 Seller Geolocation Association

```text
sellers.seller_zip_code_prefix
    → geolocation.geolocation_zip_code_prefix
```

### 10.3 Raw Geolocation Characteristics

| Validation Metric | Result |
|---|---:|
| Total geographical observations | 1,000,163 |
| Unique ZIP prefixes | 19,015 |
| Redundant exact duplicate records | 261,831 |
| Brazilian state codes | 27 |
| ZIP prefixes with conflicting states | 8 |
| ZIP prefixes with multiple normalized city names | 549 |
| Suspicious coordinate records | 31 |
| Identified geographical exception records | 11 |

The raw Geolocation dataset contains multiple observations for individual ZIP prefixes.

Consequently, ZIP prefixes cannot be treated as unique primary keys in the raw dataset.

### 10.4 Geographical Coverage Validation

| Validation Metric | Customers | Sellers |
|---|---:|---:|
| Unique ZIP prefixes | 14,994 | 2,246 |
| Matched unique ZIP prefixes | 14,837 | 2,239 |
| Unmatched unique ZIP prefixes | 157 | 7 |
| Records without ZIP coverage | 278 | 7 |
| ZIP-state mismatches | 0 | 35 |
| Additional city mismatches | 24 | 90 |
| Fully matched location records | 99,139 | 2,963 |
| Record-level ZIP coverage | 99.72% | 99.77% |
| Complete location match rate | 99.70% | 95.74% |

### 10.5 Geographical Relationship Limitations

Direct joins between raw Geolocation and Customers or Sellers can multiply records because ZIP prefixes are not unique.

Additionally:

- Some customer and seller ZIP prefixes have no corresponding geographical observations.
- Some ZIP prefixes are associated with conflicting states.
- City names contain textual and administrative naming variations.
- Some geographical coordinates are suspicious.
- Cross-dataset geographical agreement does not independently establish location accuracy.

These limitations must be considered before using the dataset for location-based analysis.

### 10.6 Proposed Processed Geolocation Model

A validated geographical lookup will be developed during the data cleaning phase.

```mermaid
flowchart TD

    A[Raw Geolocation Dataset]
    B[Duplicate Handling]
    C[Coordinate Validation]
    D[City and State Standardization]
    E[Geographical Aggregation]
    F[Processed Geolocation Lookup]
    G[Customers]
    H[Sellers]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    F --> H
```

The proposed lookup should contain no more than one selected geographical mapping per ZIP prefix, with unresolved ambiguities documented or flagged.

Its final structure and aggregation strategy will be determined during data cleaning.

---

## 11. Analytical Join Strategy

### 11.1 Granularity Considerations

The transactional datasets operate at different levels of granularity.

| Dataset | Granularity |
|---|---|
| Orders | Order level |
| Order Items | Item level |
| Payments | Payment sequence level |
| Reviews | Review-order association level |
| Customers | Customer record level |
| Products | Product level |
| Sellers | Seller level |
| Geolocation | Geographical observation level |
| Category Translation | Category level |

Joining datasets with different granularities requires careful consideration of relationship cardinality.

### 11.2 Record Multiplication Risk

Consider an order containing:

- Three order items.
- Two payment records.
- Two review records.

Joining these datasets directly using `order_id` may produce:

```text
3 order items × 2 payments × 2 reviews = 12 rows
```

This can result in:

- Inflated sales totals.
- Inflated payment totals.
- Incorrect order counts.
- Incorrect average order values.
- Distorted customer satisfaction metrics.

### 11.3 Recommended Analytical Practices

- Define the required analytical granularity before joining.
- Aggregate child datasets to the required level where appropriate.
- Validate join cardinality.
- Compare record counts before and after joins.
- Verify financial totals before and after joins.
- Use distinct counts for unique orders and customers.
- Use left joins when preserving unmatched business records is necessary.
- Avoid direct joins with non-unique geographical lookup attributes.

---

## 12. Business Analytical Model

The source data model supports the following analytical domains.

| Analytical Domain | Primary Entities |
|---|---|
| Sales Analysis | Orders, Order Items, Products |
| Customer Analysis | Customers, Orders, Order Items |
| Seller Performance | Sellers, Order Items, Orders |
| Payment Analysis | Payments, Orders |
| Delivery Performance | Orders, Customers, Sellers, Geolocation |
| Product Category Analysis | Products, Category Translation, Order Items |
| Customer Satisfaction | Reviews, Orders |
| Geographical Analysis | Geolocation, Customers, Sellers |

The analytical model will be further refined after data cleaning and database implementation.

---

## 13. Future Physical Database Model

The current document represents the logical source data model rather than the final physical database schema.

The MySQL implementation will be developed after data cleaning and preprocessing.

Planned database modeling activities include:

- Selecting appropriate SQL data types.
- Enforcing validated primary-key constraints.
- Enforcing composite primary-key constraints.
- Validating key-column nullability.
- Implementing foreign-key relationships.
- Creating appropriate unique constraints.
- Designing indexes for frequently queried attributes.
- Using fixed-precision decimal types for monetary attributes.
- Preserving leading zeros in postal code prefixes.
- Developing processed geographical lookup tables.
- Creating analytical views and derived metrics.
- Evaluating fact and dimension tables for business intelligence.

The physical schema and Power BI data model will be documented separately when implemented.

---

## 14. Data Model Validation Summary

| Validation Area | Result |
|---|---|
| Source entities documented | 9 |
| Source attributes documented | 52 |
| Core foreign-key relationships validated | 6 |
| Core foreign-key match rate | 100% |
| Orphan records in validated core relationships | 0 |
| Customers-to-Orders cardinality | 1 : 1 |
| Duplicate Order Items composite keys | 0 |
| Duplicate Payments composite keys | 0 |
| Duplicate Reviews composite keys | 0 |
| Category translation coverage | 97.26% |
| Raw Geolocation key uniqueness | Not established |
| Logical source model documentation | Completed |

---

## 15. Conclusion

The E-Commerce Sales Analytics Platform source data model has been documented and validated across all nine datasets.

The assessment confirmed complete foreign-key coverage across six core relationships, unique composite key combinations and an observed one-to-one relationship between Customers and Orders through `customer_id`.

Additional lookup relationships involving Geolocation and Category Translation were investigated, revealing geographical inconsistencies and incomplete translation coverage.

These findings establish the foundation for the data cleaning phase and subsequent implementation of a reliable relational database and analytical platform.

---

## 16. Supporting Documentation

- [Data Dictionary](data_dictionary.md)
- [Data Quality Assessment Report](data_quality_report.md)
- [Data Understanding Notebook](../notebooks/01_data_understanding.ipynb)

---

*This document will be maintained throughout the project to reflect changes in database structure, analytical relationships and processed data models.*
