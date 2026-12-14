-- ========================================================
-- Project: E-Commerce Sales Analytics Platform
-- File: 02_create_tables.sql
-- Purpose: Physical realtional table definitions
-- Database: ecommerce_analytics
-- Engine: InnoDB
-- MySQL Server: 8.0.44
-- ========================================================

USE ecommerce_analytics;

-- ============================================================
-- 1. CATEGORY TRANSLATION
-- Grain: One Portuguese product category
-- Expected records: 73
-- Columns: 3
-- ============================================================

CREATE TABLE category_translation (

    product_category_name
        VARCHAR(255)
        COLLATE utf8mb4_0900_bin
        NOT NULL,

    product_category_name_english
        VARCHAR(255)
        COLLATE utf8mb4_0900_bin
        NOT NULL,

    translation_source
        VARCHAR(32)
        COLLATE utf8mb4_0900_bin
        NOT NULL,

    PRIMARY KEY (product_category_name),

    CONSTRAINT uq_category_english
        UNIQUE (product_category_name_english),

    CONSTRAINT chk_category_source
        CHECK (
            translation_source IN (
                'olist_original',
                'manual_supplement'
            )
        )

) ENGINE = InnoDB
  DEFAULT CHARACTER SET = utf8mb4
  COLLATE = utf8mb4_0900_ai_ci;


-- ============================================================
-- 2. GEOLOCATION ZIP LOOKUP
-- Grain: One standardized geographical ZIP prefix
-- Expected records: 19015
-- Columns: 29
-- ============================================================

CREATE TABLE geolocation_zip_lookup (

    -- Primary identifier
    geolocation_zip_prefix_standardized
        CHAR(5)
        COLLATE utf8mb4_0900_bin
        NOT NULL,

    -- Observation statistics
    total_observations INT NOT NULL,
    valid_observations INT NOT NULL,
    suspicious_observations INT NOT NULL,
    valid_coordinate_percentage DOUBLE NOT NULL,

    -- State reference
    reference_state CHAR(2) NOT NULL,
    state_observation_count INT NOT NULL,
    state_confidence_percentage DOUBLE NOT NULL,
    flag_zip_state_conflict BOOLEAN NOT NULL,
    flag_state_tie BOOLEAN NOT NULL,

    -- City reference
    reference_city VARCHAR(255) NULL,
    city_observation_count INT NULL,
    city_confidence_percentage DOUBLE NULL,
    flag_zip_city_ambiguity BOOLEAN NOT NULL,
    flag_city_tie BOOLEAN NOT NULL,

    -- Representative coordinates
    reference_latitude DOUBLE NULL,
    reference_longitude DOUBLE NULL,
    reference_coordinate_count INT NOT NULL,
    flag_no_reference_coordinates BOOLEAN NOT NULL,
    coordinate_support_percentage DOUBLE NOT NULL,

    -- Spatial dispersion statistics
    mean_distance_km DOUBLE NULL,
    median_distance_km DOUBLE NULL,
    p95_distance_km DOUBLE NULL,
    max_distance_km DOUBLE NULL,

    -- Geographical quality and analytical eligibility
    flag_limited_coordinate_support BOOLEAN NOT NULL,
    flag_high_spatial_dispersion BOOLEAN NOT NULL,
    flag_low_coordinate_support BOOLEAN NOT NULL,
    has_geographical_quality_issue BOOLEAN NOT NULL,
    is_valid_distance_analysis BOOLEAN NOT NULL,

    -- Primary key
    PRIMARY KEY (
        geolocation_zip_prefix_standardized
    ),

    -- Observation count integrity
    CONSTRAINT chk_geo_observation_counts
        CHECK (
            total_observations > 0
            AND valid_observations >= 0
            AND suspicious_observations >= 0
            AND total_observations =
                valid_observations + suspicious_observations
        ),

    -- Percentage integrity
    CONSTRAINT chk_geo_percentage_ranges
        CHECK (
            valid_coordinate_percentage BETWEEN 0 AND 100
            AND state_confidence_percentage BETWEEN 0 AND 100
            AND city_confidence_percentage BETWEEN 0 AND 100
            AND coordinate_support_percentage BETWEEN 0 AND 100
        ),

    -- Boolean domain integrity
    CONSTRAINT chk_geo_boolean_values
        CHECK (
            flag_zip_state_conflict IN (0, 1)
            AND flag_state_tie IN (0, 1)
            AND flag_zip_city_ambiguity IN (0, 1)
            AND flag_city_tie IN (0, 1)
            AND flag_no_reference_coordinates IN (0, 1)
            AND flag_limited_coordinate_support IN (0, 1)
            AND flag_high_spatial_dispersion IN (0, 1)
            AND flag_low_coordinate_support IN (0, 1)
            AND has_geographical_quality_issue IN (0, 1)
            AND is_valid_distance_analysis IN (0, 1)
        )

) ENGINE = InnoDB
  DEFAULT CHARACTER SET = utf8mb4
  COLLATE = utf8mb4_0900_ai_ci;


