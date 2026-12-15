
-- ============================================================
-- E-COMMERCE SALES ANALYTICS PLATFORM
-- ANALYTICAL SQL VIEWS
-- ============================================================

USE ecommerce_analytics;


-- ============================================================
-- 1. ORDER-LEVEL FINANCIAL VIEW
-- ============================================================

CREATE SQL SECURITY INVOKER VIEW vw_order_financials AS

WITH item_totals AS (

    SELECT
        order_id,
        COUNT(*) AS item_count,
        SUM(price) AS total_item_price,
        SUM(freight_value) AS total_freight,
        SUM(price + freight_value) AS total_order_charge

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

)

SELECT
    o.order_id,
    o.customer_id,
    c.customer_unique_id,
    c.customer_state,

    o.order_status,
    o.order_purchase_timestamp,

    DATE(o.order_purchase_timestamp) AS purchase_date,

    YEAR(o.order_purchase_timestamp) AS purchase_year,

    MONTH(o.order_purchase_timestamp) AS purchase_month,

    i.item_count,
    i.total_item_price,
    i.total_freight,
    i.total_order_charge,

    p.payment_count,
    p.total_payment,

    p.total_payment - i.total_order_charge
        AS financial_difference,

    CASE
        WHEN i.order_id IS NULL OR p.order_id IS NULL
        THEN 'insufficient_data'

        WHEN ABS(
            p.total_payment - i.total_order_charge
        ) > 0.01
        THEN 'discrepancy'

        ELSE 'reconciled'
    END AS reconciliation_status

FROM orders AS o

INNER JOIN customers AS c
    ON o.customer_id = c.customer_id

LEFT JOIN item_totals AS i
    ON o.order_id = i.order_id

LEFT JOIN payment_totals AS p
    ON o.order_id = p.order_id;


-- ============================================================
-- 2. ORDER ITEM ANALYTICAL VIEW
-- ============================================================

CREATE SQL SECURITY INVOKER VIEW vw_order_item_details AS

SELECT
    oi.order_id,
    oi.order_item_id,

    o.order_status,
    o.order_purchase_timestamp,

    DATE(o.order_purchase_timestamp) AS purchase_date,

    oi.product_id,

    p.product_category_name,
    p.product_category_name_english,
    p.translation_source,
    p.is_valid_english_category_analysis,

    oi.seller_id,
    s.seller_state,
    s.seller_city_normalized,

    c.customer_id,
    c.customer_unique_id,
    c.customer_state,
    c.customer_city_normalized,

    oi.price,
    oi.freight_value,

    oi.price + oi.freight_value
        AS total_item_charge,

    oi.flag_zero_freight

FROM order_items AS oi

INNER JOIN orders AS o
    ON oi.order_id = o.order_id

INNER JOIN products AS p
    ON oi.product_id = p.product_id

INNER JOIN sellers AS s
    ON oi.seller_id = s.seller_id

INNER JOIN customers AS c
    ON o.customer_id = c.customer_id;

-- ============================================================
-- 3. ANALYTICAL VIEW VALIDATION
-- ============================================================

SELECT
    COUNT(*) AS total_orders,
    COUNT(DISTINCT order_id) AS unique_orders,
    SUM(total_item_price) AS total_item_price,
    SUM(total_freight) AS total_freight,
    SUM(total_payment) AS total_payment
FROM vw_order_financials;


SELECT
    COUNT(*) AS total_items,
    COUNT(DISTINCT order_id, order_item_id)
        AS unique_items,
    SUM(price) AS total_item_price,
    SUM(freight_value) AS total_freight
FROM vw_order_item_details;


SELECT
    reconciliation_status,
    COUNT(*) AS total_orders
FROM vw_order_financials
GROUP BY reconciliation_status;