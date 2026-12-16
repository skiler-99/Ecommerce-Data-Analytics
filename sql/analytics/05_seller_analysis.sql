USE ecommerce_analytics;

-- =========================================================
-- SELLER PERFORMANCE ANALYSIS
-- =========================================================

-- 1. MARKETPLACE SELLER KPIs

SELECT
    (SELECT COUNT(*) FROM sellers)
        AS total_registered_sellers,

    COUNT(DISTINCT seller_id)
        AS sellers_with_delivered_sales,

    ROUND(
        100.0 * COUNT(DISTINCT seller_id)
        / NULLIF((SELECT COUNT(*) FROM sellers), 0),
        2
    ) AS seller_participation_rate_pct,

    COUNT(DISTINCT order_id) AS delivered_orders,

    COUNT(*) AS total_items,

    ROUND(SUM(price), 2) AS merchandise_value_brl,

    ROUND(SUM(freight_value), 2) AS freight_value_brl,

    ROUND(
        SUM(price) / NULLIF(COUNT(DISTINCT seller_id), 0),
        2
    ) AS average_merchandise_per_active_seller_brl

FROM vw_order_item_details

WHERE order_status = 'delivered';

-- 2. SELLER PERFORMANCE RANKING

WITH seller_performance AS (
    SELECT
        seller_id,
        seller_state,

        COUNT(DISTINCT order_id) AS total_orders,

        COUNT(DISTINCT customer_unique_id)
            AS unique_customers,

        COUNT(DISTINCT product_id)
            AS unique_products,

        COUNT(*) AS total_items,

        SUM(price) AS merchandise_value_brl,

        SUM(freight_value) AS freight_value_brl

    FROM vw_order_item_details

    WHERE order_status = 'delivered'

    GROUP BY
        seller_id,
        seller_state
)

SELECT
    DENSE_RANK() OVER (
        ORDER BY merchandise_value_brl DESC
    ) AS seller_rank,

    seller_id,
    seller_state,
    total_orders,
    unique_customers,
    unique_products,
    total_items,

    ROUND(merchandise_value_brl, 2)
        AS merchandise_value_brl,

    ROUND(freight_value_brl, 2)
        AS freight_value_brl,

    ROUND(
        merchandise_value_brl / NULLIF(total_orders, 0),
        2
    ) AS average_seller_order_value_brl,

    ROUND(
        100.0 * merchandise_value_brl
        / NULLIF(SUM(merchandise_value_brl) OVER (), 0),
        4
    ) AS merchandise_share_pct

FROM seller_performance

ORDER BY seller_rank, seller_id;

-- 3. SELLER SALES CONCENTRATION

WITH seller_sales AS (
    SELECT
        seller_id,
        SUM(price) AS merchandise_value_brl

    FROM vw_order_item_details

    WHERE order_status = 'delivered'

    GROUP BY seller_id
),

ranked_sellers AS (
    SELECT
        seller_id,
        merchandise_value_brl,

        ROW_NUMBER() OVER (
            ORDER BY merchandise_value_brl DESC, seller_id
        ) AS seller_position

    FROM seller_sales
)

SELECT
    COUNT(*) AS total_active_sellers,

    ROUND(SUM(merchandise_value_brl), 2)
        AS total_merchandise_value_brl,

    ROUND(
        100.0 * SUM(
            CASE WHEN seller_position <= 10
                THEN merchandise_value_brl
                ELSE 0
            END
        ) / NULLIF(SUM(merchandise_value_brl), 0),
        2
    ) AS top_10_seller_share_pct,

    ROUND(
        100.0 * SUM(
            CASE WHEN seller_position <= 50
                THEN merchandise_value_brl
                ELSE 0
            END
        ) / NULLIF(SUM(merchandise_value_brl), 0),
        2
    ) AS top_50_seller_share_pct,

    ROUND(
        100.0 * SUM(
            CASE WHEN seller_position <= 100
                THEN merchandise_value_brl
                ELSE 0
            END
        ) / NULLIF(SUM(merchandise_value_brl), 0),
        2
    ) AS top_100_seller_share_pct

FROM ranked_sellers;

-- 4. SINGLE-SELLER AND MULTI-SELLER ORDERS

WITH order_seller_activity AS (
    SELECT
        order_id,

        COUNT(DISTINCT seller_id) AS seller_count,

        COUNT(*) AS total_items,

        SUM(price) AS merchandise_value_brl

    FROM vw_order_item_details

    WHERE order_status = 'delivered'

    GROUP BY order_id
)

SELECT
    CASE
        WHEN seller_count = 1
            THEN 'Single-seller order'
        ELSE 'Multi-seller order'
    END AS order_type,

    COUNT(*) AS total_orders,

    SUM(total_items) AS total_items,

    ROUND(SUM(merchandise_value_brl), 2)
        AS merchandise_value_brl,

    ROUND(AVG(seller_count), 2)
        AS average_sellers_per_order,

    ROUND(AVG(total_items), 2)
        AS average_items_per_order,

    ROUND(
        100.0 * COUNT(*)
        / NULLIF(SUM(COUNT(*)) OVER (), 0),
        2
    ) AS order_share_pct

FROM order_seller_activity

GROUP BY order_type

ORDER BY total_orders DESC;