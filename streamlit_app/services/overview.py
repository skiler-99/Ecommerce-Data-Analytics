"""Order-level calculations for the Olist executive dashboard."""
from contextlib import closing
from decimal import Decimal, ROUND_HALF_UP

import pandas as pd
import streamlit as st

from src.data.db_connection import database_session


@st.cache_data(ttl=600, show_spinner=False)
def load_orders():
    """Cache selected fields for ten minutes. One row represents one order."""
    with database_session() as db, closing(db.cursor()) as cursor:
        cursor.execute("""
            SELECT order_id, customer_unique_id, customer_state, order_status,
                   purchase_date, total_item_price
            FROM ecommerce_analytics.vw_order_financials
        """)
        orders = pd.DataFrame.from_records(cursor.fetchall(), columns=cursor.column_names)
    if orders.empty or orders.order_id.isna().any() or not orders.order_id.is_unique:
        raise ValueError("Expected one row per order. Check the financial view.")
    orders["purchase_date"] = pd.to_datetime(orders.purchase_date)
    if orders.purchase_date.isna().any():
        raise ValueError("Missing purchase dates. Check the financial view.")
    return orders


def select_orders(orders, start, end, state):
    mask = orders.purchase_date.between(pd.Timestamp(start), pd.Timestamp(end))
    if state != "All":
        mask &= orders.customer_state.eq(state)
    return orders.loc[mask]


def summarize(orders):
    """Use all selected orders for delivery share and delivered rows for sales."""
    delivered = orders.loc[orders.order_status.eq("delivered")].copy()
    if delivered.total_item_price.isna().any():
        raise ValueError("A delivered order has missing merchandise value.")
    revenue = sum(delivered.total_item_price, Decimal("0.00"))
    counts = delivered.customer_unique_id.value_counts()
    buyers = len(counts)
    repeats = int(counts.gt(1).sum())
    n = len(delivered)
    aov = (revenue / n).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP) if n else None
    metrics = {
        "Merchandise value": f"R$ {revenue:,.2f}",
        "Delivered orders": f"{n:,}",
        "Purchasing customers": f"{buyers:,}",
        "Repeat purchase rate": f"{repeats / buyers:.2%}" if buyers else "—",
        "Delivered order share": f"{n / len(orders):.2%}" if len(orders) else "—",
        "Average order value": f"R$ {aov:,.2f}" if n else "—",
    }
    return metrics, delivered


def breakdowns(delivered, start, end):
    months = pd.period_range(start, end, freq="M")
    monthly = (delivered.groupby(delivered.purchase_date.dt.to_period("M"))
               .total_item_price.sum().reindex(months, fill_value=Decimal("0.00")))
    monthly.index = monthly.index.astype(str)
    states = (delivered.groupby("customer_state").total_item_price.sum()
              .sort_values(ascending=False, kind="stable"))
    return monthly, states
