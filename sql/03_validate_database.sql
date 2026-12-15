
-- ============================================================
-- Project: E-Commerce Sales Analytics Platform
-- File: 03_validate_database.sql
-- Purpose: Database schema and data integrity validation
-- MySQL Server: 8.0.44
-- ============================================================

USE ecommerce_analytics;


-- ============================================================
-- SECTION 1: PHYSICAL SCHEMA VALIDATION
-- ============================================================

-- 1.1 Verify database configuration

SELECT
    SCHEMA_NAME,
    DEFAULT_CHARACTER_SET_NAME,
    DEFAULT_COLLATION_NAME
FROM information_schema.SCHEMATA
WHERE SCHEMA_NAME = 'ecommerce_analytics';


-- 1.2 Verify active database

SELECT DATABASE() AS active_database;


-- 1.3 Verify table inventory

SHOW TABLES;


-- 1.4 Verify total tables
-- Expected: 10

SELECT COUNT(*) AS total_tables
FROM information_schema.TABLES
WHERE TABLE_SCHEMA = 'ecommerce_analytics'
    AND TABLE_TYPE = 'BASE TABLE';


-- 1.5 Verify total columns
-- Expected: 195

SELECT COUNT(*) AS total_columns
FROM information_schema.COLUMNS
WHERE TABLE_SCHEMA = 'ecommerce_analytics';


-- 1.6 Verify table storage engines and collations
-- Expected: InnoDB, utf8mb4_0900_ai_ci

SELECT
    TABLE_NAME,
    ENGINE,
    TABLE_COLLATION
FROM information_schema.TABLES
WHERE TABLE_SCHEMA = 'ecommerce_analytics'
    AND TABLE_TYPE = 'BASE TABLE'
ORDER BY TABLE_NAME;


-- 1.7 Verify constraint counts
-- Expected:
-- PRIMARY KEY: 10
-- FOREIGN KEY: 10
-- UNIQUE: 2
-- CHECK: 22

SELECT
    CONSTRAINT_TYPE,
    COUNT(*) AS total_constraints
FROM information_schema.TABLE_CONSTRAINTS
WHERE CONSTRAINT_SCHEMA = 'ecommerce_analytics'
GROUP BY CONSTRAINT_TYPE;


-- 1.8 Verify foreign key relationships
-- Expected: 10 relationships

SELECT
    TABLE_NAME AS child_table,
    COLUMN_NAME AS child_column,
    REFERENCED_TABLE_NAME AS parent_table,
    REFERENCED_COLUMN_NAME AS parent_column
FROM information_schema.KEY_COLUMN_USAGE
WHERE TABLE_SCHEMA = 'ecommerce_analytics'
    AND REFERENCED_TABLE_NAME IS NOT NULL
ORDER BY TABLE_NAME, COLUMN_NAME;


-- 1.9 Verify column nullability
-- Expected: NO = 143, YES = 52

SELECT
    IS_NULLABLE,
    COUNT(*) AS total_columns
FROM information_schema.COLUMNS
WHERE TABLE_SCHEMA = 'ecommerce_analytics'
GROUP BY IS_NULLABLE;


-- 1.10 Verify geographical surrogate primary key

SELECT
    COLUMN_NAME,
    COLUMN_TYPE,
    COLUMN_KEY,
    EXTRA
FROM information_schema.COLUMNS
WHERE TABLE_SCHEMA = 'ecommerce_analytics'
    AND TABLE_NAME = 'geolocation'
    AND COLUMN_NAME = 'geolocation_id';


-- ============================================================
-- SECTION 2: POST-INGESTION DATA VALIDATION
-- ============================================================


-- ============================================================
-- POST-INGESTION DATABASE INTEGRITY VALIDATION
-- ============================================================


-- ============================================================
-- 1. PRIMARY KEY UNIQUENESS AND ENTITY INTEGRITY
-- ============================================================

WITH key_audit AS (

    SELECT
        'category_translation' AS table_name,
        COUNT(*) AS total_rows,
        COUNT(DISTINCT product_category_name) AS unique_keys,
        COUNT(*) - COUNT(product_category_name) AS null_keys
    FROM category_translation

    UNION ALL

    SELECT
        'geolocation_zip_lookup',
        COUNT(*),
        COUNT(DISTINCT geolocation_zip_prefix_standardized),
        COUNT(*) - COUNT(geolocation_zip_prefix_standardized)
    FROM geolocation_zip_lookup

    UNION ALL

    SELECT
        'customers',
        COUNT(*),
        COUNT(DISTINCT customer_id),
        COUNT(*) - COUNT(customer_id)
    FROM customers

    UNION ALL

    SELECT
        'sellers',
        COUNT(*),
        COUNT(DISTINCT seller_id),
        COUNT(*) - COUNT(seller_id)
    FROM sellers

    UNION ALL

    SELECT
        'products',
        COUNT(*),
        COUNT(DISTINCT product_id),
        COUNT(*) - COUNT(product_id)
    FROM products

    UNION ALL

    SELECT
        'geolocation',
        COUNT(*),
        COUNT(DISTINCT geolocation_id),
        COUNT(*) - COUNT(geolocation_id)
    FROM geolocation

    UNION ALL

    SELECT
        'orders',
        COUNT(*),
        COUNT(DISTINCT order_id),
        COUNT(*) - COUNT(order_id)
    FROM orders

    UNION ALL

    SELECT
        'order_items',
        COUNT(*),
        COUNT(DISTINCT order_id, order_item_id),
        COUNT(
            CASE
                WHEN order_id IS NULL
                    OR order_item_id IS NULL
                THEN 1
            END
        )
    FROM order_items

    UNION ALL

    SELECT
        'payments',
        COUNT(*),
        COUNT(DISTINCT order_id, payment_sequential),
        COUNT(
            CASE
                WHEN order_id IS NULL
                    OR payment_sequential IS NULL
                THEN 1
            END
        )
    FROM payments

    UNION ALL

    SELECT
        'reviews',
        COUNT(*),
        COUNT(DISTINCT review_id, order_id),
        COUNT(
            CASE
                WHEN review_id IS NULL
                    OR order_id IS NULL
                THEN 1
            END
        )
    FROM reviews

)

