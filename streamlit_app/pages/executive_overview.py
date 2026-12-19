"""Executive Overview dashboard for Olist Analytics Platform."""

import plotly.graph_objects as go
import streamlit as st
from mysql.connector import Error as MySQLError

from streamlit_app.components.header import render_page_header

from streamlit_app.services.overview import (
    breakdowns,
    load_orders,
    select_orders,
    summarize,
)


# =========================================================
# PAGE HEADER
# =========================================================

render_page_header(
    title="Executive Overview",
    subtitle="Olist Marketplace · Sales and customers by purchase date",
)


# =========================================================
# SIDEBAR CONTROLS
# =========================================================

with st.sidebar:

    st.subheader("Overview filters")

    if st.button("Refresh overview data"):
        load_orders.clear()

    st.caption("Order data is cached for 10 minutes.")


# =========================================================
# LOAD DATABASE DATA
# =========================================================

try:

    with st.spinner("Loading order data..."):
        orders = load_orders()

except MySQLError as exc:

    st.error(
        f"MySQL error {exc.errno}. "
        "Check access to vw_order_financials."
    )
    st.stop()

except ValueError:

    st.error(
        "Check database configuration, "
        "order IDs and purchase dates."
    )
    st.stop()


# =========================================================
# INTERACTIVE FILTERS
# =========================================================

first = orders.purchase_date.min().date()
last = orders.purchase_date.max().date()

with st.sidebar:

    dates = st.date_input(
        "Purchase dates",
        value=(first, last),
        min_value=first,
        max_value=last,
        format="DD/MM/YYYY"
    )

    state = st.selectbox(
        "Customer state",
        ["All", *sorted(orders.customer_state.unique())]
    )


if len(dates) != 2:

    st.info("Select both a start and end date.")
    st.stop()


start, end = dates

selected = select_orders(
    orders,
    start,
    end,
    state
)


if selected.empty:

    st.info(
        "No orders match these filters. "
        "Try a wider date range or select All."
    )
    st.stop()


# =========================================================
# CALCULATE BUSINESS KPIs
# =========================================================

try:

    metrics, delivered = summarize(selected)

except ValueError as exc:

    st.error(str(exc))
    st.stop()


st.caption(
    f"{start:%d %b %Y} – {end:%d %b %Y} · "
    f"{state} · {len(selected):,} total orders"
)


# =========================================================
# KPI CARDS
# =========================================================

for index, (label, value) in enumerate(metrics.items()):

    if index % 3 == 0:
        row = st.columns(3)

    row[index % 3].metric(
        label=label,
        value=value,
        border=True
    )


st.caption(
    "Repeat customers have at least two delivered orders "
    "within the selection. Delivered order share includes "
    "all selected orders in its denominator."
)


if delivered.empty:

    st.info(
        "No delivered orders in this selection. "
        "Undefined metrics appear as —."
    )
    st.stop()


# =========================================================
# ANALYTICAL AGGREGATIONS
# =========================================================

monthly, states = breakdowns(
    delivered,
    start,
    end
)


# Comparable reporting period
# Consistent with SQL, Python EDA and Power BI

core_monthly = monthly.loc["2017-01":"2018-08"]


# Monthly delivered order counts

monthly_orders = (
    delivered.groupby(
        delivered["purchase_date"].dt.to_period("M")
    )
    .size()
)

monthly_orders.index = monthly_orders.index.astype(str)

monthly_orders = monthly_orders.reindex(
    core_monthly.index,
    fill_value=0
)


# =========================================================
# CHART LAYOUT
# =========================================================

left, right = st.columns([3, 2])


# =========================================================
# MONTHLY MERCHANDISE VALUE
# =========================================================

