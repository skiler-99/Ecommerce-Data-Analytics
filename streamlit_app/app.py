"""Main entry point for the Olist Analytics Platform."""

import streamlit as st


# Global application configuration
st.set_page_config(
    page_title="Olist Analytics Platform",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


# Register application pages
executive_overview = st.Page(
    "pages/executive_overview.py",
    title="Executive Overview",
    icon=":material/dashboard:",
    default=True
)

data_validation = st.Page(
    "pages/data_validation.py",
    title="Data Validation",
    icon=":material/verified:"
)


# Register navigation without automatic sidebar rendering
navigation = st.navigation(
    [executive_overview, data_validation],
    position="hidden"
)


# Custom sidebar navigation
with st.sidebar:

    st.title("Olist Analytics")

    st.caption("E-Commerce Sales Analytics Platform")

    st.divider()

    st.caption("ANALYTICS")

    st.page_link(executive_overview)

    st.caption("DATA MANAGEMENT")

    st.page_link(data_validation)

    st.divider()

    st.caption("Version 1.0 · Development")


# Execute selected page
navigation.run()