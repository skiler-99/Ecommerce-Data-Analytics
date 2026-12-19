"""Delivery performance and satisfaction by purchase date."""
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from mysql.connector import Error as MySQLError
from streamlit_app.components.header import render_page_header
from streamlit_app.services.logistics import load_logistics, summary, monthly_summary, review_groups

render_page_header(title="Logistics & Customer Satisfaction",
                   subtitle="Delivered orders by purchase date · Latest review per order")
with st.sidebar:
    st.subheader("Delivery filters")
    if st.button("Refresh delivery data"):
        load_logistics.clear()
    st.caption("Data is cached for 10 minutes.")
try:
    with st.spinner("Loading deliveries and reviews…"):
        data = load_logistics()
except MySQLError as err:
    st.error(f"MySQL error {err.errno}. Check read access to orders, customers and reviews.")
    st.stop()
except ValueError:
    st.error("Check database settings, order IDs, customer states and review scores.")
    st.stop()

first, last = data.purchase_date.min().date(), data.purchase_date.max().date()
with st.sidebar:
    start = st.date_input("Purchased from", first, min_value=first, max_value=last,
                          format="DD/MM/YYYY", key="delivery_start")
    end = st.date_input("Purchased through", last, min_value=first, max_value=last,
                        format="DD/MM/YYYY", key="delivery_end")
    state = st.selectbox("Customer state", ["All", *sorted(data.customer_state.unique())], key="delivery_state")
if start > end:
    st.info("Choose an end date on or after the start date.")
    st.stop()
mask = data.purchase_date.between(pd.Timestamp(start), pd.Timestamp(end))
if state != "All":
    mask &= data.customer_state.eq(state)
df = data.loc[mask]
if df.empty:
    st.info("No deliveries match this selection.")
    st.stop()

m = summary(df)
monthly = monthly_summary(df)
groups = review_groups(df)
teal, blue, red = "#146C60", "#3565A4", "#C05A49"
st.caption(f"{start:%d %b %Y} – {end:%d %b %Y} · {state} · {len(df):,} delivered orders")
cards = [("On-time delivery rate", "on_time_rate", ".2%"),
         ("Average review score", "average_score", ".2f"),
         ("Average delay when late (days)", "average_late_days", ".2f"),
         ("Average delivery days", "average_delivery_days", ".2f")]
for col, (name, key, fmt) in zip(st.columns(4), cards):
    col.metric(name, format(m[key], fmt) if pd.notna(m[key]) else "—", border=True)
st.caption(f"{m['eligible_orders']:,} eligible orders · {m['on_time_orders']:,} on time · "
           f"{m['late_orders']:,} late · {m['reviewed_orders']:,} reviewed ({m['review_coverage']:.2%} coverage)")


def show(chart):
    chart.update_layout(height=330, margin=dict(t=35, b=15, l=10, r=20),
                        legend=dict(orientation="h", y=-.23))
    st.plotly_chart(chart, width="stretch")


left, right = st.columns(2)
with left:
    st.subheader("Monthly on-time delivery")
    st.caption("Jan 2017–Aug 2018 by purchase month. The dashed line shows the full selection rate.")
    months = pd.period_range(max("2017-01", str(start)[:7]), min("2018-08", str(end)[:7]), freq="M")
    core = monthly.set_index("purchase_month").reindex(months.astype(str))
    if core.on_time_rate.notna().any():
        fig = go.Figure(go.Scatter(x=core.index.tolist(), y=core.on_time_rate.tolist(),
                        mode="lines+markers", line=dict(color=teal), connectgaps=False,
                        hovertemplate="%{x}<br>%{y:.2%} on time<extra></extra>"))
        fig.add_hline(y=m["on_time_rate"], line_dash="dot", line_color=blue)
        fig.update_xaxes(type="category", nticks=6)
        fig.update_yaxes(tickformat=".0%", range=[max(0, core.on_time_rate.min()-.05)
                            if core.on_time_rate.min() <= m["on_time_rate"] else max(0,m["on_time_rate"]-.05),1.02])
        show(fig)
    else:
        st.info("No eligible orders in the comparison period.")
with right:
    st.subheader("Customer review scores")
    st.caption("One score per reviewed order, including orders without an eligible delivery estimate.")
    if m["reviewed_orders"]:
        counts = df.review_score.value_counts().reindex(range(1, 6), fill_value=0)
        fig = go.Figure(go.Bar(x=counts.index.tolist(), y=counts.tolist(), marker_color=blue,
                               text=[f"{n:,}" for n in counts], textposition="outside", cliponaxis=False))
        fig.update_xaxes(type="category", title="Review score")
        fig.update_yaxes(range=[0, counts.max()*1.2], tickformat=",d")
        show(fig)
    else:
        st.info("No reviewed orders in this selection.")

st.divider()
st.caption("The comparisons below include reviewed orders with eligible delivery dates. A delivery on the estimated calendar day counts as on time.")
if groups.empty:
    st.info("No orders have both a review and an eligible delivery date.")
else:
    left, right = st.columns(2)
    with left:
        st.subheader("Review sentiment by delivery status")
        st.caption("Neutral scores (3) remain in the denominator.")
        fig = go.Figure()
        for key, label, color in [("positive","Positive (4–5)",teal),("negative","Negative (1–2)",red)]:
            fig.add_bar(name=label, x=groups.status.tolist(), y=groups[key].tolist(), marker_color=color,
                        text=[f"{v:.2%}" for v in groups[key]], textposition="outside", cliponaxis=False)
        fig.update_layout(barmode="group")
        fig.update_yaxes(range=[0,1.12], tickformat=".0%")
        show(fig)
    with right:
        st.subheader("Average score by delivery status")
        st.caption(" · ".join(f"{r.status}: {r.reviews:,} reviews" for r in groups.itertuples()))
        fig = go.Figure(go.Bar(x=groups.status.tolist(), y=groups.score.tolist(),
                        marker_color=[teal if k=="On-time" else red for k in groups.status],
                        text=[f"{v:.2f}" for v in groups.score], textposition="outside", cliponaxis=False))
        fig.update_yaxes(range=[0,5], dtick=1)
        show(fig)

st.caption("CSV includes all selected purchase months with deliveries. Rates are fractions. Blanks indicate unavailable measures.")
monthly["customer_state"] = state
monthly["filter_start"], monthly["filter_end"] = start, end
st.download_button("Download monthly logistics CSV", monthly.to_csv(index=False).encode("utf-8-sig"),
                   file_name=f"olist_logistics_{state}_{start}_{end}.csv", mime="text/csv")
