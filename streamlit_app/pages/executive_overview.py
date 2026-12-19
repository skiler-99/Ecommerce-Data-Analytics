"""Executive overview dashboard."""

import streamlit as st

from streamlit_app.components.header import render_page_header


render_page_header(
    title="Executive Overview",
    subtitle=(
        "Olist Marketplace | Business performance "
        "and key performance indicators"
    )
)


st.info("Executive analytics dashboard is under development.")