# Processed Data Schema

**Project:** E-Commerce Sales Analytics Platform  
**Source:** Brazilian E-Commerce Public Dataset by Olist  
**Pipeline:** `notebooks/02_data_cleaning.ipynb`  
**Companion documents:** `data_dictionary.md`, `data_model.md`, `data_quality_report.md`, `data_cleaning_report.md`, `database_implementation.md`

## 1. Scope and status

This schema documents nine cleaned source tables and one derived geographical reference table. The notebook reported 1,308,108 processed rows, 194 column definitions, 190.78 MiB of CSV files and successful round-trip verification of all ten tables. Row and column totals are sums across tables, not unique transactions or distinct features.

**Metadata status:** Column positions, names, Pandas data types and missing counts come from the notebook metadata CSV. SQL types and declared nullability come from the table DDL. Descriptions are maintained project documentation.

The MySQL type and SQL nullability columns are read from [`sql/02_create_tables.sql`](../sql/02_create_tables.sql). They describe the implemented DDL, not inferred Pandas types or live server metadata. `BOOLEAN` is the DDL spelling of MySQL `TINYINT(1)`. Observed missing counts are distinct from declared SQL nullability. The physical database adds `geolocation_id BIGINT AUTO_INCREMENT NOT NULL` as the primary key of `geolocation`; it is not a CSV field. The original raw data dictionary remains unchanged. See the [Database Implementation Report](database_implementation.md) for verification evidence.

## 2. Table inventory

| Dataset | CSV file | Rows | Columns | Implemented MySQL primary key |
|---|---|---:|---:|---|
| Orders | `orders_cleaned.csv` | 99,441 | 26 | `order_id` |
| Order Items | `order_items_cleaned.csv` | 112,650 | 8 | `(order_id, order_item_id)` |
| Payments | `payments_cleaned.csv` | 103,886 | 9 | `(order_id, payment_sequential)` |
| Reviews | `reviews_cleaned.csv` | 99,224 | 11 | `(review_id, order_id)` |
| Customers | `customers_cleaned.csv` | 99,441 | 34 | `customer_id` |
| Products | `products_cleaned.csv` | 32,951 | 26 | `product_id` |
| Sellers | `sellers_cleaned.csv` | 3,095 | 33 | `seller_id` |
| Geolocation | `geolocation_cleaned.csv` | 738,332 | 15 | `geolocation_id (MySQL only; absent from CSV)` |
| Category Translation | `category_translation_cleaned.csv` | 73 | 3 | `product_category_name` |
| Geolocation ZIP Lookup | `geolocation_zip_lookup.csv` | 19,015 | 29 | `geolocation_zip_prefix_standardized` |

## 3. Column definitions

### 3.1 Orders

**Grain:** One order  
**Implemented MySQL primary key:** `order_id`

