-- ============================================================
-- E-COMMERCE SALES ANALYTICS PLATFORM
-- MODULE 02: SALES AND GROWTH ANALYTICS
-- ============================================================

USE ecommerce_analytics;

-- 1. Monthly sales and order performance

WITH RECURSIVE

date_bounds AS (

    SELECT
        CAST(
            DATE_FORMAT(
                MIN(order_purchase_timestamp),
                '%Y-%m-01'
            ) AS DATE
        ) AS first_month,

        CAST(
            DATE_FORMAT(
                MAX(order_purchase_timestamp),
                '%Y-%m-01'
            ) AS DATE
        ) AS last_month

    FROM orders

),

calendar_months AS (

    SELECT first_month AS month_start
    FROM date_bounds

    UNION ALL

    SELECT
        DATE_ADD(
            cm.month_start,
            INTERVAL 1 MONTH
        )

    FROM calendar_months AS cm
    CROSS JOIN date_bounds AS db

    WHERE cm.month_start < db.last_month

),

monthly_sales AS (

    SELECT
        CAST(
            DATE_FORMAT(purchase_date, '%Y-%m-01')
            AS DATE
        ) AS month_start,

        COUNT(*) AS total_orders,

        SUM(
            CASE
                WHEN order_status = 'delivered'
                THEN 1 ELSE 0
            END
        ) AS delivered_orders,

        COUNT(
            DISTINCT CASE
                WHEN order_status = 'delivered'
                THEN customer_unique_id
            END
        ) AS purchasing_customers,

        SUM(
            CASE
                WHEN order_status = 'delivered'
                THEN item_count ELSE 0
            END
        ) AS total_items,

        SUM(
            CASE
                WHEN order_status = 'delivered'
                THEN total_item_price ELSE 0
            END
        ) AS merchandise_value_brl,

        SUM(
            CASE
                WHEN order_status = 'delivered'
                THEN total_freight ELSE 0
            END
        ) AS freight_value_brl

    FROM vw_order_financials

    GROUP BY month_start

)

SELECT
    cm.month_start,

    COALESCE(ms.total_orders, 0)
        AS total_orders,

    COALESCE(ms.delivered_orders, 0)
        AS delivered_orders,

    COALESCE(ms.purchasing_customers, 0)
        AS purchasing_customers,

    COALESCE(ms.total_items, 0)
        AS total_items,

    COALESCE(ms.merchandise_value_brl, 0)
        AS merchandise_value_brl,

    COALESCE(ms.freight_value_brl, 0)
        AS freight_value_brl,

    ROUND(
        ms.merchandise_value_brl
        / NULLIF(ms.delivered_orders, 0),
        2
    ) AS average_order_value_brl

FROM calendar_months AS cm

LEFT JOIN monthly_sales AS ms
    ON cm.month_start = ms.month_start

ORDER BY cm.month_start;

-- 2. Monthly growth and cumulative merchandise value

WITH RECURSIVE

date_bounds AS (

    SELECT
        CAST(
            DATE_FORMAT(
                MIN(order_purchase_timestamp),
                '%Y-%m-01'
            ) AS DATE
        ) AS first_month,

        CAST(
            DATE_FORMAT(
                MAX(order_purchase_timestamp),
                '%Y-%m-01'
            ) AS DATE
        ) AS last_month

    FROM orders

),

calendar_months AS (

    SELECT first_month AS month_start
    FROM date_bounds

    UNION ALL

    SELECT DATE_ADD(
        cm.month_start,
        INTERVAL 1 MONTH
    )

    FROM calendar_months AS cm
    CROSS JOIN date_bounds AS db

    WHERE cm.month_start < db.last_month

),

monthly_sales AS (

    SELECT
        CAST(
            DATE_FORMAT(purchase_date, '%Y-%m-01')
            AS DATE
        ) AS month_start,

        SUM(total_item_price)
            AS merchandise_value_brl

    FROM vw_order_financials

    WHERE order_status = 'delivered'

    GROUP BY month_start

),

monthly_series AS (

    SELECT
        cm.month_start,

        COALESCE(ms.merchandise_value_brl, 0)
            AS merchandise_value_brl

    FROM calendar_months AS cm

    LEFT JOIN monthly_sales AS ms
        ON cm.month_start = ms.month_start

),

growth_metrics AS (

    SELECT
        month_start,
        merchandise_value_brl,

        LAG(merchandise_value_brl)
            OVER (ORDER BY month_start)
            AS previous_month_value,

        SUM(merchandise_value_brl)
            OVER (
                ORDER BY month_start
                ROWS BETWEEN UNBOUNDED PRECEDING
                AND CURRENT ROW
            ) AS cumulative_value_brl

    FROM monthly_series

)

SELECT
    month_start,
    merchandise_value_brl,
    previous_month_value,

    merchandise_value_brl - previous_month_value
        AS monthly_change_brl,

    ROUND(
        100.0 *
        (merchandise_value_brl - previous_month_value)
        / NULLIF(previous_month_value, 0),
        2
    ) AS mom_growth_pct,

    cumulative_value_brl

FROM growth_metrics

ORDER BY month_start;