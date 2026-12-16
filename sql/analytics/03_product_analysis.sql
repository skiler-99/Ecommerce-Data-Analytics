USE ecommerce_analytics;

-- =========================================================
-- PRODUCT AND CATEGORY PERFORMANCE ANALYSIS
-- =========================================================

-- 1. CATEGORY ANALYTICAL COVERAGE

SELECT
    CASE
        WHEN is_valid_english_category_analysis = 1
            AND product_category_name_english IS NOT NULL
        THEN 'Eligible'
        ELSE 'Not eligible'
    END AS analytical_status,

    COUNT(*) AS total_items,

    COUNT(DISTINCT product_id) AS unique_products,

    ROUND(SUM(price), 2) AS merchandise_value_brl,

    ROUND(
        100.0 * SUM(price)
        / NULLIF(SUM(SUM(price)) OVER (), 0),
        2
    ) AS merchandise_share_pct

FROM vw_order_item_details

WHERE order_status = 'delivered'

GROUP BY analytical_status

ORDER BY merchandise_value_brl DESC;

-- 2. CATEGORY PERFORMANCE RANKING

WITH category_performance AS (
    SELECT
        product_category_name_english AS category,

        COUNT(DISTINCT product_id) AS unique_products,

        COUNT(DISTINCT order_id) AS total_orders,

        COUNT(*) AS total_items,

        SUM(price) AS merchandise_value_brl,

        SUM(freight_value) AS freight_value_brl,

        AVG(price) AS average_item_price_brl

    FROM vw_order_item_details

    WHERE order_status = 'delivered'
        AND is_valid_english_category_analysis = 1
        AND product_category_name_english IS NOT NULL

    GROUP BY product_category_name_english
)

SELECT
    DENSE_RANK() OVER (
        ORDER BY merchandise_value_brl DESC
    ) AS sales_rank,

    category,
    unique_products,
    total_orders,
    total_items,

    ROUND(merchandise_value_brl, 2)
        AS merchandise_value_brl,

    ROUND(freight_value_brl, 2)
        AS freight_value_brl,

    ROUND(average_item_price_brl, 2)
        AS average_item_price_brl,

    ROUND(
        100.0 * merchandise_value_brl
        / NULLIF(SUM(merchandise_value_brl) OVER (), 0),
        2
    ) AS merchandise_share_pct

FROM category_performance

ORDER BY sales_rank, category;

-- 3. CATEGORY SALES CONCENTRATION

WITH category_sales AS (
    SELECT
        product_category_name_english AS category,
        SUM(price) AS merchandise_value_brl

    FROM vw_order_item_details

    WHERE order_status = 'delivered'
        AND is_valid_english_category_analysis = 1
        AND product_category_name_english IS NOT NULL

    GROUP BY product_category_name_english
),

ranked_categories AS (
    SELECT
        category,
        merchandise_value_brl,

        ROW_NUMBER() OVER (
            ORDER BY merchandise_value_brl DESC, category
        ) AS sales_position

    FROM category_sales
)

SELECT
    COUNT(*) AS total_categories,

    ROUND(SUM(merchandise_value_brl), 2)
        AS total_eligible_merchandise_brl,

    ROUND(
        100.0 * SUM(
            CASE WHEN sales_position <= 5
                THEN merchandise_value_brl
                ELSE 0
            END
        ) / NULLIF(SUM(merchandise_value_brl), 0),
        2
    ) AS top_5_category_share_pct,

    ROUND(
        100.0 * SUM(
            CASE WHEN sales_position <= 10
                THEN merchandise_value_brl
                ELSE 0
            END
        ) / NULLIF(SUM(merchandise_value_brl), 0),
        2
    ) AS top_10_category_share_pct

FROM ranked_categories;

-- 4. TOP 20 PRODUCTS BY MERCHANDISE VALUE

SELECT
    product_id,
    product_category_name_english AS category,

    COUNT(DISTINCT order_id) AS total_orders,

    COUNT(DISTINCT seller_id) AS unique_sellers,

    COUNT(*) AS total_items,

    ROUND(SUM(price), 2) AS merchandise_value_brl,

    ROUND(AVG(price), 2) AS average_item_price_brl

FROM vw_order_item_details

WHERE order_status = 'delivered'

GROUP BY
    product_id,
    product_category_name_english

ORDER BY
    merchandise_value_brl DESC,
    product_id

LIMIT 20;