| Position | Column | Pandas dtype | Missing | MySQL DDL type | SQL nullable | Description |
|---:|---|---|---:|---|---|---|
| 1 | `order_id` | `str` | 0 | `CHAR(32)` | No | Order identifier. |
| 2 | `customer_id` | `str` | 0 | `CHAR(32)` | No | Customer record identifier; references Customers. |
| 3 | `order_status` | `str` | 0 | `VARCHAR(32)` | No | Recorded order status. |
| 4 | `order_purchase_timestamp` | `datetime64[us]` | 0 | `DATETIME` | No | Purchase timestamp. |
| 5 | `order_approved_at` | `datetime64[us]` | 160 | `DATETIME` | Yes | Payment approval timestamp. |
| 6 | `order_delivered_carrier_date` | `datetime64[us]` | 1,783 | `DATETIME` | Yes | Handover to carrier timestamp. |
| 7 | `order_delivered_customer_date` | `datetime64[us]` | 2,965 | `DATETIME` | Yes | Delivery to customer timestamp. |
| 8 | `order_estimated_delivery_date` | `datetime64[us]` | 0 | `DATETIME` | No | Estimated delivery date/time. |
| 9 | `flag_approval_before_purchase` | `bool` | 0 | `BOOLEAN` | No | Approval precedes purchase. |
| 10 | `flag_carrier_before_approval` | `bool` | 0 | `BOOLEAN` | No | Carrier handover precedes approval. |
| 11 | `flag_delivery_before_carrier` | `bool` | 0 | `BOOLEAN` | No | Customer delivery precedes carrier handover. |
| 12 | `flag_delivery_before_purchase` | `bool` | 0 | `BOOLEAN` | No | Customer delivery precedes purchase. |
| 13 | `has_temporal_anomaly` | `bool` | 0 | `BOOLEAN` | No | At least one screened temporal anomaly. |
| 14 | `flag_missing_approval` | `bool` | 0 | `BOOLEAN` | No | Approval timestamp missing. |
| 15 | `flag_missing_carrier` | `bool` | 0 | `BOOLEAN` | No | Carrier timestamp missing. |
| 16 | `flag_missing_delivery` | `bool` | 0 | `BOOLEAN` | No | Delivery timestamp missing. |
| 17 | `has_missing_timestamp` | `bool` | 0 | `BOOLEAN` | No | At least one screened lifecycle timestamp missing. |
| 18 | `flag_delivered_missing_approval` | `bool` | 0 | `BOOLEAN` | No | Delivered order lacks approval timestamp. |
| 19 | `flag_delivered_missing_carrier` | `bool` | 0 | `BOOLEAN` | No | Delivered order lacks carrier timestamp. |
| 20 | `flag_delivered_missing_delivery` | `bool` | 0 | `BOOLEAN` | No | Delivered order lacks delivery timestamp. |
| 21 | `has_unexpected_missing_timestamp` | `bool` | 0 | `BOOLEAN` | No | Delivered order has at least one unexpected missing timestamp. |
| 22 | `is_valid_approval_duration` | `bool` | 0 | `BOOLEAN` | No | Required timestamps support approval-duration analysis. |
| 23 | `is_valid_shipping_duration` | `bool` | 0 | `BOOLEAN` | No | Required timestamps support shipping-duration analysis. |
| 24 | `is_valid_transit_duration` | `bool` | 0 | `BOOLEAN` | No | Required timestamps support transit-duration analysis. |
| 25 | `is_valid_delivery_duration` | `bool` | 0 | `BOOLEAN` | No | Delivered order supports purchase-to-delivery duration analysis. |
| 26 | `is_valid_on_time_analysis` | `bool` | 0 | `BOOLEAN` | No | Delivered order supports on-time delivery analysis. |

### 3.2 Order Items

**Grain:** One item position within an order  
**Implemented MySQL primary key:** `(order_id, order_item_id)`

| Position | Column | Pandas dtype | Missing | MySQL DDL type | SQL nullable | Description |
|---:|---|---|---:|---|---|---|
| 1 | `order_id` | `str` | 0 | `CHAR(32)` | No | Order reference. |
| 2 | `order_item_id` | `int64` | 0 | `INT` | No | Item sequence within an order. |
| 3 | `product_id` | `str` | 0 | `CHAR(32)` | No | Product reference. |
| 4 | `seller_id` | `str` | 0 | `CHAR(32)` | No | Seller reference. |
| 5 | `shipping_limit_date` | `datetime64[us]` | 0 | `DATETIME` | No | Item-level shipping deadline. |
| 6 | `price` | `float64` | 0 | `DECIMAL(14,2)` | No | Recorded item price in BRL. |
| 7 | `freight_value` | `float64` | 0 | `DECIMAL(14,2)` | No | Recorded freight charge in BRL. |
| 8 | `flag_zero_freight` | `bool` | 0 | `BOOLEAN` | No | Recorded freight charge equals zero. |

### 3.3 Payments

**Grain:** One payment sequence within an order  
**Implemented MySQL primary key:** `(order_id, payment_sequential)`

| Position | Column | Pandas dtype | Missing | MySQL DDL type | SQL nullable | Description |
|---:|---|---|---:|---|---|---|
| 1 | `order_id` | `str` | 0 | `CHAR(32)` | No | Order reference. |
| 2 | `payment_sequential` | `int64` | 0 | `INT` | No | Payment sequence within order. |
| 3 | `payment_type` | `str` | 0 | `VARCHAR(32)` | No | Recorded payment method. |
| 4 | `payment_installments` | `int64` | 0 | `INT` | No | Recorded installment count. |
| 5 | `payment_value` | `float64` | 0 | `DECIMAL(14,2)` | No | Recorded payment amount in BRL. |
| 6 | `flag_zero_payment` | `bool` | 0 | `BOOLEAN` | No | Payment amount equals zero. |
| 7 | `flag_zero_installments` | `bool` | 0 | `BOOLEAN` | No | Installment count equals zero. |
| 8 | `flag_undefined_payment_type` | `bool` | 0 | `BOOLEAN` | No | Payment method recorded as undefined. |
| 9 | `has_payment_quality_issue` | `bool` | 0 | `BOOLEAN` | No | At least one screened payment quality issue. |

### 3.4 Reviews

**Grain:** One observed review/order pair  
**Implemented MySQL primary key:** `(review_id, order_id)`