-- ============================================================
-- 3. CUSTOMERS
-- Grain: One order-associated customer record
-- Expected records: 99441
-- Columns: 34
-- ============================================================

CREATE TABLE customers (

    -- Original customer attributes
    customer_id CHAR(32)
        COLLATE utf8mb4_0900_bin NOT NULL,

    customer_unique_id CHAR(32)
        COLLATE utf8mb4_0900_bin NOT NULL,

    customer_zip_code_prefix INT NOT NULL,
    customer_city VARCHAR(255) NOT NULL,
    customer_state CHAR(2) NOT NULL,

    -- Standardized geographical attributes
    customer_zip_prefix_standardized CHAR(5)
        COLLATE utf8mb4_0900_bin NOT NULL,

    customer_city_normalized VARCHAR(255) NOT NULL,

    -- Geographical reference key
    geolocation_zip_prefix_standardized CHAR(5)
        COLLATE utf8mb4_0900_bin NULL,

    -- Enriched geographical reference attributes
    reference_state CHAR(2) NULL,
    reference_city VARCHAR(255) NULL,
    reference_latitude DOUBLE NULL,
    reference_longitude DOUBLE NULL,

    state_confidence_percentage DOUBLE NULL,
    city_confidence_percentage DOUBLE NULL,
    reference_coordinate_count INT NULL,
    coordinate_support_percentage DOUBLE NULL,

    -- Inherited geographical quality flags
    flag_zip_state_conflict BOOLEAN NULL,
    flag_zip_city_ambiguity BOOLEAN NULL,
    flag_no_reference_coordinates BOOLEAN NULL,
    has_geographical_quality_issue BOOLEAN NULL,
    is_valid_distance_analysis BOOLEAN NULL,

    -- Geographical join status
    geo_merge_status VARCHAR(16)
        COLLATE utf8mb4_0900_bin NOT NULL,

    -- Customer-specific geographical quality flags
    flag_unmatched_zip BOOLEAN NOT NULL,
    flag_missing_reference_state BOOLEAN NOT NULL,
    flag_missing_reference_city BOOLEAN NOT NULL,
    flag_customer_state_mismatch BOOLEAN NOT NULL,
    flag_customer_city_mismatch BOOLEAN NOT NULL,
    flag_missing_reference_coordinates BOOLEAN NOT NULL,
    flag_unreliable_reference_coordinates BOOLEAN NOT NULL,
    has_customer_geographical_issue BOOLEAN NOT NULL,

    -- Customer analytical eligibility
    is_valid_customer_state_analysis BOOLEAN NOT NULL,
    is_valid_customer_city_analysis BOOLEAN NOT NULL,
    is_valid_customer_map_analysis BOOLEAN NOT NULL,
    is_valid_customer_distance_analysis BOOLEAN NOT NULL,

    -- Primary key
    PRIMARY KEY (customer_id),

    -- Geographical foreign key
    CONSTRAINT fk_customers_geo_lookup
        FOREIGN KEY (geolocation_zip_prefix_standardized)
        REFERENCES geolocation_zip_lookup (
            geolocation_zip_prefix_standardized
        ),

    -- Merge status integrity
    CONSTRAINT chk_customers_geo_merge_status
        CHECK (
            geo_merge_status IN ('both', 'left_only')
        ),

    -- Inherited Boolean domain integrity
    CONSTRAINT chk_customers_reference_booleans
        CHECK (
            flag_zip_state_conflict IN (0, 1)
            AND flag_zip_city_ambiguity IN (0, 1)
            AND flag_no_reference_coordinates IN (0, 1)
            AND has_geographical_quality_issue IN (0, 1)
            AND is_valid_distance_analysis IN (0, 1)
        ),

    -- Customer Boolean domain integrity
    CONSTRAINT chk_customers_boolean_values
        CHECK (
            flag_unmatched_zip IN (0, 1)
            AND flag_missing_reference_state IN (0, 1)
            AND flag_missing_reference_city IN (0, 1)
            AND flag_customer_state_mismatch IN (0, 1)
            AND flag_customer_city_mismatch IN (0, 1)
            AND flag_missing_reference_coordinates IN (0, 1)
            AND flag_unreliable_reference_coordinates IN (0, 1)
            AND has_customer_geographical_issue IN (0, 1)
            AND is_valid_customer_state_analysis IN (0, 1)
            AND is_valid_customer_city_analysis IN (0, 1)
            AND is_valid_customer_map_analysis IN (0, 1)
            AND is_valid_customer_distance_analysis IN (0, 1)
        )

) ENGINE = InnoDB
  DEFAULT CHARACTER SET = utf8mb4
  COLLATE = utf8mb4_0900_ai_ci;



