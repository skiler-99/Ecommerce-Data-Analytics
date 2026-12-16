USE ecommerce_analytics;

-- =========================================================
-- CUSTOMER SATISFACTION ANALYSIS
-- =========================================================

-- 1. REVIEW ANALYTICAL COVERAGE

WITH review_activity AS (
    SELECT
        order_id,
        COUNT(*) AS review_records

    FROM reviews

    GROUP BY order_id
)

SELECT
    COUNT(*) AS total_delivered_orders,

    COUNT(r.order_id) AS reviewed_orders,

    SUM(
        CASE WHEN r.order_id IS NULL
            THEN 1 ELSE 0
        END
    ) AS orders_without_reviews,

    SUM(COALESCE(r.review_records, 0))
        AS total_review_records,

    SUM(
        CASE WHEN r.review_records > 1
            THEN 1 ELSE 0
        END
    ) AS orders_with_multiple_reviews,

    ROUND(
        100.0 * COUNT(r.order_id)
        / NULLIF(COUNT(*), 0),
        2
    ) AS review_coverage_pct

FROM orders AS o

LEFT JOIN review_activity AS r
    ON o.order_id = r.order_id

WHERE o.order_status = 'delivered';

-- 2. CUSTOMER SATISFACTION KPIs

WITH ranked_reviews AS (
    SELECT
        r.order_id,
        r.review_score,
        r.has_written_feedback,

        ROW_NUMBER() OVER (
            PARTITION BY r.order_id

            ORDER BY
                r.review_answer_timestamp DESC,
                r.review_creation_date DESC,
                r.review_id ASC
        ) AS review_rank

    FROM reviews AS r

    INNER JOIN orders AS o
        ON r.order_id = o.order_id

    WHERE o.order_status = 'delivered'
)

SELECT
    COUNT(*) AS reviewed_orders,

    ROUND(AVG(review_score), 2)
        AS average_review_score,

    SUM(review_score >= 4)
        AS positive_reviews,

    SUM(review_score = 3)
        AS neutral_reviews,

    SUM(review_score <= 2)
        AS negative_reviews,

    ROUND(
        100.0 * AVG(review_score >= 4),
        2
    ) AS positive_review_rate_pct,

    ROUND(
        100.0 * AVG(review_score <= 2),
        2
    ) AS negative_review_rate_pct,

    SUM(has_written_feedback = 1)
        AS orders_with_written_feedback,

    ROUND(
        100.0 * AVG(has_written_feedback = 1),
        2
    ) AS written_feedback_rate_pct

FROM ranked_reviews

WHERE review_rank = 1;

-- 3. REVIEW SCORE DISTRIBUTION

WITH ranked_reviews AS (
    SELECT
        r.order_id,
        r.review_score,
        r.has_written_feedback,

        ROW_NUMBER() OVER (
            PARTITION BY r.order_id

            ORDER BY
                r.review_answer_timestamp DESC,
                r.review_creation_date DESC,
                r.review_id ASC
        ) AS review_rank

    FROM reviews AS r

    INNER JOIN orders AS o
        ON r.order_id = o.order_id

    WHERE o.order_status = 'delivered'
)

SELECT
    review_score,

    COUNT(*) AS reviewed_orders,

    ROUND(
        100.0 * COUNT(*)
        / NULLIF(SUM(COUNT(*)) OVER (), 0),
        2
    ) AS review_share_pct,

    SUM(has_written_feedback = 1)
        AS written_feedback_count,

    ROUND(
        100.0 * AVG(has_written_feedback = 1),
        2
    ) AS written_feedback_rate_pct

FROM ranked_reviews

WHERE review_rank = 1

GROUP BY review_score

ORDER BY review_score DESC;

-- 4. DELIVERY PERFORMANCE VS CUSTOMER SATISFACTION

WITH ranked_reviews AS (
    SELECT
        order_id,
        review_score,

        ROW_NUMBER() OVER (
            PARTITION BY order_id

            ORDER BY
                review_answer_timestamp DESC,
                review_creation_date DESC,
                review_id ASC
        ) AS review_rank

    FROM reviews
)

SELECT
    CASE
        WHEN DATE(o.order_delivered_customer_date)
            <= DATE(o.order_estimated_delivery_date)
        THEN 'On-time delivery'

        ELSE 'Late delivery'
    END AS delivery_status,

    COUNT(*) AS reviewed_orders,

    ROUND(AVG(r.review_score), 2)
        AS average_review_score,

    SUM(r.review_score >= 4)
        AS positive_reviews,

    SUM(r.review_score <= 2)
        AS negative_reviews,

    ROUND(
        100.0 * AVG(r.review_score >= 4),
        2
    ) AS positive_review_rate_pct,

    ROUND(
        100.0 * AVG(r.review_score <= 2),
        2
    ) AS negative_review_rate_pct

FROM orders AS o

INNER JOIN ranked_reviews AS r
    ON o.order_id = r.order_id
    AND r.review_rank = 1

WHERE o.order_status = 'delivered'
    AND o.is_valid_on_time_analysis = 1

GROUP BY delivery_status

ORDER BY reviewed_orders DESC;