| Position | Column | Pandas dtype | Missing | MySQL DDL type | SQL nullable | Description |
|---:|---|---|---:|---|---|---|
| 1 | `review_id` | `str` | 0 | `CHAR(32)` | No | Review identifier; not individually unique. |
| 2 | `order_id` | `str` | 0 | `CHAR(32)` | No | Order reference. |
| 3 | `review_score` | `int64` | 0 | `TINYINT` | No | Recorded review score. |
| 4 | `review_comment_title` | `str` | 87,656 | `TEXT` | Yes | Original review title. |
| 5 | `review_comment_message` | `str` | 58,247 | `TEXT` | Yes | Original review message. |
| 6 | `review_creation_date` | `datetime64[us]` | 0 | `DATETIME` | No | Review creation timestamp. |
| 7 | `review_answer_timestamp` | `datetime64[us]` | 0 | `DATETIME` | No | Review answer timestamp. |
| 8 | `has_review_title` | `bool` | 0 | `BOOLEAN` | No | Nonblank review title after trimming for assessment. |
| 9 | `has_review_message` | `bool` | 0 | `BOOLEAN` | No | Nonblank review message after trimming for assessment. |
| 10 | `has_written_feedback` | `bool` | 0 | `BOOLEAN` | No | Nonblank title or message. |
| 11 | `flag_repeated_review_id` | `bool` | 0 | `BOOLEAN` | No | Review identifier occurs in more than one row. |

### 3.5 Customers

**Grain:** One customer record  
**Implemented MySQL primary key:** `customer_id`

| Position | Column | Pandas dtype | Missing | MySQL DDL type | SQL nullable | Description |
|---:|---|---|---:|---|---|---|
| 1 | `customer_id` | `str` | 0 | `CHAR(32)` | No | Unique customer record identifier. |
| 2 | `customer_unique_id` | `str` | 0 | `CHAR(32)` | No | Persistent customer identifier for repeat-customer analysis; not unique per row. |
| 3 | `customer_zip_code_prefix` | `int64` | 0 | `INT` | No | Original recorded ZIP prefix. |
| 4 | `customer_city` | `str` | 0 | `VARCHAR(255)` | No | Original city name. |
| 5 | `customer_state` | `str` | 0 | `CHAR(2)` | No | Original state code. |
| 6 | `customer_zip_prefix_standardized` | `string` | 0 | `CHAR(5)` | No | Standardized five-digit ZIP prefix; original retained. |
| 7 | `customer_city_normalized` | `str` | 0 | `VARCHAR(255)` | No | Normalized city name for comparison. |
| 8 | `geolocation_zip_prefix_standardized` | `string` | 278 | `CHAR(5)` | Yes | Five-digit ZIP reference key; null when unmatched in business tables. |
| 9 | `reference_state` | `str` | 278 | `CHAR(2)` | Yes | Selected dominant state. |
| 10 | `reference_city` | `str` | 304 | `VARCHAR(255)` | Yes | Selected normalized city within reference state. |
| 11 | `reference_latitude` | `float64` | 305 | `DOUBLE` | Yes | Median latitude of supporting screened observations. |
| 12 | `reference_longitude` | `float64` | 305 | `DOUBLE` | Yes | Median longitude of supporting screened observations. |
| 13 | `state_confidence_percentage` | `float64` | 278 | `DOUBLE` | Yes | Percentage of ZIP observations supporting selected state. |
| 14 | `city_confidence_percentage` | `float64` | 304 | `DOUBLE` | Yes | City observation agreement within selected state. |
| 15 | `reference_coordinate_count` | `float64` | 278 | `INT` | Yes | Number of observations supporting reference coordinates. |
| 16 | `coordinate_support_percentage` | `float64` | 278 | `DOUBLE` | Yes | Percentage of ZIP observations supporting reference coordinates. |
| 17 | `flag_zip_state_conflict` | `object` | 278 | `BOOLEAN` | Yes | ZIP has conflicting recorded states. |
| 18 | `flag_zip_city_ambiguity` | `object` | 278 | `BOOLEAN` | Yes | ZIP has multiple normalized cities. |
| 19 | `flag_no_reference_coordinates` | `object` | 278 | `BOOLEAN` | Yes | Reference coordinate pair unavailable. |
| 20 | `has_geographical_quality_issue` | `object` | 278 | `BOOLEAN` | Yes | ZIP-level combined geographical quality indicator. |
| 21 | `is_valid_distance_analysis` | `object` | 278 | `BOOLEAN` | Yes | ZIP reference satisfies conservative distance screening. |
| 22 | `geo_merge_status` | `category` | 0 | `VARCHAR(16)` | No | ZIP join indicator: both or left_only; right_only is unused in left join. |
| 23 | `flag_unmatched_zip` | `bool` | 0 | `BOOLEAN` | No | Original standardized ZIP not found in reference lookup. |
| 24 | `flag_missing_reference_state` | `bool` | 0 | `BOOLEAN` | No | Matched ZIP lacks selected state. |
| 25 | `flag_missing_reference_city` | `bool` | 0 | `BOOLEAN` | No | Matched ZIP lacks selected city. |
| 26 | `flag_customer_state_mismatch` | `bool` | 0 | `BOOLEAN` | No | Recorded state differs from available reference state. |
| 27 | `flag_customer_city_mismatch` | `bool` | 0 | `BOOLEAN` | No | Normalized city differs when states agree and reference city is available. |
| 28 | `flag_missing_reference_coordinates` | `bool` | 0 | `BOOLEAN` | No | Matched ZIP lacks a complete reference coordinate pair. |
| 29 | `flag_unreliable_reference_coordinates` | `boolean` | 0 | `BOOLEAN` | No | Matched ZIP has coordinates but fails ZIP distance eligibility. |
| 30 | `has_customer_geographical_issue` | `boolean` | 0 | `BOOLEAN` | No | Any entity quality flag or ZIP-level geographical quality flag. |
| 31 | `is_valid_customer_state_analysis` | `bool` | 0 | `BOOLEAN` | No | Recorded state is a valid Brazilian state code. |
| 32 | `is_valid_customer_city_analysis` | `bool` | 0 | `BOOLEAN` | No | State eligible, matched, and state/city agree with available references. |
| 33 | `is_valid_customer_map_analysis` | `boolean` | 0 | `BOOLEAN` | No | City eligible, coordinates available and no ZIP state conflict. |
| 34 | `is_valid_customer_distance_analysis` | `boolean` | 0 | `BOOLEAN` | No | Map eligible and ZIP-level distance eligibility passes. |