SELECT
    table_name,
    total_rows,
    unique_keys,
    null_keys,

    total_rows - unique_keys - null_keys
        AS duplicate_key_rows,

    CASE
        WHEN total_rows = unique_keys
            AND null_keys = 0
        THEN 'PASS'
        ELSE 'FAIL'
    END AS validation_status

FROM key_audit;


-- ============================================================
-- 2. ADDITIONAL UNIQUE KEY VALIDATION
-- ============================================================

WITH unique_key_audit AS (

    SELECT
        'category_translation' AS table_name,
        'product_category_name_english' AS column_name,
        COUNT(*) AS total_rows,
        COUNT(DISTINCT product_category_name_english)
            AS unique_values,
        COUNT(*) - COUNT(product_category_name_english)
            AS null_values
    FROM category_translation

    UNION ALL

    SELECT
        'orders',
        'customer_id',
        COUNT(*),
        COUNT(DISTINCT customer_id),
        COUNT(*) - COUNT(customer_id)
    FROM orders

)

SELECT
    table_name,
    column_name,
    total_rows,
    unique_values,
    null_values,

    total_rows - unique_values - null_values
        AS duplicate_values,

    CASE
        WHEN total_rows = unique_values
            AND null_values = 0
        THEN 'PASS'
        ELSE 'FAIL'
    END AS validation_status

FROM unique_key_audit;


-- ============================================================
-- 3. FOREIGN KEY AND REFERENTIAL INTEGRITY
-- ============================================================
-- Expected relationships: 10
-- Mandatory relationships: 7
-- Optional relationships: 3
-- Expected orphan references: 0
-- Expected optional NULL references: 895
-- ============================================================

WITH fk_audit AS (

    -- 1. Orders -> Customers

    SELECT
        'orders.customer_id' AS child_key,
        'customers.customer_id' AS parent_key,
        'Mandatory' AS relationship_type,

        COUNT(*) AS total_rows,

        COUNT(c.customer_id) AS matched_rows,

        COUNT(*) - COUNT(o.customer_id)
            AS null_references,

        0 AS expected_null_references

    FROM orders AS o

    LEFT JOIN customers AS c
        ON o.customer_id = c.customer_id


    UNION ALL


    -- 2. Order Items -> Orders

    SELECT
        'order_items.order_id',
        'orders.order_id',
        'Mandatory',

        COUNT(*),
        COUNT(o.order_id),
        COUNT(*) - COUNT(oi.order_id),
        0

    FROM order_items AS oi

    LEFT JOIN orders AS o
        ON oi.order_id = o.order_id


    UNION ALL


    -- 3. Order Items -> Products

    SELECT
        'order_items.product_id',
        'products.product_id',
        'Mandatory',

        COUNT(*),
        COUNT(p.product_id),
        COUNT(*) - COUNT(oi.product_id),
        0

    FROM order_items AS oi

    LEFT JOIN products AS p
        ON oi.product_id = p.product_id


    UNION ALL


    -- 4. Order Items -> Sellers

    SELECT
        'order_items.seller_id',
        'sellers.seller_id',
        'Mandatory',

        COUNT(*),
        COUNT(s.seller_id),
        COUNT(*) - COUNT(oi.seller_id),
        0

    FROM order_items AS oi

    LEFT JOIN sellers AS s
        ON oi.seller_id = s.seller_id


    UNION ALL


    -- 5. Payments -> Orders

    SELECT
        'payments.order_id',
        'orders.order_id',
        'Mandatory',

        COUNT(*),
        COUNT(o.order_id),
        COUNT(*) - COUNT(p.order_id),
        0

    FROM payments AS p

    LEFT JOIN orders AS o
        ON p.order_id = o.order_id


    UNION ALL


    -- 6. Reviews -> Orders

    SELECT
        'reviews.order_id',
        'orders.order_id',
        'Mandatory',

        COUNT(*),
        COUNT(o.order_id),
        COUNT(*) - COUNT(r.order_id),
        0

    FROM reviews AS r

    LEFT JOIN orders AS o
        ON r.order_id = o.order_id


    UNION ALL


    -- 7. Products -> Category Translation

    SELECT
        'products.product_category_name',
        'category_translation.product_category_name',
        'Optional',

        COUNT(*),
        COUNT(ct.product_category_name),
        COUNT(*) - COUNT(p.product_category_name),
        610

    FROM products AS p

    LEFT JOIN category_translation AS ct
        ON p.product_category_name =
            ct.product_category_name


    UNION ALL


    -- 8. Customers -> Geolocation ZIP Lookup

    SELECT
        'customers.geolocation_zip_prefix_standardized',
        'geolocation_zip_lookup.geolocation_zip_prefix_standardized',
        'Optional',

        COUNT(*),
        COUNT(g.geolocation_zip_prefix_standardized),

        COUNT(*) -
            COUNT(c.geolocation_zip_prefix_standardized),

        278

    FROM customers AS c

    LEFT JOIN geolocation_zip_lookup AS g
        ON c.geolocation_zip_prefix_standardized =
            g.geolocation_zip_prefix_standardized


    UNION ALL


    -- 9. Sellers -> Geolocation ZIP Lookup

    SELECT
        'sellers.geolocation_zip_prefix_standardized',
        'geolocation_zip_lookup.geolocation_zip_prefix_standardized',
        'Optional',

        COUNT(*),
        COUNT(g.geolocation_zip_prefix_standardized),

        COUNT(*) -
            COUNT(s.geolocation_zip_prefix_standardized),

        7

    FROM sellers AS s

    LEFT JOIN geolocation_zip_lookup AS g
        ON s.geolocation_zip_prefix_standardized =
            g.geolocation_zip_prefix_standardized


    UNION ALL


    -- 10. Geolocation -> Geolocation ZIP Lookup

    SELECT
        'geolocation.geolocation_zip_prefix_standardized',
        'geolocation_zip_lookup.geolocation_zip_prefix_standardized',
        'Mandatory',

        COUNT(*),
        COUNT(gl.geolocation_zip_prefix_standardized),

        COUNT(*) -
            COUNT(g.geolocation_zip_prefix_standardized),

        0

    FROM geolocation AS g

    LEFT JOIN geolocation_zip_lookup AS gl
        ON g.geolocation_zip_prefix_standardized =
            gl.geolocation_zip_prefix_standardized

)

