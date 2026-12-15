
-- ============================================================
-- E-COMMERCE SALES ANALYTICS PLATFORM
-- DATABASE INDEXING AND QUERY OPTIMIZATION
-- ============================================================

USE ecommerce_analytics;


-- ============================================================
-- 1. EXISTING INDEX INVENTORY
-- ============================================================

SELECT

    TABLE_NAME AS table_name,

    INDEX_NAME AS index_name,

    CASE
        WHEN INDEX_NAME = 'PRIMARY'
        THEN 'PRIMARY'

        WHEN NON_UNIQUE = 0
        THEN 'UNIQUE'

        ELSE 'SECONDARY'
    END AS index_category,

    SEQ_IN_INDEX AS column_position,

    COLUMN_NAME AS column_name,

    INDEX_TYPE AS index_type,

    CARDINALITY AS estimated_cardinality,

    IS_VISIBLE AS is_visible

FROM information_schema.STATISTICS

WHERE TABLE_SCHEMA = 'ecommerce_analytics'

ORDER BY
    TABLE_NAME,
    INDEX_NAME,
    SEQ_IN_INDEX;


-- ============================================================
-- 2. CONSOLIDATED INDEX DEFINITIONS
-- ============================================================

SELECT

    TABLE_NAME AS table_name,

    INDEX_NAME AS index_name,

    CASE
        WHEN INDEX_NAME = 'PRIMARY'
        THEN 'PRIMARY'

        WHEN NON_UNIQUE = 0
        THEN 'UNIQUE'

        ELSE 'SECONDARY'
    END AS index_category,

    GROUP_CONCAT(
        COLUMN_NAME

        ORDER BY SEQ_IN_INDEX

        SEPARATOR ', '
    ) AS indexed_columns,

    COUNT(*) AS column_count,

    INDEX_TYPE AS index_type

FROM information_schema.STATISTICS

WHERE TABLE_SCHEMA = 'ecommerce_analytics'

GROUP BY
    TABLE_NAME,
    INDEX_NAME,
    NON_UNIQUE,
    INDEX_TYPE

ORDER BY
    TABLE_NAME,
    INDEX_NAME;


-- ============================================================
-- 3. TABLE-LEVEL INDEX SUMMARY
-- ============================================================

WITH index_inventory AS (

    SELECT DISTINCT
        TABLE_NAME,
        INDEX_NAME,
        NON_UNIQUE

    FROM information_schema.STATISTICS

    WHERE TABLE_SCHEMA = 'ecommerce_analytics'

)

SELECT

    TABLE_NAME AS table_name,

    COUNT(*) AS total_indexes,

    SUM(INDEX_NAME = 'PRIMARY')
        AS primary_indexes,

    SUM(
        INDEX_NAME <> 'PRIMARY'
        AND NON_UNIQUE = 0
    ) AS additional_unique_indexes,

    SUM(NON_UNIQUE = 1)
        AS non_unique_indexes

FROM index_inventory

GROUP BY TABLE_NAME

ORDER BY TABLE_NAME;


-- ============================================================
-- 4. DATABASE STORAGE BASELINE
-- ============================================================

SELECT

    TABLE_NAME AS table_name,

    TABLE_ROWS AS estimated_rows,

    ROUND(
        DATA_LENGTH / 1024 / 1024,
        2
    ) AS data_size_mib,

    ROUND(
        INDEX_LENGTH / 1024 / 1024,
        2
    ) AS secondary_index_size_mib,

    ROUND(
        (DATA_LENGTH + INDEX_LENGTH)
        / 1024 / 1024,
        2
    ) AS total_size_mib

FROM information_schema.TABLES

WHERE TABLE_SCHEMA = 'ecommerce_analytics'

    AND TABLE_TYPE = 'BASE TABLE'

ORDER BY
    DATA_LENGTH + INDEX_LENGTH DESC;


-- ============================================================
-- 5. CONSOLIDATED DATABASE STORAGE
-- ============================================================

SELECT

    COUNT(*) AS total_tables,

    ROUND(
        SUM(DATA_LENGTH) / 1024 / 1024,
        2
    ) AS total_data_mib,

    ROUND(
        SUM(INDEX_LENGTH) / 1024 / 1024,
        2
    ) AS total_secondary_indexes_mib,

    ROUND(
        SUM(DATA_LENGTH + INDEX_LENGTH)
        / 1024 / 1024,
        2
    ) AS total_database_mib,

    ROUND(
        100.0 * SUM(INDEX_LENGTH)
        / NULLIF(
            SUM(DATA_LENGTH + INDEX_LENGTH),
            0
        ),
        2
    ) AS secondary_index_storage_pct