### 3.6 Products

**Grain:** One product  
**Implemented MySQL primary key:** `product_id`

| Position | Column | Pandas dtype | Missing | MySQL DDL type | SQL nullable | Description |
|---:|---|---|---:|---|---|---|
| 1 | `product_id` | `str` | 0 | `CHAR(32)` | No | Unique product identifier. |
| 2 | `product_category_name` | `str` | 610 | `VARCHAR(255)` | Yes | Original Portuguese category; nullable reference to Category Translation. |
| 3 | `product_name_length` | `float64` | 610 | `INT` | Yes | Recorded product name length; corrected source spelling. |
| 4 | `product_description_length` | `float64` | 610 | `INT` | Yes | Recorded description length; corrected source spelling. |
| 5 | `product_photos_qty` | `float64` | 610 | `INT` | Yes | Recorded photo count. |
| 6 | `product_weight_g` | `float64` | 2 | `DOUBLE` | Yes | Recorded weight in grams. |
| 7 | `product_length_cm` | `float64` | 2 | `DOUBLE` | Yes | Recorded length in centimetres. |
| 8 | `product_height_cm` | `float64` | 2 | `DOUBLE` | Yes | Recorded height in centimetres. |
| 9 | `product_width_cm` | `float64` | 2 | `DOUBLE` | Yes | Recorded width in centimetres. |
| 10 | `flag_missing_category` | `bool` | 0 | `BOOLEAN` | No | Original category missing. |
| 11 | `flag_missing_metadata` | `bool` | 0 | `BOOLEAN` | No | At least one product metadata attribute missing. |
| 12 | `flag_missing_physical_attributes` | `bool` | 0 | `BOOLEAN` | No | At least one physical measurement missing. |
| 13 | `has_missing_product_information` | `bool` | 0 | `BOOLEAN` | No | Any screened category, metadata or physical information missing. |
| 14 | `flag_zero_weight` | `bool` | 0 | `BOOLEAN` | No | Recorded weight equals zero. |
| 15 | `has_physical_measurement_issue` | `bool` | 0 | `BOOLEAN` | No | Missing physical measurements or zero weight. |
| 16 | `is_valid_category_analysis` | `bool` | 0 | `BOOLEAN` | No | Recorded category available. |
| 17 | `is_valid_metadata_analysis` | `bool` | 0 | `BOOLEAN` | No | Required metadata available. |
| 18 | `is_valid_weight_analysis` | `bool` | 0 | `BOOLEAN` | No | Weight passes implemented availability and validity rules. |
| 19 | `is_valid_dimension_analysis` | `bool` | 0 | `BOOLEAN` | No | Dimensions pass implemented availability and validity rules. |
| 20 | `is_valid_physical_analysis` | `bool` | 0 | `BOOLEAN` | No | Weight and dimension eligibility pass. |
| 21 | `product_category_name_english` | `str` | 610 | `VARCHAR(255)` | Yes | English translation of known Portuguese category. |
| 22 | `translation_source` | `str` | 610 | `VARCHAR(32)` | Yes | Original Olist or manual supplemental translation provenance. |
| 23 | `category_merge_status` | `category` | 0 | `VARCHAR(16)` | No | Category join indicator; both or left_only. |
| 24 | `flag_untranslated_category` | `bool` | 0 | `BOOLEAN` | No | Known category lacks English translation. |
| 25 | `flag_supplemental_translation` | `bool` | 0 | `BOOLEAN` | No | Category uses a manually supplemented translation. |
| 26 | `is_valid_english_category_analysis` | `bool` | 0 | `BOOLEAN` | No | Known category with nonblank English translation. |