SELECT
    child_key,
    parent_key,
    relationship_type,
    total_rows,
    matched_rows,
    null_references,
    expected_null_references,

    total_rows - matched_rows - null_references
        AS orphan_references,

    CASE

        WHEN total_rows =
            matched_rows + null_references

            AND null_references =
                expected_null_references

        THEN 'PASS'

        ELSE 'FAIL'

    END AS validation_status

FROM fk_audit;


-- ============================================================
-- 4. CUSTOMER-ORDER CARDINALITY VALIDATION
-- ============================================================

SELECT
    COUNT(*) AS total_customers,

    COUNT(o.order_id) AS matched_customers,

    COUNT(*) - COUNT(o.order_id)
        AS customers_without_orders,

    CASE
        WHEN COUNT(*) = COUNT(o.order_id)
        THEN 'PASS'
        ELSE 'FAIL'
    END AS validation_status

FROM customers AS c

LEFT JOIN orders AS o
    ON c.customer_id = o.customer_id;


-- ============================================================
-- 5. MISSING-VALUE AND NULLABILITY VALIDATION
-- ============================================================
-- Expected database columns: 195
-- Expected nullable columns: 52
-- Expected non-nullable columns: 143
-- Expected total NULL values: 158950
-- ============================================================


-- Preserve the original session configuration

SET @original_group_concat_max_len =
    @@session.group_concat_max_len;


-- Allow sufficiently long generated SQL statements

SET SESSION group_concat_max_len = 1000000;


-- Dynamically generate NULL-count queries

SELECT
    GROUP_CONCAT(

        CONCAT(

            'SELECT ',

            QUOTE(c.TABLE_NAME),
            ' AS table_name, ',

            QUOTE(c.COLUMN_NAME),
            ' AS column_name, ',

            QUOTE(c.IS_NULLABLE),
            ' AS is_nullable, ',

            'COUNT(*) - COUNT(`',
            REPLACE(c.COLUMN_NAME, '`', '``'),
            '`) AS missing_values ',

            'FROM `',
            REPLACE(c.TABLE_NAME, '`', '``'),
            '`'

        )

        ORDER BY
            c.TABLE_NAME,
            c.ORDINAL_POSITION

        SEPARATOR ' UNION ALL '

    )

INTO @null_audit_sql

FROM information_schema.COLUMNS AS c

INNER JOIN information_schema.TABLES AS t

    ON c.TABLE_SCHEMA = t.TABLE_SCHEMA
    AND c.TABLE_NAME = t.TABLE_NAME

WHERE c.TABLE_SCHEMA = DATABASE()

    AND t.TABLE_TYPE = 'BASE TABLE';


-- Prepare dynamically generated SQL

PREPARE null_audit_statement
FROM @null_audit_sql;


-- Execute the missing-value audit