-- ============================================================
-- 4. SELLERS
-- Grain: One seller record
-- Expected records: 3095
-- Columns: 33
-- ============================================================

CREATE TABLE sellers (

    -- Original seller attributes
    seller_id CHAR(32)
        COLLATE utf8mb4_0900_bin NOT NULL,

    seller_zip_code_prefix INT NOT NULL,
    seller_city VARCHAR(255) NOT NULL,
    seller_state CHAR(2) NOT NULL,

    -- Standardized geographical attributes
    seller_zip_prefix_standardized CHAR(5)
        COLLATE utf8mb4_0900_bin NOT NULL,

    seller_city_normalized VARCHAR(255) NOT NULL,

    -- Geographical reference key
    geolocation_zip_prefix_standardized CHAR(5)
        COLLATE utf8mb4_0900_bin NULL,

    -- Enriched geographical reference attributes
    reference_state CHAR(2) NULL,
    reference_city VARCHAR(255) NULL,
    reference_latitude DOUBLE NULL,
    reference_longitude DOUBLE NULL,

    state_confidence_percentage DOUBLE NULL,
    city_confidence_percentage DOUBLE NULL,
    reference_coordinate_count INT NULL,
    coordinate_support_percentage DOUBLE NULL,

    -- Inherited geographical quality flags
    flag_zip_state_conflict BOOLEAN NULL,
    flag_zip_city_ambiguity BOOLEAN NULL,
    flag_no_reference_coordinates BOOLEAN NULL,
    has_geographical_quality_issue BOOLEAN NULL,
    is_valid_distance_analysis BOOLEAN NULL,

    -- Geographical join status
    geo_merge_status VARCHAR(16)
        COLLATE utf8mb4_0900_bin NOT NULL,

    -- Seller-specific geographical quality flags
    flag_unmatched_zip BOOLEAN NOT NULL,
    flag_missing_reference_state BOOLEAN NOT NULL,
    flag_missing_reference_city BOOLEAN NOT NULL,
    flag_seller_state_mismatch BOOLEAN NOT NULL,
    flag_seller_city_mismatch BOOLEAN NOT NULL,
    flag_missing_reference_coordinates BOOLEAN NOT NULL,
    flag_unreliable_reference_coordinates BOOLEAN NOT NULL,
    has_seller_geographical_issue BOOLEAN NOT NULL,

    -- Seller analytical eligibility
    is_valid_seller_state_analysis BOOLEAN NOT NULL,
    is_valid_seller_city_analysis BOOLEAN NOT NULL,
    is_valid_seller_map_analysis BOOLEAN NOT NULL,
    is_valid_seller_distance_analysis BOOLEAN NOT NULL,

    -- Primary key
    PRIMARY KEY (seller_id),

    -- Geographical foreign key
    CONSTRAINT fk_sellers_geo_lookup
        FOREIGN KEY (geolocation_zip_prefix_standardized)
        REFERENCES geolocation_zip_lookup (
            geolocation_zip_prefix_standardized
        ),

    -- Merge status integrity
    CONSTRAINT chk_sellers_geo_merge_status
        CHECK (
            geo_merge_status IN ('both', 'left_only')
        ),

    -- Inherited Boolean domain integrity
    CONSTRAINT chk_sellers_reference_booleans
        CHECK (
            flag_zip_state_conflict IN (0, 1)
            AND flag_zip_city_ambiguity IN (0, 1)
            AND flag_no_reference_coordinates IN (0, 1)
            AND has_geographical_quality_issue IN (0, 1)
            AND is_valid_distance_analysis IN (0, 1)
        ),

    -- Seller Boolean domain integrity
    CONSTRAINT chk_sellers_boolean_values
        CHECK (
            flag_unmatched_zip IN (0, 1)
            AND flag_missing_reference_state IN (0, 1)
            AND flag_missing_reference_city IN (0, 1)
            AND flag_seller_state_mismatch IN (0, 1)
            AND flag_seller_city_mismatch IN (0, 1)
            AND flag_missing_reference_coordinates IN (0, 1)
            AND flag_unreliable_reference_coordinates IN (0, 1)
            AND has_seller_geographical_issue IN (0, 1)
            AND is_valid_seller_state_analysis IN (0, 1)
            AND is_valid_seller_city_analysis IN (0, 1)
            AND is_valid_seller_map_analysis IN (0, 1)
            AND is_valid_seller_distance_analysis IN (0, 1)
        )

) ENGINE = InnoDB
  DEFAULT CHARACTER SET = utf8mb4
  COLLATE = utf8mb4_0900_ai_ci;