### 3.7 Sellers

**Grain:** One seller record  
**Implemented MySQL primary key:** `seller_id`

| Position | Column | Pandas dtype | Missing | MySQL DDL type | SQL nullable | Description |
|---:|---|---|---:|---|---|---|
| 1 | `seller_id` | `str` | 0 | `CHAR(32)` | No | Unique seller identifier. |
| 2 | `seller_zip_code_prefix` | `int64` | 0 | `INT` | No | Original recorded ZIP prefix. |
| 3 | `seller_city` | `str` | 0 | `VARCHAR(255)` | No | Original city name. |
| 4 | `seller_state` | `str` | 0 | `CHAR(2)` | No | Original state code. |
| 5 | `seller_zip_prefix_standardized` | `string` | 0 | `CHAR(5)` | No | Standardized five-digit ZIP prefix; original retained. |
| 6 | `seller_city_normalized` | `str` | 0 | `VARCHAR(255)` | No | Normalized city name for comparison. |
| 7 | `geolocation_zip_prefix_standardized` | `string` | 7 | `CHAR(5)` | Yes | Five-digit ZIP reference key; null when unmatched in business tables. |
| 8 | `reference_state` | `str` | 7 | `CHAR(2)` | Yes | Selected dominant state. |
| 9 | `reference_city` | `str` | 7 | `VARCHAR(255)` | Yes | Selected normalized city within reference state. |
| 10 | `reference_latitude` | `float64` | 7 | `DOUBLE` | Yes | Median latitude of supporting screened observations. |
| 11 | `reference_longitude` | `float64` | 7 | `DOUBLE` | Yes | Median longitude of supporting screened observations. |
| 12 | `state_confidence_percentage` | `float64` | 7 | `DOUBLE` | Yes | Percentage of ZIP observations supporting selected state. |
| 13 | `city_confidence_percentage` | `float64` | 7 | `DOUBLE` | Yes | City observation agreement within selected state. |
| 14 | `reference_coordinate_count` | `float64` | 7 | `INT` | Yes | Number of observations supporting reference coordinates. |
| 15 | `coordinate_support_percentage` | `float64` | 7 | `DOUBLE` | Yes | Percentage of ZIP observations supporting reference coordinates. |
| 16 | `flag_zip_state_conflict` | `object` | 7 | `BOOLEAN` | Yes | ZIP has conflicting recorded states. |
| 17 | `flag_zip_city_ambiguity` | `object` | 7 | `BOOLEAN` | Yes | ZIP has multiple normalized cities. |
| 18 | `flag_no_reference_coordinates` | `object` | 7 | `BOOLEAN` | Yes | Reference coordinate pair unavailable. |
| 19 | `has_geographical_quality_issue` | `object` | 7 | `BOOLEAN` | Yes | ZIP-level combined geographical quality indicator. |
| 20 | `is_valid_distance_analysis` | `object` | 7 | `BOOLEAN` | Yes | ZIP reference satisfies conservative distance screening. |
| 21 | `geo_merge_status` | `category` | 0 | `VARCHAR(16)` | No | ZIP join indicator: both or left_only; right_only is unused in left join. |
| 22 | `flag_unmatched_zip` | `bool` | 0 | `BOOLEAN` | No | Original standardized ZIP not found in reference lookup. |
| 23 | `flag_missing_reference_state` | `bool` | 0 | `BOOLEAN` | No | Matched ZIP lacks selected state. |
| 24 | `flag_missing_reference_city` | `bool` | 0 | `BOOLEAN` | No | Matched ZIP lacks selected city. |
| 25 | `flag_seller_state_mismatch` | `bool` | 0 | `BOOLEAN` | No | Recorded state differs from available reference state. |
| 26 | `flag_seller_city_mismatch` | `bool` | 0 | `BOOLEAN` | No | Normalized city differs when states agree and reference city is available. |
| 27 | `flag_missing_reference_coordinates` | `bool` | 0 | `BOOLEAN` | No | Matched ZIP lacks a complete reference coordinate pair. |
| 28 | `flag_unreliable_reference_coordinates` | `boolean` | 0 | `BOOLEAN` | No | Matched ZIP has coordinates but fails ZIP distance eligibility. |
| 29 | `has_seller_geographical_issue` | `boolean` | 0 | `BOOLEAN` | No | Any entity quality flag or ZIP-level geographical quality flag. |
| 30 | `is_valid_seller_state_analysis` | `bool` | 0 | `BOOLEAN` | No | Recorded state is a valid Brazilian state code. |
| 31 | `is_valid_seller_city_analysis` | `bool` | 0 | `BOOLEAN` | No | State eligible, matched, and state/city agree with available references. |
| 32 | `is_valid_seller_map_analysis` | `boolean` | 0 | `BOOLEAN` | No | City eligible, coordinates available and no ZIP state conflict. |
| 33 | `is_valid_seller_distance_analysis` | `boolean` | 0 | `BOOLEAN` | No | Map eligible and ZIP-level distance eligibility passes. |