EXECUTE null_audit_statement;


-- Release the prepared statement

DEALLOCATE PREPARE null_audit_statement;


-- Restore the original session configuration

SET SESSION group_concat_max_len =
    @original_group_concat_max_len;


-- ============================================================
-- 6. GEOGRAPHICAL ENRICHMENT INTEGRITY
-- ============================================================

WITH geographical_entities AS (

    SELECT
        'customers' AS entity_name,
        customer_id AS entity_id,
        customer_zip_prefix_standardized AS original_zip,
        geolocation_zip_prefix_standardized,
        reference_state,
        reference_city,
        reference_latitude,
        reference_longitude,
        state_confidence_percentage,
        city_confidence_percentage,
        reference_coordinate_count,
        coordinate_support_percentage,
        flag_zip_state_conflict,
        flag_zip_city_ambiguity,
        flag_no_reference_coordinates,
        has_geographical_quality_issue,
        is_valid_distance_analysis,
        geo_merge_status,
        flag_unmatched_zip

    FROM customers

    UNION ALL

    SELECT
        'sellers',
        seller_id,
        seller_zip_prefix_standardized,
        geolocation_zip_prefix_standardized,
        reference_state,
        reference_city,
        reference_latitude,
        reference_longitude,
        state_confidence_percentage,
        city_confidence_percentage,
        reference_coordinate_count,
        coordinate_support_percentage,
        flag_zip_state_conflict,
        flag_zip_city_ambiguity,
        flag_no_reference_coordinates,
        has_geographical_quality_issue,
        is_valid_distance_analysis,
        geo_merge_status,
        flag_unmatched_zip

    FROM sellers

),

enrichment_audit AS (

    SELECT
        e.entity_name,
        e.entity_id,

        g.geolocation_zip_prefix_standardized IS NOT NULL
            AS matched_reference,

        (
            e.geolocation_zip_prefix_standardized
                <=> g.geolocation_zip_prefix_standardized

            AND CAST(e.reference_state AS BINARY)
                <=> CAST(g.reference_state AS BINARY)

            AND CAST(e.reference_city AS BINARY)
                <=> CAST(g.reference_city AS BINARY)

            AND e.reference_latitude
                <=> g.reference_latitude

            AND e.reference_longitude
                <=> g.reference_longitude

            AND e.state_confidence_percentage
                <=> g.state_confidence_percentage

            AND e.city_confidence_percentage
                <=> g.city_confidence_percentage

            AND e.reference_coordinate_count
                <=> g.reference_coordinate_count

            AND e.coordinate_support_percentage
                <=> g.coordinate_support_percentage

            AND e.flag_zip_state_conflict
                <=> g.flag_zip_state_conflict

            AND e.flag_zip_city_ambiguity
                <=> g.flag_zip_city_ambiguity

            AND e.flag_no_reference_coordinates
                <=> g.flag_no_reference_coordinates

            AND e.has_geographical_quality_issue
                <=> g.has_geographical_quality_issue

            AND e.is_valid_distance_analysis
                <=> g.is_valid_distance_analysis

        ) AS attributes_match,

        (
            e.geo_merge_status =
                CASE
                    WHEN g.geolocation_zip_prefix_standardized
                        IS NULL
                    THEN 'left_only'
                    ELSE 'both'
                END

            AND e.flag_unmatched_zip =
                (
                    g.geolocation_zip_prefix_standardized
                        IS NULL
                )

        ) AS merge_status_match

    FROM geographical_entities AS e

    LEFT JOIN geolocation_zip_lookup AS g
        ON e.original_zip =
            g.geolocation_zip_prefix_standardized

)

SELECT
    entity_name,
    COUNT(*) AS total_records,

    SUM(matched_reference)
        AS matched_references,

    SUM(NOT matched_reference)
        AS unmatched_references,

    SUM(NOT attributes_match)
        AS attribute_mismatches,

    SUM(NOT merge_status_match)
        AS merge_status_mismatches,

    CASE
        WHEN SUM(NOT attributes_match) = 0
            AND SUM(NOT merge_status_match) = 0
        THEN 'PASS'
        ELSE 'FAIL'
    END AS validation_status

FROM enrichment_audit

GROUP BY entity_name;


-- ============================================================
-- 7. GEOGRAPHICAL LOOKUP OBSERVATION RECONCILIATION
-- ============================================================

WITH detailed_observations AS (

    SELECT
        geolocation_zip_prefix_standardized,

        COUNT(*) AS total_observations,

        SUM(is_valid_coordinate_analysis)
            AS valid_observations,

        SUM(flag_suspicious_coordinates)
            AS suspicious_observations

    FROM geolocation

    GROUP BY geolocation_zip_prefix_standardized

),

observation_audit AS (

    SELECT
        g.geolocation_zip_prefix_standardized,

        d.total_observations,
        d.valid_observations,
        d.suspicious_observations,

        (
            g.total_observations
                <=> d.total_observations

            AND g.valid_observations
                <=> d.valid_observations

            AND g.suspicious_observations
                <=> d.suspicious_observations

        ) AS observations_match

    FROM geolocation_zip_lookup AS g

    LEFT JOIN detailed_observations AS d

        ON g.geolocation_zip_prefix_standardized =
            d.geolocation_zip_prefix_standardized

)

