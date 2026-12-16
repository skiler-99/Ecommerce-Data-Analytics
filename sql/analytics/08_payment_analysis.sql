USE ecommerce_analytics;

-- =========================================================
-- PAYMENT ANALYSIS
-- =========================================================

-- 1. OVERALL PAYMENT KPIs AND RECONCILIATION

SELECT
    COUNT(*) AS total_delivered_orders,

    COUNT(total_payment) AS orders_with_payment,

    SUM(
        CASE WHEN total_payment IS NULL
            THEN 1 ELSE 0
        END
    ) AS orders_without_payment,

    SUM(COALESCE(payment_count, 0))
        AS total_payment_records,

    ROUND(SUM(total_item_price), 2)
        AS merchandise_value_brl,

    ROUND(SUM(total_freight), 2)
        AS freight_value_brl,

    ROUND(SUM(total_order_charge), 2)
        AS total_order_charge_brl,

    ROUND(SUM(total_payment), 2)
        AS recorded_payment_value_brl,

    SUM(reconciliation_status = 'reconciled')
        AS reconciled_orders,

    SUM(reconciliation_status = 'discrepancy')
        AS discrepancy_orders,

    SUM(reconciliation_status = 'insufficient_data')
        AS insufficient_data_orders,

    ROUND(SUM(financial_difference), 2)
        AS comparable_net_difference_brl

FROM vw_order_financials

WHERE order_status = 'delivered';

-- 2. PAYMENT METHOD DISTRIBUTION

SELECT
    p.payment_type,

    COUNT(*) AS payment_records,

    COUNT(DISTINCT p.order_id)
        AS total_orders,

    ROUND(SUM(p.payment_value), 2)
        AS recorded_payment_value_brl,

    ROUND(AVG(p.payment_value), 2)
        AS average_payment_record_brl,

    SUM(p.has_payment_quality_issue = 1)
        AS quality_flagged_records,

    ROUND(
        100.0 * SUM(p.payment_value)
        / NULLIF(SUM(SUM(p.payment_value)) OVER (), 0),
        2
    ) AS payment_value_share_pct

FROM payments AS p

INNER JOIN orders AS o
    ON p.order_id = o.order_id

WHERE o.order_status = 'delivered'

GROUP BY p.payment_type

ORDER BY recorded_payment_value_brl DESC;

-- 3. ORDER PAYMENT COMPOSITION

WITH order_payments AS (
    SELECT
        order_id,

        COUNT(*) AS payment_records,

        COUNT(DISTINCT payment_type)
            AS payment_methods,

        SUM(payment_value)
            AS total_payment

    FROM payments

    GROUP BY order_id
),

payment_composition AS (
    SELECT
        o.order_id,
        p.payment_records,
        p.total_payment,

        CASE
            WHEN p.order_id IS NULL
                THEN 'No recorded payment'

            WHEN p.payment_methods > 1
                THEN 'Multiple payment methods'

            WHEN p.payment_records > 1
                THEN 'Multiple records, same method'

            ELSE 'Single payment record'
        END AS payment_segment

    FROM orders AS o

    LEFT JOIN order_payments AS p
        ON o.order_id = p.order_id

    WHERE o.order_status = 'delivered'
)

SELECT
    payment_segment,

    COUNT(*) AS total_orders,

    SUM(COALESCE(payment_records, 0))
        AS total_payment_records,

    ROUND(SUM(total_payment), 2)
        AS recorded_payment_value_brl,

    ROUND(
        100.0 * COUNT(*)
        / NULLIF(SUM(COUNT(*)) OVER (), 0),
        2
    ) AS order_share_pct

FROM payment_composition

GROUP BY payment_segment

ORDER BY total_orders DESC;

-- 4. CREDIT CARD INSTALLMENT ANALYSIS

SELECT
    p.payment_installments,

    COUNT(*) AS payment_records,

    COUNT(DISTINCT p.order_id)
        AS total_orders,

    ROUND(SUM(p.payment_value), 2)
        AS recorded_payment_value_brl,

    ROUND(AVG(p.payment_value), 2)
        AS average_payment_record_brl,

    SUM(p.has_payment_quality_issue = 1)
        AS quality_flagged_records,

    ROUND(
        100.0 * COUNT(*)
        / NULLIF(SUM(COUNT(*)) OVER (), 0),
        2
    ) AS payment_record_share_pct

FROM payments AS p

INNER JOIN orders AS o
    ON p.order_id = o.order_id

WHERE o.order_status = 'delivered'
    AND p.payment_type = 'credit_card'

GROUP BY p.payment_installments

ORDER BY p.payment_installments;