-- ============================================================
-- 5. PRODUCTS
-- Grain: One product
-- Expected records: 32951
-- Columns: 26
-- ============================================================

CREATE TABLE products (

    -- Original product identifier
    product_id CHAR(32)
        COLLATE utf8mb4_0900_bin NOT NULL,

    -- Original product category
    product_category_name VARCHAR(255)
        COLLATE utf8mb4_0900_bin NULL,

    -- Product metadata
    product_name_length INT NULL,
    product_description_length INT NULL,
    product_photos_qty INT NULL,

    -- Physical measurements
    product_weight_g DOUBLE NULL,
    product_length_cm DOUBLE NULL,
    product_height_cm DOUBLE NULL,
    product_width_cm DOUBLE NULL,

    -- Product quality flags
    flag_missing_category BOOLEAN NOT NULL,
    flag_missing_metadata BOOLEAN NOT NULL,
    flag_missing_physical_attributes BOOLEAN NOT NULL,
    has_missing_product_information BOOLEAN NOT NULL,
    flag_zero_weight BOOLEAN NOT NULL,
    has_physical_measurement_issue BOOLEAN NOT NULL,

    -- Product analytical eligibility
    is_valid_category_analysis BOOLEAN NOT NULL,
    is_valid_metadata_analysis BOOLEAN NOT NULL,
    is_valid_weight_analysis BOOLEAN NOT NULL,
    is_valid_dimension_analysis BOOLEAN NOT NULL,
    is_valid_physical_analysis BOOLEAN NOT NULL,

    -- Category enrichment attributes
    product_category_name_english VARCHAR(255)
        COLLATE utf8mb4_0900_bin NULL,

    translation_source VARCHAR(32)
        COLLATE utf8mb4_0900_bin NULL,

    category_merge_status VARCHAR(16)
        COLLATE utf8mb4_0900_bin NOT NULL,

    -- Category translation quality and eligibility
    flag_untranslated_category BOOLEAN NOT NULL,
    flag_supplemental_translation BOOLEAN NOT NULL,
    is_valid_english_category_analysis BOOLEAN NOT NULL,

    -- Primary key
    PRIMARY KEY (product_id),

    -- Category translation foreign key
    CONSTRAINT fk_products_category_translation
        FOREIGN KEY (product_category_name)
        REFERENCES category_translation (
            product_category_name
        ),

    -- Translation provenance integrity
    CONSTRAINT chk_products_translation_source
        CHECK (
            translation_source IN (
                'olist_original',
                'manual_supplement'
            )
        ),

    -- Category merge status integrity
    CONSTRAINT chk_products_category_merge_status
        CHECK (
            category_merge_status IN (
                'both',
                'left_only'
            )
        ),

    -- Boolean domain integrity
    CONSTRAINT chk_products_boolean_values
        CHECK (
            flag_missing_category IN (0, 1)
            AND flag_missing_metadata IN (0, 1)
            AND flag_missing_physical_attributes IN (0, 1)
            AND has_missing_product_information IN (0, 1)
            AND flag_zero_weight IN (0, 1)
            AND has_physical_measurement_issue IN (0, 1)
            AND is_valid_category_analysis IN (0, 1)
            AND is_valid_metadata_analysis IN (0, 1)
            AND is_valid_weight_analysis IN (0, 1)
            AND is_valid_dimension_analysis IN (0, 1)
            AND is_valid_physical_analysis IN (0, 1)
            AND flag_untranslated_category IN (0, 1)
            AND flag_supplemental_translation IN (0, 1)
            AND is_valid_english_category_analysis IN (0, 1)
        )

) ENGINE = InnoDB
  DEFAULT CHARACTER SET = utf8mb4
  COLLATE = utf8mb4_0900_ai_ci;



