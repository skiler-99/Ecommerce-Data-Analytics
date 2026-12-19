"""Delivery and review measures at one row per delivered order."""
from contextlib import closing
import pandas as pd
import streamlit as st
from src.data.db_connection import database_session

QUERY = """
WITH ranked_reviews AS (
    SELECT order_id, review_score,
           ROW_NUMBER() OVER (
               PARTITION BY order_id
               ORDER BY review_answer_timestamp DESC, review_creation_date DESC, review_id ASC
           ) AS review_rank
    FROM ecommerce_analytics.reviews
)
SELECT o.order_id, DATE(o.order_purchase_timestamp) AS purchase_date,
       c.customer_state,
       CASE WHEN o.is_valid_delivery_duration = 1 THEN
           TIMESTAMPDIFF(SECOND, o.order_purchase_timestamp, o.order_delivered_customer_date)
       END AS delivery_seconds,
       CASE WHEN o.is_valid_on_time_analysis = 1 THEN
           DATEDIFF(o.order_delivered_customer_date, o.order_estimated_delivery_date)
       END AS days_from_estimate,
       r.review_score
FROM ecommerce_analytics.orders AS o
LEFT JOIN ecommerce_analytics.customers AS c ON c.customer_id = o.customer_id
LEFT JOIN ranked_reviews AS r ON r.order_id = o.order_id AND r.review_rank = 1
WHERE o.order_status = 'delivered'
"""


@st.cache_data(ttl=600, show_spinner=False)
def load_logistics():
    with database_session() as db, closing(db.cursor()) as cur:
        cur.execute(QUERY)
        df = pd.DataFrame.from_records(cur.fetchall(), columns=cur.column_names)
    if df.empty or not df.order_id.is_unique or df[['order_id','purchase_date','customer_state']].isna().any().any():
        raise ValueError("Unexpected delivery data.")
    df['purchase_date'] = pd.to_datetime(df.purchase_date)
    for name in ['delivery_seconds', 'days_from_estimate', 'review_score']:
        df[name] = pd.to_numeric(df[name], errors='raise')
    if not df.review_score.dropna().isin([1, 2, 3, 4, 5]).all():
        raise ValueError("Unexpected score.")
    return df


def summary(df):
    offsets = df.days_from_estimate.dropna()
    late = offsets[offsets > 0]
    scores = df.review_score.dropna()
    return {
        'delivered_orders': len(df),
        'eligible_orders': len(offsets),
        'on_time_orders': len(offsets) - len(late),
        'late_orders': len(late),
        'on_time_rate': offsets.le(0).mean(),
        'average_late_days': late.mean(),
        'average_delivery_days': df.delivery_seconds.mean() / 86400,
        'reviewed_orders': len(scores),
        'review_coverage': len(scores) / len(df) if len(df) else float('nan'),
        'average_score': scores.mean(),
    }


def monthly_summary(df):
    rows = []
    for month, group in df.groupby(df.purchase_date.dt.to_period('M')):
        rows.append({'purchase_month': str(month), **summary(group)})
    return pd.DataFrame(rows)


def review_groups(df):
    rows = []
    for label, mask in [('On-time', df.days_from_estimate.le(0)), ('Late', df.days_from_estimate.gt(0))]:
        scores = df.loc[mask, 'review_score'].dropna()
        if not scores.empty:
            rows.append(dict(status=label, reviews=len(scores), score=scores.mean(),
                             positive=scores.ge(4).mean(), negative=scores.le(2).mean()))
    return pd.DataFrame(rows)
