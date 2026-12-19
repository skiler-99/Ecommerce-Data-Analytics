"""Read one analytical view per selection. Filter locally without user-written SQL."""
from contextlib import closing
from io import BytesIO

import pandas as pd
import streamlit as st
from src.data.db_connection import database_session

QUERIES = {
    "Orders": """
        SELECT purchase_date, order_id, order_status, customer_state, customer_unique_id,
               item_count, total_item_price AS merchandise_brl,
               total_freight AS freight_brl, total_payment AS payment_brl
        FROM ecommerce_analytics.vw_order_financials
        ORDER BY purchase_date DESC, order_id
    """,
    "Order items": """
        SELECT purchase_date, order_id, order_item_id, order_status, customer_state,
               customer_unique_id, seller_state, seller_id, product_id,
               product_category_name_english AS category,
               price AS merchandise_brl, freight_value AS freight_brl
        FROM ecommerce_analytics.vw_order_item_details
        ORDER BY purchase_date DESC, order_id, order_item_id
    """
}


def prepare(df, dataset):
    keys = ["order_id"] if dataset == "Orders" else ["order_id", "order_item_id"]
    if df.empty or df[keys].isna().any().any() or df.duplicated(keys).any():
        raise ValueError("Invalid keys or empty result.")
    df["purchase_date"] = pd.to_datetime(df.purchase_date)
    if df.purchase_date.isna().any():
        raise ValueError("Missing purchase date.")
    if "category" in df:
        df["category"] = df.category.fillna("Unclassified")
    return df


@st.cache_data(ttl=600, max_entries=2, show_spinner=False)
def load_view(dataset):
    with database_session() as db, closing(db.cursor()) as cur:
        cur.execute(QUERIES[dataset])
        data = pd.DataFrame.from_records(cur.fetchall(), columns=cur.column_names, coerce_float=False)
    return prepare(data, dataset)


def select_rows(df, start, end, filters, term):
    mask = df.purchase_date.between(pd.Timestamp(start), pd.Timestamp(end))
    for col, value in filters.items():
        if value != "All":
            mask &= df[col].eq(value)
    result = df.loc[mask]
    term = term.strip()
    if term:
        match = pd.Series(False, index=result.index)
        for col in ("order_id", "customer_unique_id", "seller_id", "product_id", "category"):
            if col in result:
                match |= result[col].astype("string").str.contains(term, regex=False, case=False, na=False)
        result = result.loc[match]
    return result


def export_csv(rows, columns):
    # Write the original MySQL DECIMAL values rather than display-rounded floats.
    buffer = BytesIO()
    rows.loc[:, columns].to_csv(buffer, index=False, encoding="utf-8-sig",
                                date_format="%Y-%m-%d", chunksize=10000)
    return buffer.getvalue()