### 3.8 Geolocation

**Grain:** One deduplicated geographical observation  
**Implemented MySQL primary key:** `geolocation_id (MySQL only; absent from CSV)`

| Position | Column | Pandas dtype | Missing | MySQL DDL type | SQL nullable | Description |
|---:|---|---|---:|---|---|---|
| 1 | `geolocation_zip_code_prefix` | `int64` | 0 | `INT` | No | Original recorded ZIP prefix. |
| 2 | `geolocation_lat` | `float64` | 0 | `DOUBLE` | No | Recorded latitude. |
| 3 | `geolocation_lng` | `float64` | 0 | `DOUBLE` | No | Recorded longitude. |
| 4 | `geolocation_city` | `str` | 0 | `VARCHAR(255)` | No | Original recorded city. |
| 5 | `geolocation_state` | `str` | 0 | `CHAR(2)` | No | Original recorded state. |
| 6 | `geolocation_zip_prefix_standardized` | `string` | 0 | `CHAR(5)` | No | Standardized ZIP; references ZIP Lookup. |
| 7 | `geolocation_city_normalized` | `str` | 0 | `VARCHAR(255)` | No | Normalized city name. |
| 8 | `flag_invalid_global_coordinates` | `bool` | 0 | `BOOLEAN` | No | Coordinate pair outside global valid bounds. |
| 9 | `flag_outside_mainland_bounds` | `bool` | 0 | `BOOLEAN` | No | Coordinate outside approximate mainland screening rectangle. |
| 10 | `flag_island_exception` | `boolean` | 0 | `BOOLEAN` | No | Observation meets documented island exception. |
| 11 | `flag_suspicious_coordinates` | `boolean` | 0 | `BOOLEAN` | No | Coordinate fails implemented screening after exceptions. |
| 12 | `is_valid_coordinate_analysis` | `boolean` | 0 | `BOOLEAN` | No | Observation passes coordinate screening. |
| 13 | `flag_zip_state_conflict` | `bool` | 0 | `BOOLEAN` | No | ZIP has conflicting states. |
| 14 | `flag_zip_city_ambiguity` | `bool` | 0 | `BOOLEAN` | No | ZIP has multiple normalized city names. |
| 15 | `flag_zip_no_valid_coordinates` | `bool` | 0 | `BOOLEAN` | No | ZIP has no screened valid observations. |

### 3.9 Category Translation

**Grain:** One Portuguese category mapping  
**Implemented MySQL primary key:** `product_category_name`

| Position | Column | Pandas dtype | Missing | MySQL DDL type | SQL nullable | Description |
|---:|---|---|---:|---|---|---|
| 1 | `product_category_name` | `str` | 0 | `VARCHAR(255)` | No | Unique Portuguese category key. |
| 2 | `product_category_name_english` | `str` | 0 | `VARCHAR(255)` | No | English category label. |
| 3 | `translation_source` | `str` | 0 | `VARCHAR(32)` | No | olist_original or manual_supplement. |

### 3.10 Geolocation ZIP Lookup

**Grain:** One standardized ZIP prefix  
**Implemented MySQL primary key:** `geolocation_zip_prefix_standardized`