SELECT
    COUNT(*) AS zip_references,

    SUM(total_observations)
        AS total_observations,

    SUM(valid_observations)
        AS valid_observations,

    SUM(suspicious_observations)
        AS suspicious_observations,

    SUM(NOT observations_match)
        AS reference_mismatches,

    CASE
        WHEN SUM(NOT observations_match) = 0
        THEN 'PASS'
        ELSE 'FAIL'
    END AS validation_status

FROM observation_audit;


-- ============================================================
-- 8. CATEGORY TRANSLATION PROVENANCE
-- ============================================================

SELECT
    translation_source,
    COUNT(*) AS category_count

FROM category_translation

GROUP BY translation_source;


-- Verify manually supplemented translations

SELECT
    product_category_name,
    product_category_name_english,
    translation_source

FROM category_translation

WHERE translation_source = 'manual_supplement'

ORDER BY product_category_name;


-- ============================================================
-- 9. PRODUCT CATEGORY ENRICHMENT INTEGRITY
-- ============================================================

WITH category_audit AS (

    SELECT
        p.product_id,
        p.product_category_name,
        p.product_category_name_english,
        p.translation_source,
        p.flag_supplemental_translation,
        p.is_valid_english_category_analysis,

        ct.product_category_name
            AS reference_category,

        (
            CAST(p.product_category_name_english AS BINARY)
                <=>
            CAST(ct.product_category_name_english AS BINARY)

            AND p.translation_source
                <=> ct.translation_source

        ) AS attributes_match,

        (
            p.category_merge_status =
                CASE
                    WHEN ct.product_category_name IS NULL
                    THEN 'left_only'
                    ELSE 'both'
                END

        ) AS merge_status_match,

        (
            p.flag_supplemental_translation =
                CASE
                    WHEN ct.translation_source =
                        'manual_supplement'
                    THEN 1
                    ELSE 0
                END

        ) AS supplemental_flag_match

    FROM products AS p

    LEFT JOIN category_translation AS ct

        ON p.product_category_name =
            ct.product_category_name

)

SELECT
    COUNT(*) AS total_products,

    COUNT(
        CASE
            WHEN translation_source = 'olist_original'
            THEN 1
        END
    ) AS original_translations,

    COUNT(
        CASE
            WHEN translation_source = 'manual_supplement'
            THEN 1
        END
    ) AS supplemental_translations,

    COUNT(
        CASE
            WHEN product_category_name IS NULL
            THEN 1
        END
    ) AS missing_categories,

    COUNT(
        CASE
            WHEN product_category_name IS NOT NULL
                AND NULLIF(
                    TRIM(product_category_name_english), ''
                ) IS NULL
            THEN 1
        END
    ) AS untranslated_categories,

    SUM(is_valid_english_category_analysis)
        AS english_analysis_eligible,

    SUM(NOT attributes_match)
        AS attribute_mismatches,

    SUM(NOT merge_status_match)
        AS merge_status_mismatches,

    SUM(NOT supplemental_flag_match)
        AS supplemental_flag_mismatches,

    CASE
        WHEN SUM(NOT attributes_match) = 0

            AND SUM(NOT merge_status_match) = 0

            AND SUM(NOT supplemental_flag_match) = 0

        THEN 'PASS'
        ELSE 'FAIL'
    END AS validation_status

FROM category_audit;


-- ============================================================
-- 10. ORDER QUALITY AND ANALYTICAL ELIGIBILITY
-- ============================================================

WITH order_quality_audit AS (

    SELECT
        orders.*,

        COALESCE(
            order_approved_at < order_purchase_timestamp,
            0
        ) AS expected_approval_anomaly,

        COALESCE(
            order_delivered_carrier_date < order_approved_at,
            0
        ) AS expected_carrier_anomaly,

        COALESCE(
            order_delivered_customer_date
                < order_delivered_carrier_date,
            0
        ) AS expected_delivery_carrier_anomaly,

        COALESCE(
            order_delivered_customer_date
                < order_purchase_timestamp,
            0
        ) AS expected_delivery_purchase_anomaly,

        (
            order_approved_at IS NULL
            OR order_delivered_carrier_date IS NULL
            OR order_delivered_customer_date IS NULL
        ) AS expected_missing_timestamp

    FROM orders

)