-- ============================================================
-- 6. GEOLOCATION
-- Grain: One deduplicated geographical observation
-- Expected records: 738332
-- CSV columns: 15
-- Database columns: 16
-- ============================================================

CREATE TABLE geolocation (

    -- Database-generated surrogate identifier
    geolocation_id BIGINT AUTO_INCREMENT NOT NULL,

    -- Original geographical attributes
    geolocation_zip_code_prefix INT NOT NULL,
    geolocation_lat DOUBLE NOT NULL,
    geolocation_lng DOUBLE NOT NULL,
    geolocation_city VARCHAR(255) NOT NULL,
    geolocation_state CHAR(2) NOT NULL,

    -- Standardized geographical attributes
    geolocation_zip_prefix_standardized CHAR(5)
        COLLATE utf8mb4_0900_bin NOT NULL,

    geolocation_city_normalized VARCHAR(255) NOT NULL,

    -- Coordinate quality flags
    flag_invalid_global_coordinates BOOLEAN NOT NULL,
    flag_outside_mainland_bounds BOOLEAN NOT NULL,
    flag_island_exception BOOLEAN NOT NULL,
    flag_suspicious_coordinates BOOLEAN NOT NULL,

    -- Coordinate analytical eligibility
    is_valid_coordinate_analysis BOOLEAN NOT NULL,

    -- ZIP-level quality indicators
    flag_zip_state_conflict BOOLEAN NOT NULL,
    flag_zip_city_ambiguity BOOLEAN NOT NULL,
    flag_zip_no_valid_coordinates BOOLEAN NOT NULL,

    -- Surrogate primary key
    PRIMARY KEY (geolocation_id),

    -- Mandatory geographical reference
    CONSTRAINT fk_geolocation_geo_lookup
        FOREIGN KEY (geolocation_zip_prefix_standardized)
        REFERENCES geolocation_zip_lookup (
            geolocation_zip_prefix_standardized
        ),

    -- Boolean domain integrity
    CONSTRAINT chk_geolocation_boolean_values
        CHECK (
            flag_invalid_global_coordinates IN (0, 1)
            AND flag_outside_mainland_bounds IN (0, 1)
            AND flag_island_exception IN (0, 1)
            AND flag_suspicious_coordinates IN (0, 1)
            AND is_valid_coordinate_analysis IN (0, 1)
            AND flag_zip_state_conflict IN (0, 1)
            AND flag_zip_city_ambiguity IN (0, 1)
            AND flag_zip_no_valid_coordinates IN (0, 1)
        )

) ENGINE = InnoDB
  DEFAULT CHARACTER SET = utf8mb4
  COLLATE = utf8mb4_0900_ai_ci;



-- ============================================================
-- 7. ORDERS
-- Grain: One order
-- Expected records: 99441
-- Columns: 26
-- ============================================================