FROM information_schema.TABLES

WHERE TABLE_SCHEMA = 'ecommerce_analytics'

    AND TABLE_TYPE = 'BASE TABLE';

-- ============================================================
-- 6. EXACT COLUMN SELECTIVITY ANALYSIS
-- ============================================================

WITH column_statistics AS (

    SELECT
        'orders.order_id' AS indexed_attribute,
        COUNT(*) AS total_rows,
        COUNT(DISTINCT order_id) AS distinct_values,
        COUNT(*) - COUNT(order_id) AS null_rows
    FROM orders

    UNION ALL

    SELECT
        'orders.order_status',
        COUNT(*),
        COUNT(DISTINCT order_status),
        COUNT(*) - COUNT(order_status)
    FROM orders

    UNION ALL

    SELECT
        'orders.order_purchase_timestamp',
        COUNT(*),
        COUNT(DISTINCT order_purchase_timestamp),
        COUNT(*) - COUNT(order_purchase_timestamp)
    FROM orders

    UNION ALL

    SELECT
        'order_items.product_id',
        COUNT(*),
        COUNT(DISTINCT product_id),
        COUNT(*) - COUNT(product_id)
    FROM order_items

    UNION ALL

    SELECT
        'order_items.seller_id',
        COUNT(*),
        COUNT(DISTINCT seller_id),
        COUNT(*) - COUNT(seller_id)
    FROM order_items

    UNION ALL

    SELECT
        'products.product_category_name',
        COUNT(*),
        COUNT(DISTINCT product_category_name),
        COUNT(*) - COUNT(product_category_name)
    FROM products

)

SELECT
    indexed_attribute,
    total_rows,
    distinct_values,
    null_rows,

    ROUND(
        distinct_values / NULLIF(total_rows, 0),
        6
    ) AS selectivity_ratio,

    ROUND(
        100.0 * distinct_values
        / NULLIF(total_rows, 0),
        4
    ) AS selectivity_pct

FROM column_statistics

ORDER BY selectivity_ratio DESC;

-- ============================================================
-- 7. QUERY EXECUTION PLAN ANALYSIS
-- ============================================================

-- 7.1 Primary key lookup

SET @sample_order_id = (
    SELECT MIN(order_id)
    FROM orders
);

EXPLAIN FORMAT=TRADITIONAL
SELECT *
FROM orders
WHERE order_id = @sample_order_id;

-- 7.2 Secondary index lookup

SET @sample_product_id = (
    SELECT MIN(product_id)
    FROM order_items
);

EXPLAIN FORMAT=TRADITIONAL
SELECT *
FROM order_items
WHERE product_id = @sample_product_id;

-- 7.3 Date-range filtering

EXPLAIN FORMAT=TRADITIONAL
SELECT
    order_id,
    order_status,
    order_purchase_timestamp
FROM orders
WHERE order_purchase_timestamp >= '2018-01-01'
    AND order_purchase_timestamp < '2018-02-01';

-- 7.4 Rare order status

EXPLAIN FORMAT=TRADITIONAL
SELECT *
FROM orders
WHERE order_status = 'canceled';

-- 7.5 Common order status

EXPLAIN FORMAT=TRADITIONAL
SELECT *
FROM orders
WHERE order_status = 'delivered';

-- 7.6 Combined status and date filtering

EXPLAIN FORMAT=TRADITIONAL
SELECT
    order_id,
    order_status,
    order_purchase_timestamp
FROM orders
WHERE order_status = 'delivered'
    AND order_purchase_timestamp >= '2018-01-01'
    AND order_purchase_timestamp < '2018-02-01';



-- ============================================================
-- 8. BASELINE PERFORMANCE BENCHMARKING
-- ============================================================
-- Method: EXPLAIN ANALYZE
-- Stage: Before analytical index creation
-- ============================================================

USE ecommerce_analytics;


-- 8.1 Primary key lookup

SET @sample_order_id = (
    SELECT MIN(order_id)
    FROM orders
);

EXPLAIN ANALYZE
SELECT *
FROM orders
WHERE order_id = @sample_order_id;


-- 8.2 Secondary index lookup

SET @sample_product_id = (
    SELECT MIN(product_id)
    FROM order_items
);

EXPLAIN ANALYZE
SELECT *
FROM order_items
WHERE product_id = @sample_product_id;


-- 8.3 Date-range filtering

EXPLAIN ANALYZE
SELECT
    order_id,
    order_status,
    order_purchase_timestamp