SELECT
    COUNT(*) AS total_orders,

    SUM(order_status = 'delivered')
        AS delivered_orders,

    SUM(has_temporal_anomaly)
        AS temporal_anomaly_orders,

    SUM(has_missing_timestamp)
        AS missing_timestamp_orders,

    SUM(has_unexpected_missing_timestamp)
        AS unexpected_missing_orders,

    SUM(is_valid_approval_duration)
        AS approval_eligible,

    SUM(is_valid_shipping_duration)
        AS shipping_eligible,

    SUM(is_valid_transit_duration)
        AS transit_eligible,

    SUM(is_valid_delivery_duration)
        AS delivery_eligible,

    SUM(is_valid_on_time_analysis)
        AS on_time_eligible,

    SUM(

        flag_approval_before_purchase
            <> expected_approval_anomaly

        OR flag_carrier_before_approval
            <> expected_carrier_anomaly

        OR flag_delivery_before_carrier
            <> expected_delivery_carrier_anomaly

        OR flag_delivery_before_purchase
            <> expected_delivery_purchase_anomaly

        OR has_temporal_anomaly <> (
            expected_approval_anomaly
            OR expected_carrier_anomaly
            OR expected_delivery_carrier_anomaly
            OR expected_delivery_purchase_anomaly
        )

        OR flag_missing_approval
            <> (order_approved_at IS NULL)

        OR flag_missing_carrier
            <> (order_delivered_carrier_date IS NULL)

        OR flag_missing_delivery
            <> (order_delivered_customer_date IS NULL)

        OR has_missing_timestamp
            <> expected_missing_timestamp

        OR flag_delivered_missing_approval <> (
            order_status = 'delivered'
            AND order_approved_at IS NULL
        )

        OR flag_delivered_missing_carrier <> (
            order_status = 'delivered'
            AND order_delivered_carrier_date IS NULL
        )

        OR flag_delivered_missing_delivery <> (
            order_status = 'delivered'
            AND order_delivered_customer_date IS NULL
        )

        OR has_unexpected_missing_timestamp <> (
            order_status = 'delivered'
            AND expected_missing_timestamp
        )

    ) AS quality_flag_mismatches,

    SUM(
        is_valid_on_time_analysis = 1
        AND (
            order_status <> 'delivered'
            OR order_delivered_customer_date IS NULL
            OR order_estimated_delivery_date IS NULL
        )
    ) AS invalid_on_time_eligibility

FROM order_quality_audit;


-- ============================================================
-- 11. FINANCIAL QUALITY FLAG VALIDATION
-- ============================================================

-- 11.1 Order item quality

SELECT
    COUNT(*) AS total_order_items,

    SUM(flag_zero_freight)
        AS zero_freight_records,

    SUM(
        flag_zero_freight <> (freight_value = 0)
    ) AS flag_mismatches

FROM order_items;


-- 11.2 Payment quality

SELECT
    COUNT(*) AS total_payments,

    SUM(flag_zero_payment)
        AS zero_payment_records,

    SUM(flag_zero_installments)
        AS zero_installment_records,

    SUM(flag_undefined_payment_type)
        AS undefined_payment_records,

    SUM(has_payment_quality_issue)
        AS payment_quality_issues,

    SUM(

        flag_zero_payment <> (payment_value = 0)

        OR flag_zero_installments
            <> (payment_installments = 0)

        OR flag_undefined_payment_type
            <> (payment_type = 'not_defined')

        OR has_payment_quality_issue <> (
            payment_value = 0
            OR payment_installments = 0
            OR payment_type = 'not_defined'
        )

    ) AS quality_flag_mismatches

FROM payments;


-- ============================================================
-- 12. REVIEW QUALITY FLAG VALIDATION
-- ============================================================

WITH review_quality_audit AS (

    SELECT
        reviews.*,

        COALESCE(
            REGEXP_LIKE(
                review_comment_title,
                '[^[:space:]]'
            ),
            0
        ) AS expected_has_title,

        COALESCE(
            REGEXP_LIKE(
                review_comment_message,
                '[^[:space:]]'
            ),
            0
        ) AS expected_has_message,

        COUNT(*) OVER (
            PARTITION BY review_id
        ) AS review_id_frequency

    FROM reviews

)

SELECT
    COUNT(*) AS total_reviews,

    COUNT(DISTINCT review_id)
        AS distinct_review_ids,

    SUM(has_review_title)
        AS reviews_with_title,

    SUM(has_review_message)
        AS reviews_with_message,

    SUM(has_written_feedback)
        AS written_feedback_records,

    SUM(flag_repeated_review_id)
        AS repeated_review_records,

    SUM(

        has_review_title <> expected_has_title

        OR has_review_message <> expected_has_message

        OR has_written_feedback <> (
            expected_has_title
            OR expected_has_message
        )

        OR flag_repeated_review_id
            <> (review_id_frequency > 1)

    ) AS quality_flag_mismatches

FROM review_quality_audit;


-- ============================================================
-- 13. PRODUCT QUALITY AND ANALYTICAL ELIGIBILITY
-- ============================================================

WITH product_quality_audit AS (

    SELECT
        products.*,

        product_category_name IS NULL
            AS expected_missing_category,

        (
            product_name_length IS NULL
            OR product_description_length IS NULL
            OR product_photos_qty IS NULL
        ) AS expected_missing_metadata,

        (
            product_weight_g IS NULL
            OR product_length_cm IS NULL
            OR product_height_cm IS NULL
            OR product_width_cm IS NULL
        ) AS expected_missing_physical,

        COALESCE(product_weight_g = 0, 0)
            AS expected_zero_weight

    FROM products

)