CREATE TABLE orders (

    -- Order and customer identifiers
    order_id CHAR(32)
        COLLATE utf8mb4_0900_bin NOT NULL,

    customer_id CHAR(32)
        COLLATE utf8mb4_0900_bin NOT NULL,

    -- Order status
    order_status VARCHAR(32) NOT NULL,

    -- Order lifecycle timestamps
    order_purchase_timestamp DATETIME NOT NULL,
    order_approved_at DATETIME NULL,
    order_delivered_carrier_date DATETIME NULL,
    order_delivered_customer_date DATETIME NULL,
    order_estimated_delivery_date DATETIME NOT NULL,

    -- Temporal anomaly flags
    flag_approval_before_purchase BOOLEAN NOT NULL,
    flag_carrier_before_approval BOOLEAN NOT NULL,
    flag_delivery_before_carrier BOOLEAN NOT NULL,
    flag_delivery_before_purchase BOOLEAN NOT NULL,
    has_temporal_anomaly BOOLEAN NOT NULL,

    -- Missing timestamp flags
    flag_missing_approval BOOLEAN NOT NULL,
    flag_missing_carrier BOOLEAN NOT NULL,
    flag_missing_delivery BOOLEAN NOT NULL,
    has_missing_timestamp BOOLEAN NOT NULL,

    -- Unexpected missing timestamp flags
    flag_delivered_missing_approval BOOLEAN NOT NULL,
    flag_delivered_missing_carrier BOOLEAN NOT NULL,
    flag_delivered_missing_delivery BOOLEAN NOT NULL,
    has_unexpected_missing_timestamp BOOLEAN NOT NULL,

    -- Temporal analytical eligibility
    is_valid_approval_duration BOOLEAN NOT NULL,
    is_valid_shipping_duration BOOLEAN NOT NULL,
    is_valid_transit_duration BOOLEAN NOT NULL,
    is_valid_delivery_duration BOOLEAN NOT NULL,
    is_valid_on_time_analysis BOOLEAN NOT NULL,

    -- Primary key
    PRIMARY KEY (order_id),

    -- Customer cardinality constraint
    CONSTRAINT uq_orders_customer_id
        UNIQUE (customer_id),

    -- Mandatory customer reference
    CONSTRAINT fk_orders_customers
        FOREIGN KEY (customer_id)
        REFERENCES customers (customer_id),

    -- Boolean domain integrity
    CONSTRAINT chk_orders_boolean_values
        CHECK (
            flag_approval_before_purchase IN (0, 1)
            AND flag_carrier_before_approval IN (0, 1)
            AND flag_delivery_before_carrier IN (0, 1)
            AND flag_delivery_before_purchase IN (0, 1)
            AND has_temporal_anomaly IN (0, 1)
            AND flag_missing_approval IN (0, 1)
            AND flag_missing_carrier IN (0, 1)
            AND flag_missing_delivery IN (0, 1)
            AND has_missing_timestamp IN (0, 1)
            AND flag_delivered_missing_approval IN (0, 1)
            AND flag_delivered_missing_carrier IN (0, 1)
            AND flag_delivered_missing_delivery IN (0, 1)
            AND has_unexpected_missing_timestamp IN (0, 1)
            AND is_valid_approval_duration IN (0, 1)
            AND is_valid_shipping_duration IN (0, 1)
            AND is_valid_transit_duration IN (0, 1)
            AND is_valid_delivery_duration IN (0, 1)
            AND is_valid_on_time_analysis IN (0, 1)
        )

) ENGINE = InnoDB
  DEFAULT CHARACTER SET = utf8mb4
  COLLATE = utf8mb4_0900_ai_ci;



-- ============================================================
-- 8. ORDER ITEMS
-- Grain: One item within an order
-- Expected records: 112650
-- Columns: 8
-- ============================================================

CREATE TABLE order_items (

    -- Composite key attributes
    order_id CHAR(32)
        COLLATE utf8mb4_0900_bin NOT NULL,

    order_item_id INT NOT NULL,

    -- Product and seller references
    product_id CHAR(32)
        COLLATE utf8mb4_0900_bin NOT NULL,

    seller_id CHAR(32)
        COLLATE utf8mb4_0900_bin NOT NULL,

    -- Item shipping deadline
    shipping_limit_date DATETIME NOT NULL,

    -- Financial attributes in BRL
    price DECIMAL(14, 2) NOT NULL,
    freight_value DECIMAL(14, 2) NOT NULL,

    -- Financial quality flag
    flag_zero_freight BOOLEAN NOT NULL,

    -- Composite primary key
    PRIMARY KEY (order_id, order_item_id),

    -- Mandatory order reference
    CONSTRAINT fk_order_items_orders
        FOREIGN KEY (order_id)
        REFERENCES orders (order_id),

    -- Mandatory product reference
    CONSTRAINT fk_order_items_products
        FOREIGN KEY (product_id)
        REFERENCES products (product_id),

    -- Mandatory seller reference
    CONSTRAINT fk_order_items_sellers
        FOREIGN KEY (seller_id)
        REFERENCES sellers (seller_id),

    -- Financial value integrity
    CONSTRAINT chk_order_items_financial_values
        CHECK (
            price > 0
            AND freight_value >= 0
        ),

    -- Boolean domain integrity
    CONSTRAINT chk_order_items_boolean_values
        CHECK (
            flag_zero_freight IN (0, 1)
        )

) ENGINE = InnoDB
  DEFAULT CHARACTER SET = utf8mb4
  COLLATE = utf8mb4_0900_ai_ci;



