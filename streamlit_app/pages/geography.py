"""Trade routes and freight costs for delivered items."""
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from mysql.connector import Error as MySQLError
from streamlit_app.components.header import render_page_header
from streamlit_app.services.geography import load_geography, summarize

render_page_header(title="Geographical & Trade Analytics",
                   subtitle="Delivered items · Seller origin → customer destination")
with st.sidebar:
    st.subheader("Trade filters")
    if st.button("Refresh trade data"):
        load_geography.clear()
    st.caption("Trade data is cached for 10 minutes.")
try:
    with st.spinner("Loading routes and estimating distances…"):
        data = load_geography()
except MySQLError as exc:
    st.error(f"MySQL error {exc.errno}. Check read access to vw_order_item_details, customers and sellers.")
    st.stop()
except ValueError:
    st.error("Check the database configuration, item keys, amounts and geographic joins.")
    st.stop()

first, last = data.purchase_date.min().date(), data.purchase_date.max().date()
with st.sidebar:
    dates = st.date_input("Purchase dates", (first, last), min_value=first, max_value=last,
                          format="DD/MM/YYYY", key="geo_dates")
    dest = st.selectbox("Customer state", ["All", *sorted(data.destination.unique())], key="geo_dest")
    origin = st.selectbox("Seller state", ["All", *sorted(data.origin.unique())], key="geo_origin")
if len(dates) != 2:
    st.info("Select both dates.")
    st.stop()
start, end = dates
mask = data.purchase_date.between(pd.Timestamp(start), pd.Timestamp(end))
if dest != "All":
    mask &= data.destination.eq(dest)
if origin != "All":
    mask &= data.origin.eq(origin)
df = data.loc[mask]
if df.empty:
    st.info("No delivered items match these filters. Try a wider date range or another state.")
    st.stop()

trade, routes, bands = summarize(df)
counts = trade["size"]
inter = int(counts.get("Interstate", 0))
intra = int(counts.get("Intrastate", 0))
n = inter + intra
st.caption(f"{start:%d %b %Y} – {end:%d %b %Y} · {origin} → {dest} · {len(df):,} delivered items")
metrics = [
    ("Interstate items", f"{inter:,}"), ("Intrastate items", f"{intra:,}"),
    ("Interstate item share", f"{inter/n:.2%}" if n else "—"),
    ("Average freight per item", f"R$ {df.freight.mean()/100:,.2f}"),
]
for col, (name, value) in zip(st.columns(4), metrics):
    col.metric(name, value, border=True)
if n != len(df):
    st.caption(f"State comparisons cover {n:,} route-eligible items. Average freight includes all selected items.")

blue, teal = "#3565A4", "#146C60"


def bars(labels, amounts, colors, horizontal=False, height=310):
    labels, amounts = list(labels), list(amounts)
    text = [f"R$ {v:,.2f}" for v in amounts]
    trace = go.Bar(x=amounts if horizontal else labels, y=labels if horizontal else amounts,
                   orientation="h" if horizontal else "v", marker_color=colors,
                   text=text, textposition="outside", cliponaxis=False,
                   hovertemplate="%{text}<extra></extra>")
    fig = go.Figure(trace)
    fig.update_layout(height=height, margin=dict(t=25, b=5, l=5, r=20), showlegend=False)
    scale = dict(range=[0, max(1, max(amounts)*(1.55 if horizontal else 1.25))], tickprefix="R$ ")
    if horizontal:
        fig.update_xaxes(**scale)
        fig.update_yaxes(automargin=True, autorange="reversed")
    else:
        fig.update_yaxes(**scale)
        fig.update_xaxes(type="category", automargin=True)
    st.plotly_chart(fig, width="stretch")


left, right = st.columns(2)
with left:
    st.subheader("Average freight by trade type")
    means = trade["mean"] / 100
    if n:
        if len(means) == 2 and means["Intrastate"] > 0:
            gap = means["Interstate"] / means["Intrastate"] - 1
            st.caption(f"Interstate freight relative to intrastate freight · {gap:+.1%} for this selection")
        else:
            st.caption("Select both trade types with positive intrastate freight to compare rates.")
        bars(means.index, means, [teal if t == "Interstate" else blue for t in means.index], True)
    else:
        st.info("No eligible state pairs.")
with right:
    st.subheader("Average freight by estimated distance")
    eligible = int(df.km.count())
    if eligible:
        st.caption(f"{eligible:,} eligible items · {eligible/len(df):.2%} coverage · Mean distance {df.km.mean():,.2f} km")
        bars(bands.index, bands["mean"] / 100, teal)
    else:
        st.info("No eligible distances in this selection.")
    st.caption("Straight-line estimates between ZIP reference points. Road distances may differ.")

st.subheader("Top interstate routes by merchandise value")
top = routes.loc[routes.trade.eq("Interstate")].head(10)
if top.empty:
    st.info("No interstate routes match the selection.")
else:
    bars(top.origin + " → " + top.destination, top.merchandise / 100, blue, True, max(180, len(top)*39))
if not routes.empty:
    st.subheader("All selected routes")
    export = routes.copy()
    for field in ("merchandise", "freight"):
        export[field + "_brl"] = export.pop(field).map(lambda c: f"{c//100}.{c%100:02d}")
    st.dataframe(export, hide_index=True, width="stretch", height=260)
    st.download_button("Download selected routes CSV", export.to_csv(index=False).encode("utf-8-sig"),
                       file_name=f"olist_routes_{origin}_{dest}_{start}_{end}.csv", mime="text/csv")