SELECT
    COUNT(*) AS total_products,

    SUM(flag_missing_category)
        AS missing_categories,

    SUM(has_missing_product_information)
        AS incomplete_products,

    SUM(flag_zero_weight)
        AS zero_weight_products,

    SUM(has_physical_measurement_issue)
        AS physical_measurement_issues,

    SUM(is_valid_category_analysis)
        AS category_eligible,

    SUM(is_valid_metadata_analysis)
        AS metadata_eligible,

    SUM(is_valid_weight_analysis)
        AS weight_eligible,

    SUM(is_valid_dimension_analysis)
        AS dimension_eligible,

    SUM(is_valid_physical_analysis)
        AS physical_eligible,

    SUM(is_valid_english_category_analysis)
        AS english_category_eligible,

    SUM(

        flag_missing_category
            <> expected_missing_category

        OR flag_missing_metadata
            <> expected_missing_metadata

        OR flag_missing_physical_attributes
            <> expected_missing_physical

        OR flag_zero_weight
            <> expected_zero_weight

        OR has_missing_product_information <> (
            expected_missing_category
            OR expected_missing_metadata
            OR expected_missing_physical
        )

        OR has_physical_measurement_issue <> (
            expected_missing_physical
            OR expected_zero_weight
        )

    ) AS quality_flag_mismatches,

    SUM(

        is_valid_category_analysis
            <> (NOT expected_missing_category)

        OR is_valid_metadata_analysis
            <> (NOT expected_missing_metadata)

        OR is_valid_physical_analysis <> (
            is_valid_weight_analysis
            AND is_valid_dimension_analysis
        )

        OR is_valid_english_category_analysis <> (
            product_category_name IS NOT NULL
            AND COALESCE(
                REGEXP_LIKE(
                    product_category_name_english,
                    '[^[:space:]]'
                ),
                0
            )
        )

        OR flag_untranslated_category <> (
            product_category_name IS NOT NULL
            AND NOT COALESCE(
                REGEXP_LIKE(
                    product_category_name_english,
                    '[^[:space:]]'
                ),
                0
            )
        )

    ) AS eligibility_flag_mismatches

FROM product_quality_audit;


-- ============================================================
-- 14. GEOGRAPHICAL ANALYTICAL ELIGIBILITY
-- ============================================================

WITH geographical_eligibility AS (

    SELECT
        'customers' AS entity_name,

        has_customer_geographical_issue AS quality_issue,

        is_valid_customer_state_analysis AS state_eligible,
        is_valid_customer_city_analysis AS city_eligible,
        is_valid_customer_map_analysis AS map_eligible,
        is_valid_customer_distance_analysis
            AS distance_eligible,

        reference_latitude,
        reference_longitude,
        flag_zip_state_conflict,
        is_valid_distance_analysis AS reference_eligible

    FROM customers

    UNION ALL

    SELECT
        'sellers',

        has_seller_geographical_issue,

        is_valid_seller_state_analysis,
        is_valid_seller_city_analysis,
        is_valid_seller_map_analysis,
        is_valid_seller_distance_analysis,

        reference_latitude,
        reference_longitude,
        flag_zip_state_conflict,
        is_valid_distance_analysis

    FROM sellers

)

SELECT
    entity_name,

    COUNT(*) AS total_records,

    SUM(quality_issue)
        AS geographical_quality_issues,

    SUM(state_eligible)
        AS state_analysis_eligible,

    SUM(city_eligible)
        AS city_analysis_eligible,

    SUM(map_eligible)
        AS map_analysis_eligible,

    SUM(distance_eligible)
        AS distance_analysis_eligible,

    SUM(

        (city_eligible = 1 AND state_eligible = 0)

        OR (map_eligible = 1 AND city_eligible = 0)

        OR (distance_eligible = 1 AND map_eligible = 0)

        OR map_eligible <> (
            city_eligible = 1
            AND reference_latitude IS NOT NULL
            AND reference_longitude IS NOT NULL
            AND COALESCE(flag_zip_state_conflict, 1) = 0
        )

        OR distance_eligible <> (
            map_eligible = 1
            AND COALESCE(reference_eligible, 0) = 1
        )

    ) AS eligibility_mismatches

FROM geographical_eligibility

GROUP BY entity_name;


-- ============================================================
-- 15. ZIP REFERENCE QUALITY AND DISTANCE ELIGIBILITY
-- ============================================================

WITH zip_quality_audit AS (

    SELECT
        geolocation_zip_lookup.*,

        COALESCE(

            reference_latitude IS NOT NULL

            AND reference_longitude IS NOT NULL

            AND flag_zip_state_conflict = 0

            AND flag_state_tie = 0

            AND flag_city_tie = 0

            AND reference_coordinate_count >= 3

            AND coordinate_support_percentage >= 80

            AND median_distance_km <= 2

            AND p95_distance_km <= 10

            AND max_distance_km <= 25,

            0

        ) AS expected_distance_eligibility

    FROM geolocation_zip_lookup

)

