"""Reusable application page headers."""

import streamlit as st


def render_page_header(title: str, subtitle: str) -> None:
    """Display a consistent page header."""

    st.title(title)
    st.caption(subtitle)
    st.divider()