| Position | Column | Pandas dtype | Missing | MySQL DDL type | SQL nullable | Description |
|---:|---|---|---:|---|---|---|
| 1 | `geolocation_zip_prefix_standardized` | `string` | 0 | `CHAR(5)` | No | Unique five-digit ZIP reference key. |
| 2 | `total_observations` | `int64` | 0 | `INT` | No | Total deduplicated observations in ZIP. |
| 3 | `valid_observations` | `Int64` | 0 | `INT` | No | Observations passing coordinate screening. |
| 4 | `suspicious_observations` | `Int64` | 0 | `INT` | No | Observations failing coordinate screening. |
| 5 | `valid_coordinate_percentage` | `Float64` | 0 | `DOUBLE` | No | Valid observations as percentage of total observations. |
| 6 | `reference_state` | `str` | 0 | `CHAR(2)` | No | Selected dominant state. |
| 7 | `state_observation_count` | `int64` | 0 | `INT` | No | Observations supporting selected state. |
| 8 | `state_confidence_percentage` | `float64` | 0 | `DOUBLE` | No | State observation agreement percentage. |
| 9 | `flag_zip_state_conflict` | `bool` | 0 | `BOOLEAN` | No | Multiple recorded states for ZIP. |
| 10 | `flag_state_tie` | `bool` | 0 | `BOOLEAN` | No | Dominant state selection is tied. |
| 11 | `reference_city` | `str` | 39 | `VARCHAR(255)` | Yes | Selected normalized city within reference state; unresolved tie remains missing. |
| 12 | `city_observation_count` | `float64` | 39 | `INT` | Yes | Observations supporting selected city. |
| 13 | `city_confidence_percentage` | `float64` | 39 | `DOUBLE` | Yes | City observation agreement percentage within selected state. |
| 14 | `flag_zip_city_ambiguity` | `bool` | 0 | `BOOLEAN` | No | Multiple normalized cities for ZIP. |
| 15 | `flag_city_tie` | `bool` | 0 | `BOOLEAN` | No | Dominant city selection is tied. |
| 16 | `reference_latitude` | `float64` | 43 | `DOUBLE` | Yes | Median supporting latitude. |
| 17 | `reference_longitude` | `float64` | 43 | `DOUBLE` | Yes | Median supporting longitude. |
| 18 | `reference_coordinate_count` | `int64` | 0 | `INT` | No | Count of observations supporting reference coordinates. |
| 19 | `flag_no_reference_coordinates` | `bool` | 0 | `BOOLEAN` | No | Reference coordinate pair unavailable. |
| 20 | `coordinate_support_percentage` | `float64` | 0 | `DOUBLE` | No | Supporting coordinate observations as percentage of total ZIP observations. |
| 21 | `mean_distance_km` | `float64` | 43 | `DOUBLE` | Yes | Mean Haversine distance of supporting observations from reference. |
| 22 | `median_distance_km` | `float64` | 43 | `DOUBLE` | Yes | Median Haversine dispersion. |
| 23 | `p95_distance_km` | `float64` | 43 | `DOUBLE` | Yes | 95th-percentile Haversine dispersion. |
| 24 | `max_distance_km` | `float64` | 43 | `DOUBLE` | Yes | Maximum Haversine dispersion. |
| 25 | `flag_limited_coordinate_support` | `bool` | 0 | `BOOLEAN` | No | Fewer than three supporting coordinate observations. |
| 26 | `flag_high_spatial_dispersion` | `bool` | 0 | `BOOLEAN` | No | At least one configured dispersion threshold exceeded. |
| 27 | `flag_low_coordinate_support` | `bool` | 0 | `BOOLEAN` | No | Coordinate support below 80%. |
| 28 | `has_geographical_quality_issue` | `bool` | 0 | `BOOLEAN` | No | Combined ZIP geographical quality indicator. |
| 29 | `is_valid_distance_analysis` | `bool` | 0 | `BOOLEAN` | No | Reference satisfies all configured conservative distance eligibility rules. |

## 4. Relational constraints

| Child table | Child key | Parent table | Parent key | Nullable |
|---|---|---|---|---|
| Orders | `customer_id` | Customers | `customer_id` | No |
| Order Items | `order_id` | Orders | `order_id` | No |
| Order Items | `product_id` | Products | `product_id` | No |
| Order Items | `seller_id` | Sellers | `seller_id` | No |
| Payments | `order_id` | Orders | `order_id` | No |
| Reviews | `order_id` | Orders | `order_id` | No |
| Products | `product_category_name` | Category Translation | `product_category_name` | Yes |
| Customers | `geolocation_zip_prefix_standardized` | Geolocation ZIP Lookup | `geolocation_zip_prefix_standardized` | Yes |
| Sellers | `geolocation_zip_prefix_standardized` | Geolocation ZIP Lookup | `geolocation_zip_prefix_standardized` | Yes |
| Geolocation | `geolocation_zip_prefix_standardized` | Geolocation ZIP Lookup | `geolocation_zip_prefix_standardized` | No |

