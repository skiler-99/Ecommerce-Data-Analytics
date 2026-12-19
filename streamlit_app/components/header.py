"""Shared presentation for all seven pages. No database or session state changes."""
from html import escape

import streamlit as st


def render_page_header(title: str, subtitle: str) -> None:
    """Keep the existing title/subtitle API and escape all interpolated text."""
    st.html("""
    <style>
    .olist-heading {
        border-left: .28rem solid #146c60;
        padding: .12rem 0 .12rem 1rem;
        margin: 0 0 .65rem;
    }
    .olist-heading h1 {
        color: #142f50;
        font-size: clamp(1.55rem, 2.5vw, 2.1rem);
        line-height: 1.18;
        padding: 0;
        margin: 0;
        font-weight: 730;
        letter-spacing: -.025em;
    }
    .olist-heading p {
        color: #485d70;
        font-size: .94rem;
        margin: .4rem 0 0;
        line-height: 1.5;
    }
    /* Optional styling only. If Streamlit changes selectors the widgets still work. */
    [data-testid="stMainBlockContainer"] { padding-top: 4.3rem; padding-bottom: 2rem; }
    [data-testid="stMain"] [data-testid="stMetric"] {
        background: white;
        border: 1px solid #d8e2e9;
        border-radius: .8rem;
        padding: .9rem 1rem;
        box-shadow: 0 2px 4px rgba(20,47,80,.035);
    }
    [data-testid="stMain"] [data-testid="stMetricLabel"] p { color: #42586c; }
    [data-testid="stMain"] [data-testid="stMetricValue"] {
        color: #11685c;
        font-size: clamp(1.35rem, 1.9vw, 1.96rem);
        font-weight: 650;
        font-variant-numeric: tabular-nums;
    }
    [data-testid="stMain"] [data-testid="stMetricValue"] > div {
        white-space: normal; overflow-wrap: anywhere; line-height: 1.25;
    }
    [data-testid="stMain"] [data-testid="stDownloadButton"] button {
        background: #146c60; color: white; border-color: #146c60;
    }
    [data-testid="stMain"] [data-testid="stDownloadButton"] button:hover {
        background: #0d534a; color: white;
    }
    [data-testid="stSidebar"] [data-testid="stPageLink"] a {
        white-space: normal; height: auto; min-height: 2rem;
    }
    </style>
    """ + f'<div class="olist-heading"><h1>{escape(title)}</h1><p>{escape(subtitle)}</p></div>')