FROM orders
WHERE order_purchase_timestamp >= '2018-01-01'
    AND order_purchase_timestamp < '2018-02-01';


-- 8.4 Rare order status filtering

EXPLAIN ANALYZE
SELECT *
FROM orders
WHERE order_status = 'canceled';


-- 8.5 Common order status filtering

EXPLAIN ANALYZE
SELECT *
FROM orders
WHERE order_status = 'delivered';


-- 8.6 Combined status and date filtering

EXPLAIN ANALYZE
SELECT
    order_id,
    order_status,
    order_purchase_timestamp
FROM orders
WHERE order_status = 'delivered'
    AND order_purchase_timestamp >= '2018-01-01'
    AND order_purchase_timestamp < '2018-02-01';


-- ============================================================
-- 9. ANALYTICAL WORKLOAD AND INDEX SELECTION
-- ============================================================

-- 9.1 Order status and date-range distribution

SELECT
    order_status,

    COUNT(*) AS total_orders,

    SUM(
        order_purchase_timestamp >= '2018-01-01'
        AND order_purchase_timestamp < '2018-02-01'
    ) AS january_2018_orders,

    ROUND(
        100.0 * COUNT(*) /
        (SELECT COUNT(*) FROM orders),
        4
    ) AS status_distribution_pct

FROM orders

GROUP BY order_status

ORDER BY total_orders DESC;

-- 9.2 Confirm existing Orders indexes

SHOW INDEX FROM orders;

-- ============================================================
-- PROPOSED ANALYTICAL INDEXES
-- ============================================================
-- Index A: idx_orders_purchase_status
-- Columns: order_purchase_timestamp, order_status
-- Target workload: Q3 and Q6
--
-- Index B: idx_orders_status_purchase
-- Columns: order_status, order_purchase_timestamp
-- Target workload: Q4 and Q6
--
-- Retain existing primary and foreign key supporting indexes.
-- Evaluate performance and storage cost after implementation.
-- ============================================================


-- ============================================================
-- 10. COMPOSITE INDEX IMPLEMENTATION
-- ============================================================

USE ecommerce_analytics;


-- 10.1 Date-first analytical index

CREATE INDEX idx_orders_purchase_status

ON orders (
    order_purchase_timestamp,
    order_status
);

-- 10.2 Verify date-first index

SHOW INDEX FROM orders;

-- 10.3 Storage measurement after Index A

SELECT
    COUNT(*) AS total_tables,

    ROUND(
        SUM(DATA_LENGTH) / 1024 / 1024, 2
    ) AS total_data_mib,

    ROUND(
        SUM(INDEX_LENGTH) / 1024 / 1024, 2
    ) AS total_secondary_indexes_mib,

    ROUND(
        SUM(DATA_LENGTH + INDEX_LENGTH)
        / 1024 / 1024, 2
    ) AS total_database_mib

FROM information_schema.TABLES

WHERE TABLE_SCHEMA = 'ecommerce_analytics'
    AND TABLE_TYPE = 'BASE TABLE';

-- ============================================================
-- 11. STATUS-FIRST COMPOSITE INDEX
-- ============================================================

USE ecommerce_analytics;

CREATE INDEX idx_orders_status_purchase

ON orders (
    order_status,
    order_purchase_timestamp
);

-- 11.1 Verify analytical indexes

SHOW INDEX FROM orders;


-- 11.2 Verify total database index count

SELECT
    COUNT(DISTINCT TABLE_NAME, INDEX_NAME)
        AS total_indexes

FROM information_schema.STATISTICS

WHERE TABLE_SCHEMA = 'ecommerce_analytics';

-- 11.3 Rare status lookup

EXPLAIN FORMAT=TRADITIONAL
SELECT *
FROM orders
WHERE order_status = 'canceled';


-- 11.4 Common status lookup

EXPLAIN FORMAT=TRADITIONAL
SELECT *
FROM orders
WHERE order_status = 'delivered';


-- 11.5 Combined status and date

EXPLAIN FORMAT=TRADITIONAL
SELECT
    order_id,
    order_status,
    order_purchase_timestamp
FROM orders
WHERE order_status = 'delivered'
    AND order_purchase_timestamp >= '2018-01-01'
    AND order_purchase_timestamp < '2018-02-01';

-- 12. FINAL PERFORMANCE VERIFICATION

EXPLAIN ANALYZE
SELECT *
FROM orders
IGNORE INDEX (idx_orders_status_purchase)
WHERE order_status = 'delivered';