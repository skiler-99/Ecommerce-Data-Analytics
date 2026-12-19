"""Customer and seller activity with a fixed historical RFM reference."""
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from mysql.connector import Error as MySQLError

from streamlit_app.components.header import render_page_header
from streamlit_app.services.customer_seller import load_activity, read_segments, summarize

render_page_header(title="Customer & Seller Analytics",
                   subtitle="Delivered orders · Customer activity and seller concentration")
with st.sidebar:
    st.subheader("Customer & seller filters")
    if st.button("Refresh customer and seller data"):
        load_activity.clear()
    st.caption("Activity is cached for 10 minutes. RFM uses the full historical snapshot.")
try:
    with st.spinner("Loading delivered orders by seller…"):
        data = load_activity()
except MySQLError as exc:
    st.error(f"MySQL error {exc.errno}. Check access to vw_order_item_details.")
    st.stop()
except ValueError:
    st.error("Check database settings and the delivered item view for missing values.")
    st.stop()

first, last = data.purchase_date.min().date(), data.purchase_date.max().date()
with st.sidebar:
    dates = st.date_input("Purchase dates", (first, last), min_value=first, max_value=last,
                          format="DD/MM/YYYY", key="cs_dates")
    state = st.selectbox("Customer state", ["All", *sorted(data.customer_state.unique())], key="cs_state")
if len(dates) != 2:
    st.info("Select both dates.")
    st.stop()

start, end = dates
mask = data.purchase_date.between(pd.Timestamp(start), pd.Timestamp(end))
if state != "All":
    mask &= data.customer_state.eq(state)
selected = data.loc[mask]
blue, teal = "#3565A4", "#146C60"


def draw(trace, height=340, **axes):
    fig = go.Figure(trace)
    fig.update_layout(height=height, margin=dict(l=8, r=20, t=10, b=10), **axes)
    st.plotly_chart(fig, width="stretch")


st.caption(f"{start:%d %b %Y} – {end:%d %b %Y} · Customer state: {state}")
if selected.empty:
    st.info("No delivered orders match this selection. The historical snapshot below stays fixed.")
else:
    buyers, repeats, ranked, threshold = summarize(selected)
    metrics = [("Purchasing customers", f"{buyers:,}"), ("Repeat customers", f"{repeats:,}"),
               ("Participating sellers", f"{len(ranked):,}"), ("Repeat purchase rate", f"{repeats/buyers:.2%}")]
    for col, (label, value) in zip(st.columns(4), metrics):
        col.metric(label, value, border=True)
    st.caption("Repeat customers placed at least two distinct delivered orders in the selection. "
               "An order with several sellers counts once for the buyer.")
    left, right = st.columns([3, 2])
    with left:
        st.subheader("Top sellers by merchandise value")
        top = ranked.head(10).iloc[::-1]
        labels = [f"#{r.rank} · {r.seller_id[:8]}" for r in top.itertuples()]
        draw(go.Bar(x=(top.cents / 100).tolist(), y=labels, orientation="h",
                    customdata=top.seller_id.tolist(), marker_color=blue,
                    hovertemplate="%{customdata}<br>R$ %{x:,.2f}<extra></extra>"),
             xaxis=dict(tickprefix="R$ ", rangemode="tozero"), yaxis=dict(automargin=True))
        total = int(ranked.cents.sum())
        if total:
            st.caption(f"Top {len(top)} sellers account for {top.cents.sum()/total:.2%} of merchandise value.")
    with right:
        st.subheader("Customer purchase behaviour")
        draw(go.Pie(labels=["One-time", "Repeat"], values=[buyers-repeats, repeats],
                    marker=dict(colors=[blue, teal]), hole=.65, sort=False, textinfo="percent",
                    hovertemplate="%{label}: %{value:,}<extra></extra>"),
             legend=dict(orientation="h", y=-.05))
        st.caption(f"{buyers-repeats:,} one-time customers · {repeats:,} repeat customers")
    st.subheader("Seller concentration")
    if threshold:
        st.caption(f"The top {threshold:,} sellers ({threshold/len(ranked):.2%}) account for at least 80% of merchandise value.")
        fig = go.Figure(go.Scatter(x=[0]+ranked.seller_share.tolist(), y=[0]+ranked.value_share.tolist(),
                                   mode="lines", line=dict(color=teal, width=3),
                                   hovertemplate="Top %{x:.2%} of sellers<br>%{y:.2%} of value<extra></extra>"))
        fig.add_hline(y=.8, line_dash="dot", line_color="#C05A49")
        fig.add_vline(x=threshold/len(ranked), line_dash="dot", line_color=blue)
        fig.update_xaxes(title="Cumulative seller share", range=[0,1], tickformat=".0%")
        fig.update_yaxes(title="Cumulative merchandise share", range=[0,1.02], tickformat=".0%")
        fig.update_layout(height=300, margin=dict(t=10,b=8,l=8,r=15))
        st.plotly_chart(fig, width="stretch")
    else:
        st.info("Concentration is undefined when merchandise value is zero.")
    export = ranked.copy()
    export["merchandise_brl"] = export.pop("cents").map(lambda n: f"{n//100}.{n%100:02d}")
    export = export.rename(columns={"seller_share":"cumulative_seller_share",
                                    "value_share":"cumulative_merchandise_share"})
    if not total:
        export["cumulative_merchandise_share"] = None
    st.download_button("Download seller rankings CSV", export.to_csv(index=False).encode("utf-8-sig"),
                       file_name=f"olist_sellers_{state}_{start}_{end}.csv", mime="text/csv")

st.divider()
st.subheader("RFM customer segments")
st.caption("Fixed historical snapshot · All 93,358 purchasing customers · Date and state filters do not apply.")
try:
    segments = read_segments()
except (OSError, ValueError, KeyError, TypeError):
    st.warning("Check powerbi/data/rfm_segment_summary.csv for seven segments, 93,358 customers and 96,478 delivered orders.")
else:
    draw(go.Bar(x=segments.customers.tolist(), y=segments.customer_segment.tolist(),
                orientation="h", marker_color=teal, text=[f"{n:,}" for n in segments.customers],
                textposition="outside", cliponaxis=False,
                hovertemplate="%{y}<br>%{x:,} customers<extra></extra>"),
         yaxis=dict(automargin=True), xaxis=dict(range=[0, int(segments.customers.max())*1.22]))
