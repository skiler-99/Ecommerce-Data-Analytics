"""Sales and product analytics for the Olist marketplace."""
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from mysql.connector import Error as MySQLError

from streamlit_app.components.header import render_page_header
from streamlit_app.services.sales import (
    category_table, filter_items, fixed_comparison, growth, load_items, money
)

render_page_header(title="Sales & Product Analytics",
                   subtitle="Delivered items · Merchandise excludes freight")
with st.sidebar:
    st.subheader("Sales filters")
    if st.button("Refresh sales data"):
        load_items.clear()
    st.caption("Item data is cached for 10 minutes.")
try:
    with st.spinner("Loading delivered items…"):
        items = load_items()
except MySQLError as error:
    st.error(f"MySQL error {error.errno}. Check access to vw_order_item_details.")
    st.stop()
except ValueError:
    st.error("Check database settings, item keys, dates and prices in the item view.")
    st.stop()

with st.sidebar:
    # Full calendar years allow the selection of complete months at both boundaries.
    first = items.purchase_date.min().date().replace(month=1, day=1)
    last = items.purchase_date.max().date().replace(month=12, day=31)
    dates = st.date_input("Purchase dates", (first, last), min_value=first, max_value=last,
                          format="DD/MM/YYYY", key="sales_dates")
    state = st.selectbox("Customer state", ["All", *sorted(items.customer_state.unique())],
                         key="sales_state")
    category = st.selectbox("Product category", ["All", *sorted(items.category.unique())],
                            key="sales_category")
if len(dates) != 2:
    st.info("Choose both dates to update the page.")
    st.stop()
start, end = dates
base = filter_items(items, state, category)
selected = base.loc[base.purchase_date.between(pd.Timestamp(start), pd.Timestamp(end))]
st.caption(f"{start:%d %b %Y} – {end:%d %b %Y} · State: {state} · Category: {category}")
if selected.empty:
    st.info("No delivered items match this selection. Try a wider range or choose All.")
    st.stop()

total = selected.cents.sum()
metrics = [
    ("Merchandise value", f"R$ {money(total):,.2f}"),
    ("Average item value", f"R$ {money(total, len(selected)):,.2f}"),
    ("Participating products", f"{selected.product_id.nunique():,}"),
    ("Delivered items", f"{len(selected):,}"),
]
for col, (label, value) in zip(st.columns(4), metrics):
    col.metric(label, value, border=True)

table = category_table(selected)
excluded = selected.loc[~selected.eligible]
st.caption(f"Category ranking and table cover {len(selected)-len(excluded):,} items. "
           f"{len(excluded):,} items worth R$ {money(excluded.cents.sum()):,.2f} "
           "lack an eligible English category and remain in the totals above.")
blue, teal, red = "#3565A4", "#146C60", "#C05A49"


def draw(fig, height=330):
    fig.update_layout(height=height, margin=dict(l=5, r=15, t=25, b=5), showlegend=False)
    st.plotly_chart(fig, width="stretch")


if table.empty:
    st.info("There are no eligible English categories in this selection.")
else:
    left, right = st.columns(2)
    with left:
        st.subheader("Top categories by merchandise value")
        top = table.head(10).iloc[::-1]
        chart = go.Figure(go.Bar(y=top.category.tolist(), x=top.merchandise_brl.astype(float).tolist(),
                                 orientation="h", marker_color=blue,
                                 hovertemplate="%{y}<br>R$ %{x:,.2f}<extra></extra>"))
        chart.update_xaxes(tickprefix="R$ ", rangemode="tozero")
        chart.update_yaxes(automargin=True)
        draw(chart, 370)
    with right:
        st.subheader("Category performance")
        display = table.copy()
        for key in ("merchandise_brl", "average_item_brl"):
            display[key] = display[key].astype(float)
        st.dataframe(display, hide_index=True, width="stretch", height=315, column_config={
            "category": "Category", "products": "Products", "delivered_items": "Items",
            "merchandise_brl": st.column_config.NumberColumn("Value (R$)", format="%.2f"),
            "average_item_brl": st.column_config.NumberColumn("Avg. item (R$)", format="%.2f")})
        st.download_button("Download category CSV", table.to_csv(index=False).encode("utf-8-sig"),
                           file_name=f"olist_categories_{state}_{start}_{end}.csv", mime="text/csv")

left, right = st.columns(2)
with left:
    st.subheader("Monthly merchandise growth")
    st.caption("Complete selected months from Jan 2017 through Aug 2018. Months without a positive prior value are omitted.")
    rates = growth(selected, start, end)
    if rates.empty:
        st.info("Select two complete consecutive months with sales in the first month.")
    else:
        chart = go.Figure(go.Bar(x=rates.index.astype(str).tolist(), y=rates.tolist(),
                                 marker_color=[teal if x >= 0 else red for x in rates],
                                 hovertemplate="%{x}<br>%{y:.2%}<extra></extra>"))
        chart.update_yaxes(tickformat=".0%", zeroline=True)
        chart.update_xaxes(type="category", nticks=8)
        draw(chart)
with right:
    st.subheader("January–August merchandise value")
    st.caption("Fixed comparison for 2017 and 2018. State and category filters apply. The date filter is ignored here.")
    amounts = fixed_comparison(base)
    chart = go.Figure(go.Bar(x=["2017", "2018"], y=[float(x) for x in amounts],
                             marker_color=[blue, teal], text=[f"R$ {x:,.2f}" for x in amounts],
                             textposition="outside", cliponaxis=False,
                             hovertemplate="%{x}<br>R$ %{y:,.2f}<extra></extra>"))
    chart.update_xaxes(type="category")
    chart.update_yaxes(tickprefix="R$ ", range=[0, max(1, float(max(amounts))*1.25)])
    draw(chart)
