"""Delivered item sales. All monetary arithmetic uses integer centavos."""
from contextlib import closing
from decimal import Decimal, ROUND_HALF_UP

import pandas as pd
import streamlit as st

from src.data.db_connection import database_session

OTHER = "Unclassified / excluded from category ranking"


@st.cache_data(ttl=600, show_spinner=False)
def load_items():
    with database_session() as connection, closing(connection.cursor()) as cursor:
        cursor.execute("""
            SELECT order_id, order_item_id, product_id, purchase_date,
                   customer_state, product_category_name_english AS category,
                   is_valid_english_category_analysis AS eligible,
                   CAST(ROUND(price * 100) AS SIGNED) AS cents
            FROM ecommerce_analytics.vw_order_item_details
            WHERE order_status = 'delivered'
        """)
        items = pd.DataFrame.from_records(cursor.fetchall(), columns=cursor.column_names)
    keys = ["order_id", "order_item_id"]
    if items.empty or items[keys].isna().any().any() or items.duplicated(keys).any():
        raise ValueError("Expected one row per delivered item.")
    items["purchase_date"] = pd.to_datetime(items.purchase_date)
    if items[["purchase_date", "cents", "product_id"]].isna().any().any():
        raise ValueError("A delivered item is missing a date, price or product ID.")
    items["cents"] = items.cents.astype("int64")
    names = items.category.astype("string").str.strip()
    items["eligible"] = items.eligible.eq(1) & names.fillna("").ne("")
    items["category"] = names.str.replace("_", " ", regex=False).str.title().where(
        items.eligible, OTHER
    )
    return items


def money(cents, count=1):
    value = Decimal(int(cents)) / (100 * int(count))
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def filter_items(items, state, category):
    if state != "All":
        items = items.loc[items.customer_state.eq(state)]
    if category != "All":
        items = items.loc[items.category.eq(category)]
    return items


def category_table(items):
    grouped = (items.loc[items.eligible].groupby("category")
               .agg(products=("product_id", "nunique"), delivered_items=("order_id", "size"),
                    cents=("cents", "sum"))
               .sort_values("cents", ascending=False, kind="stable").reset_index())
    grouped["merchandise_brl"] = [money(x) for x in grouped.cents]
    grouped["average_item_brl"] = [money(x, n) for x, n in
                                  zip(grouped.cents, grouped.delivered_items)]
    return grouped.drop(columns="cents")


def growth(items, start, end):
    """Use only complete selected months within the comparable period."""
    lo = max(pd.Timestamp(start), pd.Timestamp("2017-01-01"))
    hi = min(pd.Timestamp(end), pd.Timestamp("2018-08-31"))
    if lo.day != 1:
        lo += pd.offsets.MonthBegin(1)
    if not hi.is_month_end:
        hi -= pd.offsets.MonthEnd(1)
    months = pd.period_range(lo, hi, freq="M") if lo <= hi else pd.PeriodIndex([], freq="M")
    values = (items.groupby(items.purchase_date.dt.to_period("M")).cents.sum()
              .reindex(months, fill_value=0))
    previous = values.shift()
    return (values / previous.where(previous > 0) - 1).dropna()


def fixed_comparison(items):
    dates = items.purchase_date.dt
    return [money(items.loc[dates.year.eq(year) & dates.month.le(8), "cents"].sum())
            for year in (2017, 2018)]
