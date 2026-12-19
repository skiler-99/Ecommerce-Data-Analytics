"""Customer frequency counts distinct orders. Seller revenue uses item prices."""
from contextlib import closing
from pathlib import Path

import pandas as pd
import streamlit as st

from src.data.db_connection import database_session

RFM_PATH = Path(__file__).resolve().parents[2] / "powerbi/data/rfm_segment_summary.csv"


@st.cache_data(ttl=600, show_spinner=False)
def load_activity():
    with database_session() as db, closing(db.cursor()) as cursor:
        cursor.execute("""
            SELECT purchase_date, customer_state, customer_unique_id, order_id,
                   seller_id, CAST(ROUND(SUM(price) * 100) AS SIGNED) AS cents
            FROM ecommerce_analytics.vw_order_item_details
            WHERE order_status = 'delivered'
            GROUP BY purchase_date, customer_state, customer_unique_id, order_id, seller_id
        """)
        data = pd.DataFrame.from_records(cursor.fetchall(), columns=cursor.column_names)
    data["purchase_date"] = pd.to_datetime(data.purchase_date)
    if data.empty or data.isna().any().any() or data.cents.lt(0).any():
        raise ValueError("Check delivered item data.")
    return data


def summarize(data):
    orders = data.groupby("customer_unique_id").order_id.nunique()
    sellers = (data.groupby("seller_id").agg(
        cents=("cents", "sum"), orders=("order_id", "nunique"),
        customers=("customer_unique_id", "nunique"))
        .sort_values("cents", ascending=False, kind="stable").reset_index())
    sellers["rank"] = sellers.index + 1
    sellers["seller_share"] = sellers["rank"] / len(sellers)
    total = int(sellers.cents.sum())
    sellers["value_share"] = sellers.cents.cumsum() / total if total else 0.0
    # Exact integer comparison for the first seller reaching 80%.
    threshold = int((sellers.cents.cumsum() * 5 < total * 4).sum()) + 1 if total else None
    return len(orders), int(orders.gt(1).sum()), sellers, threshold


def read_segments(path=RFM_PATH):
    frame = pd.read_csv(path, encoding="utf-8-sig")
    cols = ["customer_segment", "customers", "delivered_orders"]
    frame = frame[cols].copy()
    if (len(frame) != 7 or frame.isna().any().any() or not frame.customer_segment.is_unique
            or frame.customers.sum() != 93358 or frame.delivered_orders.sum() != 96478):
        raise ValueError("Unexpected historical snapshot.")
    return frame.sort_values("customers")