SELECT
    COUNT(*) AS total_zip_references,

    SUM(flag_zip_state_conflict)
        AS state_conflicts,

    SUM(flag_zip_city_ambiguity)
        AS city_ambiguities,

    SUM(flag_city_tie)
        AS city_ties,

    SUM(flag_no_reference_coordinates)
        AS missing_coordinate_references,

    SUM(has_geographical_quality_issue)
        AS geographical_quality_issues,

    SUM(is_valid_distance_analysis)
        AS distance_eligible_references,

    COUNT(*) - SUM(is_valid_distance_analysis)
        AS distance_ineligible_references,

    SUM(
        is_valid_distance_analysis
            <> expected_distance_eligibility
    ) AS eligibility_mismatches

FROM zip_quality_audit;



-- ============================================================
-- 16. ORDER-LEVEL FINANCIAL RECONCILIATION
-- ============================================================
-- Currency: BRL
-- Reconciliation tolerance: 0.01
-- Aggregate independently to prevent join fanout
-- ============================================================

WITH item_totals AS (

    SELECT
        order_id,

        COUNT(*) AS item_count,

        SUM(price) AS total_item_price,

        SUM(freight_value) AS total_freight,

        SUM(price + freight_value)
            AS total_order_charge

    FROM order_items

    GROUP BY order_id

),

payment_totals AS (

    SELECT
        order_id,

        COUNT(*) AS payment_count,

        SUM(payment_value) AS total_payment

    FROM payments

    GROUP BY order_id

),

order_financials AS (

    SELECT
        o.order_id,
        o.order_status,

        i.item_count,
        p.payment_count,

        i.total_item_price,
        i.total_freight,
        i.total_order_charge,

        p.total_payment,

        ROUND(
            p.total_payment - i.total_order_charge,
            2
        ) AS financial_difference

    FROM orders AS o

    LEFT JOIN item_totals AS i
        ON o.order_id = i.order_id

    LEFT JOIN payment_totals AS p
        ON o.order_id = p.order_id

),

reconciliation AS (

    SELECT
        order_financials.*,

        CASE

            WHEN item_count IS NULL
                OR payment_count IS NULL

            THEN 'insufficient_data'

            WHEN ABS(financial_difference) > 0.01

            THEN 'discrepancy'

            ELSE 'reconciled'

        END AS reconciliation_status

    FROM order_financials

)

SELECT

    COALESCE(order_status, 'ALL ORDERS')
        AS order_status,

    COUNT(*) AS total_orders,

    SUM(item_count IS NULL)
        AS missing_item_records,

    SUM(payment_count IS NULL)
        AS missing_payment_records,

    SUM(
        item_count IS NOT NULL
        AND payment_count IS NOT NULL
    ) AS comparable_orders,

    SUM(reconciliation_status = 'discrepancy')
        AS financial_discrepancies,

    SUM(reconciliation_status = 'reconciled')
        AS reconciled_orders,

    SUM(reconciliation_status = 'insufficient_data')
        AS insufficient_data_orders,

    ROUND(

        100.0 *
        SUM(reconciliation_status = 'reconciled')

        / NULLIF(

            SUM(
                item_count IS NOT NULL
                AND payment_count IS NOT NULL
            ),

            0
        ),

        4

    ) AS reconciliation_rate_pct

FROM reconciliation

GROUP BY order_status WITH ROLLUP;


-- ============================================================
-- 17. CONSOLIDATED DATABASE HEALTH CHECK
-- ============================================================
-- Purpose: Verify baseline row counts and monetary totals.
-- ============================================================

WITH health_audit AS (

    -- Record count reconciliation

    SELECT
        'category_translation' AS validation_check,
        73 AS expected_value,
        COUNT(*) AS actual_value
    FROM category_translation

    UNION ALL

    SELECT
        'geolocation_zip_lookup',
        19015,
        COUNT(*)
    FROM geolocation_zip_lookup

    UNION ALL

    SELECT
        'customers',
        99441,
        COUNT(*)
    FROM customers

    UNION ALL

    SELECT
        'sellers',
        3095,
        COUNT(*)
    FROM sellers

    UNION ALL

    SELECT
        'products',
        32951,
        COUNT(*)
    FROM products

    UNION ALL

    SELECT
        'geolocation',
        738332,
        COUNT(*)
    FROM geolocation

    UNION ALL

    SELECT
        'orders',
        99441,
        COUNT(*)
    FROM orders

    UNION ALL

    SELECT
        'order_items',
        112650,
        COUNT(*)
    FROM order_items

    UNION ALL

    SELECT
        'payments',
        103886,
        COUNT(*)
    FROM payments

    UNION ALL

    SELECT
        'reviews',
        99224,
        COUNT(*)
    FROM reviews

    UNION ALL

    -- Monetary reconciliation

    SELECT
        'order_items.price',
        13591643.70,
        SUM(price)
    FROM order_items

    UNION ALL

    SELECT
        'order_items.freight_value',
        2251909.54,
        SUM(freight_value)
    FROM order_items

    UNION ALL

    SELECT
        'payments.payment_value',
        16008872.12,
        SUM(payment_value)
    FROM payments

)

SELECT
    validation_check,

    expected_value,

    actual_value,

    actual_value - expected_value AS difference,

    CASE
        WHEN actual_value = expected_value
        THEN 'PASS'
        ELSE 'FAIL'
    END AS validation_status

FROM health_audit;