All ten implemented primary keys are unique and non-null. Customers–Orders was observed to be one-to-one by `customer_id`; `customer_unique_id` can repeat. The implemented `UNIQUE NOT NULL` constraint on `orders.customer_id` permits at most one order per customer record and requires a customer for every order. `category_translation.product_category_name_english` also has an implemented UNIQUE constraint. Detailed Geolocation uses the database-generated `geolocation_id` surrogate; no business primary key is established in the CSV. The original business ZIP prefixes must not be constrained directly to the lookup because 278 customer and seven seller records have unmatched ZIPs. The nullable joined reference key is used instead. Products retains 610 missing original categories. The 895 missing optional references are not orphan violations.

The physical schema has 10 primary keys, 10 foreign keys, 2 additional UNIQUE constraints and 22 CHECK constraints (44 in total). Post-ingestion validation found zero orphan references. See the [Data Model](data_model.md) and [Database Implementation Report](database_implementation.md).

## 5. Quality flags and eligibility

`flag_*` identifies a particular condition; `has_*` usually summarizes presence or quality; `is_valid_*` denotes eligibility for a specific analysis, not universal record validity. Flags may overlap. Missing joined reference flags are distinct from false flags. Original source records and values were retained except exact duplicate Geolocation observations; two supplemental translations were added.

- ZIP references are approximate, using dominant state, dominant city within state, and median coordinates from supporting screened observations. Tied selections are not resolved arbitrarily. Agreement percentages are not calibrated probabilities.
- ZIP distance eligibility requires coordinates, no state conflict or unresolved state/city tie, at least three supporting observations, support of at least 80%, median dispersion at most 2 km, p95 at most 10 km and maximum at most 25 km. These are project-defined thresholds, not external standards.
- Coordinate screening uses approximate mainland bounds (latitude −34 to 6, longitude −74 to −34) with a documented island exception; it is not a national-boundary test.
- Business map eligibility requires matched state/city agreement, available coordinates and no ZIP state conflict. Distance eligibility additionally requires the ZIP lookup distance flag. State eligibility only checks the original state code. Mismatches do not establish which source is correct.
- English category coverage is 73/73 known categories. The two project-defined mappings are `pc_gamer` → `gaming_pc` and `portateis_cozinha_e_preparadores_de_alimentos` → `portable_kitchen_appliances_and_food_processors`. Missing original categories remain null.
- Order duration and on-time flags apply to their specific timestamp requirements. For on-time analysis compare delivery and estimated calendar dates, not a midnight estimate as an exact deadline. Do not use source anomalies as evidence of actual negative durations.
- Monetary values are recorded BRL amounts, not automatically realized revenue. Aggregate Order Items and Payments separately by order before joining to prevent fanout. The temporary financial reconciliation table is not an exported business table.

## 6. CSV and MySQL ingestion conventions

CSV exports use UTF-8, commas, headers, no DataFrame index, empty missing fields, `True`/`False` Boolean text and datetime format `YYYY-MM-DD HH:MM:SS`. The verified loader in `src/data/load_data.py` restores reference dtypes, including nullable Boolean values stored as Python objects, categorical merge status and floating-point round-trip precision. The CSV format itself does not retain dtype information or distinguish all possible empty strings from missing values. Use explicit string parsing for standardized ZIP prefixes; never infer them as integers. Use nullable Boolean columns for missing reference flags and `DECIMAL(14,2)` for BRL amounts. Preserve coordinate precision. Use `utf8mb4` for text and a consistent key collation across related tables. Handle CSV quoting and multiline reviews with a proper CSV parser. Convert missing fields explicitly to SQL NULL and Boolean text explicitly to 0/1; do not rely on implicit SQL coercion. The initial ingestion and post-ingestion checks verified table counts, key integrity, financial totals and column-level null counts. Repeat the applicable checks after future data refreshes.

## 7. Maintenance

The source of exact Pandas dtypes, column order and missing-value counts is `processed_schema_metadata.csv`, generated in notebook Section 17.3. Regenerate the schema after changing processed data. Keep raw and processed documentation separate. The implemented DDL is maintained in `sql/02_create_tables.sql`; index and view definitions are maintained in `sql/04_create_indexes.sql` and `sql/05_create_views.sql`. Run `python scripts/generate_processed_schema.py` from the project root after metadata or DDL changes. The generator validates column names, order metadata and declared nullability compatibility; it does not connect to MySQL or replace post-ingestion validation. Update the documented baseline counts and descriptions deliberately if the model changes.
