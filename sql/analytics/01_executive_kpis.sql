-- ============================================================
-- E-COMMERCE SALES ANALYTICS PLATFORM
-- MODULE 01: EXECUTIVE BUSINESS KPIs
-- ============================================================

USE ecommerce_analytics;

-- 1. Business observation period

SELECT
    MIN(order_purchase_timestamp) AS first_order,
    MAX(order_purchase_timestamp) AS last_order,

    DATEDIFF(
        MAX(order_purchase_timestamp),
        MIN(order_purchase_timestamp)
    ) + 1 AS observation_days,

    COUNT(
        DISTINCT DATE_FORMAT(
            order_purchase_timestamp, '%Y-%m'
        )
    ) AS active_purchase_months

FROM orders;

-- 2. Executive order overview

SELECT
    COUNT(*) AS total_orders,

    COUNT(DISTINCT customer_unique_id)
        AS unique_customers,

    SUM(
        CASE
            WHEN order_status = 'delivered' THEN 1
            ELSE 0
        END
    ) AS delivered_orders,

    SUM(
        CASE
            WHEN order_status = 'canceled' THEN 1
            ELSE 0
        END
    ) AS canceled_orders,

    ROUND(
        100.0 * SUM(
            CASE
                WHEN order_status = 'delivered' THEN 1
                ELSE 0
            END
        ) / COUNT(*), 2
    ) AS delivery_rate_pct,

    ROUND(
        100.0 * SUM(
            CASE
                WHEN order_status = 'canceled' THEN 1
                ELSE 0
            END
        ) / COUNT(*), 2
    ) AS cancellation_rate_pct

FROM vw_order_financials;

-- 3. Commercial performance of delivered orders

SELECT
    COUNT(*) AS delivered_orders,

    COUNT(DISTINCT customer_unique_id)
        AS purchasing_customers,

    COUNT(total_item_price)
        AS orders_with_items,

    SUM(item_count) AS total_items,

    SUM(total_item_price)
        AS merchandise_value_brl,

    SUM(total_freight)
        AS freight_value_brl,

    SUM(total_payment)
        AS recorded_payment_value_brl,

    ROUND(
        SUM(total_item_price)
        / NULLIF(COUNT(total_item_price), 0),
        2
    ) AS average_order_value_brl,

    ROUND(
        SUM(item_count)
        / NULLIF(COUNT(item_count), 0),
        2
    ) AS average_items_per_order

FROM vw_order_financials

WHERE order_status = 'delivered';