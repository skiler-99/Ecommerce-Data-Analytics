USE ecommerce_analytics;

-- =========================================================
-- CUSTOMER BEHAVIOR ANALYSIS
-- =========================================================

-- 1. CUSTOMER PURCHASE BEHAVIOR KPIs

WITH customer_activity AS (
    SELECT
        customer_unique_id,
        COUNT(*) AS delivered_orders

    FROM vw_order_financials

    WHERE order_status = 'delivered'
        AND customer_unique_id IS NOT NULL

    GROUP BY customer_unique_id
)

SELECT
    COUNT(*) AS total_purchasing_customers,

    SUM(delivered_orders) AS total_delivered_orders,

    SUM(
        CASE WHEN delivered_orders = 1
            THEN 1 ELSE 0
        END
    ) AS one_time_customers,

    SUM(
        CASE WHEN delivered_orders > 1
            THEN 1 ELSE 0
        END
    ) AS repeat_customers,

    ROUND(
        100.0 * SUM(
            CASE WHEN delivered_orders > 1
                THEN 1 ELSE 0
            END
        ) / NULLIF(COUNT(*), 0),
        2
    ) AS repeat_purchase_rate_pct,

    ROUND(AVG(delivered_orders), 2)
        AS average_orders_per_customer

FROM customer_activity;

-- 2. CUSTOMER PURCHASE FREQUENCY DISTRIBUTION

WITH customer_activity AS (
    SELECT
        customer_unique_id,
        COUNT(*) AS delivered_orders

    FROM vw_order_financials

    WHERE order_status = 'delivered'
        AND customer_unique_id IS NOT NULL

    GROUP BY customer_unique_id
)

SELECT
    delivered_orders AS orders_per_customer,

    COUNT(*) AS customer_count,

    SUM(delivered_orders) AS total_orders,

    ROUND(
        100.0 * COUNT(*)
        / NULLIF(SUM(COUNT(*)) OVER (), 0),
        4
    ) AS customer_share_pct

FROM customer_activity

GROUP BY delivered_orders

ORDER BY orders_per_customer;

-- 3. CUSTOMER SEGMENT MONETARY PERFORMANCE

WITH customer_activity AS (
    SELECT
        customer_unique_id,

        COUNT(*) AS delivered_orders,

        SUM(total_item_price) AS merchandise_value_brl

    FROM vw_order_financials

    WHERE order_status = 'delivered'
        AND customer_unique_id IS NOT NULL

    GROUP BY customer_unique_id
)

SELECT
    CASE
        WHEN delivered_orders = 1
            THEN 'One-time customer'
        ELSE 'Repeat customer'
    END AS customer_segment,

    COUNT(*) AS total_customers,

    SUM(delivered_orders) AS total_orders,

    ROUND(SUM(merchandise_value_brl), 2)
        AS merchandise_value_brl,

    ROUND(AVG(merchandise_value_brl), 2)
        AS average_customer_value_brl,

    ROUND(
        SUM(merchandise_value_brl)
        / NULLIF(SUM(delivered_orders), 0),
        2
    ) AS average_order_value_brl,

    ROUND(
        100.0 * SUM(merchandise_value_brl)
        / NULLIF(SUM(SUM(merchandise_value_brl)) OVER (), 0),
        2
    ) AS merchandise_share_pct

FROM customer_activity

GROUP BY customer_segment

ORDER BY merchandise_value_brl DESC;

-- 4. RFM CUSTOMER BEHAVIOR PROFILING

WITH reference_date AS (
    SELECT
        DATE_ADD(
            MAX(purchase_date),
            INTERVAL 1 DAY
        ) AS analysis_date

    FROM vw_order_financials

    WHERE order_status = 'delivered'
),

customer_rfm AS (
    SELECT
        customer_unique_id,

        DATEDIFF(
            (SELECT analysis_date FROM reference_date),
            MAX(purchase_date)
        ) AS recency_days,

        COUNT(*) AS purchase_frequency,

        SUM(total_item_price) AS monetary_value_brl

    FROM vw_order_financials

    WHERE order_status = 'delivered'
        AND customer_unique_id IS NOT NULL

    GROUP BY customer_unique_id
),

customer_segments AS (
    SELECT
        *,

        CASE
            WHEN recency_days <= 90
                THEN '01 - Recent (0-90 days)'
            WHEN recency_days <= 180
                THEN '02 - 91-180 days'
            WHEN recency_days <= 365
                THEN '03 - 181-365 days'
            ELSE '04 - Over 365 days'
        END AS recency_segment,

        CASE
            WHEN purchase_frequency = 1
                THEN 'One-time'
            ELSE 'Repeat'
        END AS frequency_segment

    FROM customer_rfm
)

SELECT
    recency_segment,
    frequency_segment,

    COUNT(*) AS total_customers,

    ROUND(AVG(recency_days), 2)
        AS average_recency_days,

    ROUND(AVG(purchase_frequency), 2)
        AS average_purchase_frequency,

    ROUND(AVG(monetary_value_brl), 2)
        AS average_customer_value_brl,

    ROUND(SUM(monetary_value_brl), 2)
        AS total_merchandise_value_brl

FROM customer_segments

GROUP BY
    recency_segment,
    frequency_segment

ORDER BY
    recency_segment,
    frequency_segment;