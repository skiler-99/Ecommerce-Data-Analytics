"""Item-level trade and freight. Distances use the Phase 7 Haversine definition."""
from contextlib import closing
import numpy as np
import pandas as pd
import streamlit as st
from src.data.db_connection import database_session

BANDS = ["0–<50 km", "50–<200 km", "200–<500 km", "500–<1,000 km", "1,000+ km"]
QUERY = """
SELECT i.order_id, i.order_item_id, i.purchase_date,
       i.seller_state AS origin, i.customer_state AS destination,
       CAST(ROUND(i.price * 100) AS SIGNED) AS merchandise,
       CAST(ROUND(i.freight_value * 100) AS SIGNED) AS freight,
       s.is_valid_seller_state_analysis AND c.is_valid_customer_state_analysis AS route_ok,
       s.is_valid_seller_distance_analysis AND c.is_valid_customer_distance_analysis AS distance_ok,
       s.reference_latitude AS lat1, s.reference_longitude AS lon1,
       c.reference_latitude AS lat2, c.reference_longitude AS lon2
FROM ecommerce_analytics.vw_order_item_details AS i
LEFT JOIN ecommerce_analytics.customers AS c ON c.customer_id = i.customer_id
LEFT JOIN ecommerce_analytics.sellers AS s ON s.seller_id = i.seller_id
WHERE i.order_status = 'delivered'
"""


def prepare(df):
    keys = ["order_id", "order_item_id"]
    required = keys + ["origin", "destination", "purchase_date", "merchandise", "freight", "route_ok"]
    if df.empty or df[required].isna().any().any() or df.duplicated(keys).any():
        raise ValueError("Check the item keys, geographic joins, dates and amounts.")
    df["purchase_date"] = pd.to_datetime(df.purchase_date)
    coords = ["lat1", "lon1", "lat2", "lon2"]
    lat1, lon1, lat2, lon2 = np.radians(df[coords].to_numpy(dtype=float)).T
    a = (np.sin((lat2-lat1)/2)**2
         + np.cos(lat1)*np.cos(lat2)*np.sin((lon2-lon1)/2)**2)
    valid = df.distance_ok.eq(1) & np.isfinite(a)
    df["km"] = np.where(valid, 12742 * np.arcsin(np.sqrt(np.clip(a, 0, 1))), np.nan)
    return df.drop(columns=keys + coords + ["distance_ok"])


@st.cache_data(ttl=600, show_spinner=False)
def load_geography():
    with database_session() as db, closing(db.cursor()) as cursor:
        cursor.execute(QUERY)
        df = pd.DataFrame.from_records(cursor.fetchall(), columns=cursor.column_names)
    return prepare(df)


def summarize(df):
    valid = df.loc[df.route_ok.eq(1)].copy()
    valid["trade"] = np.where(valid.origin.eq(valid.destination), "Intrastate", "Interstate")
    trade = valid.groupby("trade").freight.agg(["size", "mean"])
    routes = (valid.groupby(["origin", "destination", "trade"], as_index=False)
              .agg(items=("freight", "size"), merchandise=("merchandise", "sum"),
                   freight=("freight", "sum"))
              .sort_values("merchandise", ascending=False, kind="stable"))
    band = pd.cut(df.km, [0, 50, 200, 500, 1000, np.inf], right=False, labels=BANDS)
    distance = df.groupby(band, observed=True).freight.agg(["size", "mean"])
    return trade, routes, distance
