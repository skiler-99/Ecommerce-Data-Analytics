USE ecommerce_analytics;

-- =========================================================
-- LOGISTICS AND DELIVERY PERFORMANCE ANALYSIS
-- =========================================================

-- 1. LOGISTICS ANALYTICAL COVERAGE

SELECT
    COUNT(*) AS total_delivered_orders,

    SUM(is_valid_approval_duration = 1)
        AS approval_eligible_orders,

    SUM(is_valid_shipping_duration = 1)
        AS shipping_eligible_orders,

    SUM(is_valid_transit_duration = 1)
        AS transit_eligible_orders,

    SUM(is_valid_delivery_duration = 1)
        AS delivery_eligible_orders,

    SUM(is_valid_on_time_analysis = 1)
        AS on_time_eligible_orders,

    ROUND(
        100.0 * SUM(is_valid_delivery_duration = 1)
        / NULLIF(COUNT(*), 0),
        2
    ) AS delivery_coverage_pct,

    ROUND(
        100.0 * SUM(is_valid_on_time_analysis = 1)
        / NULLIF(COUNT(*), 0),
        2
    ) AS on_time_coverage_pct

FROM orders

WHERE order_status = 'delivered';

-- 2. OVERALL LOGISTICS PERFORMANCE KPIs

SELECT
    COUNT(*) AS total_delivered_orders,

    ROUND(AVG(
        CASE WHEN is_valid_approval_duration = 1
        THEN TIMESTAMPDIFF(
            SECOND,
            order_purchase_timestamp,
            order_approved_at
        ) / 3600.0
        END
    ), 2) AS average_approval_hours,

    ROUND(AVG(
        CASE WHEN is_valid_shipping_duration = 1
        THEN TIMESTAMPDIFF(
            SECOND,
            order_approved_at,
            order_delivered_carrier_date
        ) / 86400.0
        END
    ), 2) AS average_shipping_processing_days,

    ROUND(AVG(
        CASE WHEN is_valid_transit_duration = 1
        THEN TIMESTAMPDIFF(
            SECOND,
            order_delivered_carrier_date,
            order_delivered_customer_date
        ) / 86400.0
        END
    ), 2) AS average_transit_days,

    ROUND(AVG(
        CASE WHEN is_valid_delivery_duration = 1
        THEN TIMESTAMPDIFF(
            SECOND,
            order_purchase_timestamp,
            order_delivered_customer_date
        ) / 86400.0
        END
    ), 2) AS average_delivery_days,

    SUM(
        CASE
            WHEN is_valid_on_time_analysis = 1
                AND DATE(order_delivered_customer_date)
                    <= DATE(order_estimated_delivery_date)
            THEN 1 ELSE 0
        END
    ) AS on_time_orders,

    SUM(
        CASE
            WHEN is_valid_on_time_analysis = 1
                AND DATE(order_delivered_customer_date)
                    > DATE(order_estimated_delivery_date)
            THEN 1 ELSE 0
        END
    ) AS late_orders,

    ROUND(
        100.0 * SUM(
            CASE
                WHEN is_valid_on_time_analysis = 1
                    AND DATE(order_delivered_customer_date)
                        <= DATE(order_estimated_delivery_date)
                THEN 1 ELSE 0
            END
        ) / NULLIF(SUM(is_valid_on_time_analysis = 1), 0),
        2
    ) AS on_time_delivery_rate_pct,

    ROUND(AVG(
        CASE
            WHEN is_valid_on_time_analysis = 1
                AND DATE(order_delivered_customer_date)
                    > DATE(order_estimated_delivery_date)
            THEN DATEDIFF(
                order_delivered_customer_date,
                order_estimated_delivery_date
            )
        END
    ), 2) AS average_delay_days_late_orders

FROM orders

WHERE order_status = 'delivered';

-- 3. MONTHLY DELIVERY PERFORMANCE

SELECT
    DATE_FORMAT(
        order_purchase_timestamp,
        '%Y-%m'
    ) AS purchase_month,

    COUNT(*) AS delivered_orders,

    SUM(is_valid_delivery_duration = 1)
        AS delivery_eligible_orders,

    ROUND(AVG(
        CASE WHEN is_valid_delivery_duration = 1
        THEN TIMESTAMPDIFF(
            SECOND,
            order_purchase_timestamp,
            order_delivered_customer_date
        ) / 86400.0
        END
    ), 2) AS average_delivery_days,

    SUM(is_valid_on_time_analysis = 1)
        AS on_time_eligible_orders,

    SUM(
        CASE
            WHEN is_valid_on_time_analysis = 1
                AND DATE(order_delivered_customer_date)
                    > DATE(order_estimated_delivery_date)
            THEN 1 ELSE 0
        END
    ) AS late_orders,

    ROUND(
        100.0 * SUM(
            CASE
                WHEN is_valid_on_time_analysis = 1
                    AND DATE(order_delivered_customer_date)
                        <= DATE(order_estimated_delivery_date)
                THEN 1 ELSE 0
            END
        ) / NULLIF(SUM(is_valid_on_time_analysis = 1), 0),
        2
    ) AS on_time_delivery_rate_pct

FROM orders

WHERE order_status = 'delivered'

GROUP BY purchase_month

ORDER BY purchase_month;

-- 4. STATE-LEVEL DELIVERY PERFORMANCE

SELECT
    c.customer_state,

    COUNT(*) AS delivered_orders,

    SUM(o.is_valid_delivery_duration = 1)
        AS delivery_eligible_orders,

    ROUND(AVG(
        CASE WHEN o.is_valid_delivery_duration = 1
        THEN TIMESTAMPDIFF(
            SECOND,
            o.order_purchase_timestamp,
            o.order_delivered_customer_date
        ) / 86400.0
        END
    ), 2) AS average_delivery_days,

    SUM(o.is_valid_on_time_analysis = 1)
        AS on_time_eligible_orders,

    SUM(
        CASE
            WHEN o.is_valid_on_time_analysis = 1
                AND DATE(o.order_delivered_customer_date)
                    > DATE(o.order_estimated_delivery_date)
            THEN 1 ELSE 0
        END
    ) AS late_orders,

    ROUND(
        100.0 * SUM(
            CASE
                WHEN o.is_valid_on_time_analysis = 1
                    AND DATE(o.order_delivered_customer_date)
                        <= DATE(o.order_estimated_delivery_date)
                THEN 1 ELSE 0
            END
        ) / NULLIF(SUM(o.is_valid_on_time_analysis = 1), 0),
        2
    ) AS on_time_delivery_rate_pct

FROM orders AS o

INNER JOIN customers AS c
    ON o.customer_id = c.customer_id

WHERE o.order_status = 'delivered'
    AND c.is_valid_customer_state_analysis = 1

GROUP BY c.customer_state

ORDER BY average_delivery_days DESC;