USE ecommerce_analytics;

-- =========================================================
-- GEOGRAPHICAL PERFORMANCE ANALYSIS
-- =========================================================

-- 1. GEOGRAPHICAL ANALYTICAL COVERAGE

SELECT
    COUNT(*) AS total_delivered_items,

    SUM(c.is_valid_customer_state_analysis = 1)
        AS customer_state_eligible_items,

    SUM(c.is_valid_customer_city_analysis = 1)
        AS customer_city_eligible_items,

    SUM(c.is_valid_customer_map_analysis = 1)
        AS customer_map_eligible_items,

    SUM(s.is_valid_seller_state_analysis = 1)
        AS seller_state_eligible_items,

    SUM(s.is_valid_seller_city_analysis = 1)
        AS seller_city_eligible_items,

    SUM(s.is_valid_seller_map_analysis = 1)
        AS seller_map_eligible_items,

    SUM(
        c.is_valid_customer_state_analysis = 1
        AND s.is_valid_seller_state_analysis = 1
    ) AS state_route_eligible_items,

    SUM(
        c.is_valid_customer_distance_analysis = 1
        AND s.is_valid_seller_distance_analysis = 1
    ) AS distance_eligible_items,

    ROUND(
        100.0 * SUM(
            c.is_valid_customer_distance_analysis = 1
            AND s.is_valid_seller_distance_analysis = 1
        ) / NULLIF(COUNT(*), 0),
        2
    ) AS distance_coverage_pct

FROM vw_order_item_details AS v

INNER JOIN customers AS c
    ON v.customer_id = c.customer_id

INNER JOIN sellers AS s
    ON v.seller_id = s.seller_id

WHERE v.order_status = 'delivered';

-- 2. CUSTOMER STATE MARKET PERFORMANCE

SELECT
    v.customer_state,

    COUNT(DISTINCT v.customer_unique_id)
        AS purchasing_customers,

    COUNT(DISTINCT v.order_id)
        AS delivered_orders,

    COUNT(*) AS total_items,

    ROUND(SUM(v.price), 2)
        AS merchandise_value_brl,

    ROUND(SUM(v.freight_value), 2)
        AS freight_value_brl,

    ROUND(
        SUM(v.price)
        / NULLIF(COUNT(DISTINCT v.order_id), 0),
        2
    ) AS average_order_value_brl,

    ROUND(
        100.0 * SUM(v.price)
        / NULLIF(SUM(SUM(v.price)) OVER (), 0),
        2
    ) AS merchandise_share_pct

FROM vw_order_item_details AS v

INNER JOIN customers AS c
    ON v.customer_id = c.customer_id

WHERE v.order_status = 'delivered'
    AND c.is_valid_customer_state_analysis = 1

GROUP BY v.customer_state

ORDER BY merchandise_value_brl DESC;

-- 3. CUSTOMER CITY MARKET PERFORMANCE

SELECT
    v.customer_state,
    v.customer_city_normalized AS customer_city,

    COUNT(DISTINCT v.customer_unique_id)
        AS purchasing_customers,

    COUNT(DISTINCT v.order_id)
        AS delivered_orders,

    COUNT(*) AS total_items,

    ROUND(SUM(v.price), 2)
        AS merchandise_value_brl,

    ROUND(SUM(v.freight_value), 2)
        AS freight_value_brl,

    ROUND(
        SUM(v.price)
        / NULLIF(COUNT(DISTINCT v.order_id), 0),
        2
    ) AS average_order_value_brl

FROM vw_order_item_details AS v

INNER JOIN customers AS c
    ON v.customer_id = c.customer_id

WHERE v.order_status = 'delivered'
    AND c.is_valid_customer_city_analysis = 1

GROUP BY
    v.customer_state,
    v.customer_city_normalized

ORDER BY merchandise_value_brl DESC;

-- 4. SELLER-TO-CUSTOMER STATE FLOWS

SELECT
    v.seller_state AS origin_state,
    v.customer_state AS destination_state,

    CASE
        WHEN v.seller_state = v.customer_state
            THEN 'Same state'
        ELSE 'Interstate'
    END AS route_type,

    COUNT(DISTINCT v.seller_id)
        AS participating_sellers,

    COUNT(DISTINCT v.order_id)
        AS delivered_orders,

    COUNT(*) AS total_items,

    ROUND(SUM(v.price), 2)
        AS merchandise_value_brl,

    ROUND(SUM(v.freight_value), 2)
        AS freight_value_brl,

    ROUND(AVG(v.freight_value), 2)
        AS average_freight_per_item_brl

FROM vw_order_item_details AS v

INNER JOIN customers AS c
    ON v.customer_id = c.customer_id

INNER JOIN sellers AS s
    ON v.seller_id = s.seller_id

WHERE v.order_status = 'delivered'
    AND c.is_valid_customer_state_analysis = 1
    AND s.is_valid_seller_state_analysis = 1

GROUP BY
    v.seller_state,
    v.customer_state,
    route_type

ORDER BY merchandise_value_brl DESC;

-- 5. GEOGRAPHICAL DISTANCE AND FREIGHT ANALYSIS

WITH item_distances AS (
    SELECT
        v.order_id,
        v.order_item_id,
        v.price,
        v.freight_value,

        ST_Distance_Sphere(
            POINT(
                s.reference_longitude,
                s.reference_latitude
            ),
            POINT(
                c.reference_longitude,
                c.reference_latitude
            )
        ) / 1000.0 AS distance_km

    FROM vw_order_item_details AS v

    INNER JOIN customers AS c
        ON v.customer_id = c.customer_id

    INNER JOIN sellers AS s
        ON v.seller_id = s.seller_id

    WHERE v.order_status = 'delivered'
        AND c.is_valid_customer_distance_analysis = 1
        AND s.is_valid_seller_distance_analysis = 1
),

distance_segments AS (
    SELECT
        *,

        CASE
            WHEN distance_km <= 100
                THEN '01 - 0-100 km'
            WHEN distance_km <= 500
                THEN '02 - Over 100-500 km'
            WHEN distance_km <= 1000
                THEN '03 - Over 500-1000 km'
            WHEN distance_km <= 2000
                THEN '04 - Over 1000-2000 km'
            ELSE '05 - Over 2000 km'
        END AS distance_band

    FROM item_distances
)

SELECT
    distance_band,

    COUNT(*) AS total_items,

    COUNT(DISTINCT order_id) AS delivered_orders,

    ROUND(AVG(distance_km), 2)
        AS average_distance_km,

    ROUND(SUM(price), 2)
        AS merchandise_value_brl,

    ROUND(SUM(freight_value), 2)
        AS freight_value_brl,

    ROUND(AVG(freight_value), 2)
        AS average_freight_per_item_brl,

    ROUND(
        100.0 * COUNT(*)
        / NULLIF(SUM(COUNT(*)) OVER (), 0),
        2
    ) AS item_share_pct

FROM distance_segments

GROUP BY distance_band

ORDER BY distance_band;