-- ============================================================
-- 9. PAYMENTS
-- Grain: One payment sequence within an order
-- Expected records: 103886
-- Columns: 9
-- ============================================================

CREATE TABLE payments (

    -- Composite key attributes
    order_id CHAR(32)
        COLLATE utf8mb4_0900_bin NOT NULL,

    payment_sequential INT NOT NULL,

    -- Payment attributes
    payment_type VARCHAR(32) NOT NULL,
    payment_installments INT NOT NULL,
    payment_value DECIMAL(14, 2) NOT NULL,

    -- Payment quality flags
    flag_zero_payment BOOLEAN NOT NULL,
    flag_zero_installments BOOLEAN NOT NULL,
    flag_undefined_payment_type BOOLEAN NOT NULL,
    has_payment_quality_issue BOOLEAN NOT NULL,

    -- Composite primary key
    PRIMARY KEY (order_id, payment_sequential),

    -- Mandatory order reference
    CONSTRAINT fk_payments_orders
        FOREIGN KEY (order_id)
        REFERENCES orders (order_id),

    -- Payment value integrity
    CONSTRAINT chk_payments_financial_values
        CHECK (
            payment_value >= 0
            AND payment_installments >= 0
        ),

    -- Payment sequence integrity
    CONSTRAINT chk_payments_sequence
        CHECK (
            payment_sequential > 0
        ),

    -- Boolean domain integrity
    CONSTRAINT chk_payments_boolean_values
        CHECK (
            flag_zero_payment IN (0, 1)
            AND flag_zero_installments IN (0, 1)
            AND flag_undefined_payment_type IN (0, 1)
            AND has_payment_quality_issue IN (0, 1)
        )

) ENGINE = InnoDB
  DEFAULT CHARACTER SET = utf8mb4
  COLLATE = utf8mb4_0900_ai_ci;



-- ============================================================
-- 10. REVIEWS
-- Grain: One review-order combination
-- Expected records: 99224
-- Columns: 11
-- ============================================================

CREATE TABLE reviews (

    -- Composite key attributes
    review_id CHAR(32)
        COLLATE utf8mb4_0900_bin NOT NULL,

    order_id CHAR(32)
        COLLATE utf8mb4_0900_bin NOT NULL,

    -- Review attributes
    review_score TINYINT NOT NULL,
    review_comment_title TEXT NULL,
    review_comment_message TEXT NULL,

    -- Review timestamps
    review_creation_date DATETIME NOT NULL,
    review_answer_timestamp DATETIME NOT NULL,

    -- Review quality flags
    has_review_title BOOLEAN NOT NULL,
    has_review_message BOOLEAN NOT NULL,
    has_written_feedback BOOLEAN NOT NULL,
    flag_repeated_review_id BOOLEAN NOT NULL,

    -- Composite primary key
    PRIMARY KEY (review_id, order_id),

    -- Mandatory order reference
    CONSTRAINT fk_reviews_orders
        FOREIGN KEY (order_id)
        REFERENCES orders (order_id),

    -- Review score integrity
    CONSTRAINT chk_reviews_score
        CHECK (
            review_score BETWEEN 1 AND 5
        ),

    -- Boolean domain integrity
    CONSTRAINT chk_reviews_boolean_values
        CHECK (
            has_review_title IN (0, 1)
            AND has_review_message IN (0, 1)
            AND has_written_feedback IN (0, 1)
            AND flag_repeated_review_id IN (0, 1)
        )

) ENGINE = InnoDB
  DEFAULT CHARACTER SET = utf8mb4
  COLLATE = utf8mb4_0900_ai_ci;