with left:

    st.subheader("Monthly merchandise value")

    if core_monthly.empty:

        st.info(
            "The selected dates fall outside the "
            "comparable reporting period."
        )

    else:

        trend = go.Figure()

        trend.add_trace(
            go.Scatter(
                x=core_monthly.index.tolist(),
                y=core_monthly.astype(float).tolist(),
                mode="lines+markers",
                line=dict(
                    color="#146C60",
                    width=3
                ),
                marker=dict(
                    size=7,
                    color="#146C60"
                ),
                hovertemplate=(
                    "<b>%{x}</b><br>"
                    "Merchandise Value: R$ %{y:,.2f}"
                    "<extra></extra>"
                )
            )
        )

        trend.update_xaxes(
            type="category",
            nticks=8,
            title=None,
            showgrid=False
        )

        trend.update_yaxes(
            tickprefix="R$ ",
            rangemode="tozero",
            title=None
        )

        trend.update_layout(
            height=350,
            margin=dict(
                l=5,
                r=10,
                t=15,
                b=5
            ),
            hovermode="x unified",
            showlegend=False,
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)"
        )

        st.plotly_chart(
            trend,
            width="stretch"
        )

    st.caption(
        "Comparable reporting period · Jan 2017–Aug 2018 "
        "· Subject to selected date filters"
    )


# =========================================================
# ADAPTIVE CUSTOMER STATE VISUALIZATION
# =========================================================

with right:

    # -----------------------------------------------------
    # ALL STATES SELECTED
    # -----------------------------------------------------

    if state == "All":

        st.subheader("Top customer states")

        top = states.head(5).iloc[::-1]

        chart = go.Figure()

        chart.add_trace(
            go.Bar(
                x=top.astype(float).tolist(),
                y=top.index.tolist(),
                orientation="h",
                marker_color="#3565A4",
                text=[
                    f"R$ {float(value):,.2f}"
                    for value in top
                ],
                textposition="outside",
                cliponaxis=False,
                hovertemplate=(
                    "<b>%{y}</b><br>"
                    "Merchandise Value: R$ %{x:,.2f}"
                    "<extra></extra>"
                )
            )
        )

        chart.update_xaxes(
            tickprefix="R$ ",
            rangemode="tozero",
            title=None,
            range=[
                0,
                max(float(top.max()) * 1.45, 1)
            ]
        )

        chart.update_yaxes(
            title=None
        )

        chart.update_layout(
            height=350,
            margin=dict(
                l=5,
                r=20,
                t=15,
                b=5
            ),
            showlegend=False,
            bargap=0.30,
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)"
        )

        st.plotly_chart(
            chart,
            width="stretch"
        )

        st.caption(
            "Ranked by delivered merchandise value, "
            "excluding freight."
        )

    # -----------------------------------------------------
    # INDIVIDUAL STATE SELECTED
    # -----------------------------------------------------

    else:

        st.subheader(f"Monthly delivered orders · {state}")

        if monthly_orders.empty:

            st.info(
                "The selected dates fall outside the "
                "comparable reporting period."
            )

        else:

            order_chart = go.Figure()

            order_chart.add_trace(
                go.Bar(
                    x=monthly_orders.index.tolist(),
                    y=monthly_orders.tolist(),
                    marker_color="#3565A4",
                    hovertemplate=(
                        "<b>%{x}</b><br>"
                        "Delivered Orders: %{y:,}"
                        "<extra></extra>"
                    )
                )
            )

            order_chart.update_xaxes(
                type="category",
                nticks=6,
                title=None,
                showgrid=False
            )

            order_chart.update_yaxes(
                rangemode="tozero",
                title=None,
                tickformat=",d"
            )

            order_chart.update_layout(
                height=350,
                margin=dict(
                    l=5,
                    r=10,
                    t=15,
                    b=5
                ),
                showlegend=False,
                bargap=0.25,
                plot_bgcolor="rgba(0,0,0,0)",
                paper_bgcolor="rgba(0,0,0,0)"
            )

            st.plotly_chart(
                order_chart,
                width="stretch"
            )

        st.caption(
            "Monthly delivered orders by purchase date "
            "· Jan 2017–Aug 2018"
        )


# =========================================================
# CSV EXPORT
# =========================================================

st.divider()

st.subheader("Download report")

st.caption(
    "Export monthly merchandise value for the complete "
    "selected date range, including months outside "
    "the comparable reporting period."
)


export = (
    monthly
    .rename("merchandise_value_brl")
    .rename_axis("purchase_month")
    .reset_index()
)


export["customer_state"] = state
export["filter_start"] = start
export["filter_end"] = end


st.download_button(
    label="Download monthly sales CSV",
    data=export.to_csv(
        index=False
    ).encode("utf-8-sig"),
    file_name=f"olist_monthly_{state}_{start}_{end}.csv",
    mime="text/csv",
    icon=":material/download:"
)