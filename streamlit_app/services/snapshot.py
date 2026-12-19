"""Read the unfiltered Olist snapshot and cache only the validation summary."""
import streamlit as st

from src.analysis.extract_data import read_analytical_views, validate_analytical_views
from src.data.db_connection import database_session


@st.cache_data(ttl=600, show_spinner=False)
def load_snapshot_checks():
    with database_session() as connection:
        orders, items = read_analytical_views(connection)

    checks = validate_analytical_views(orders, items)
    # Keep currency precise and avoid mixed Decimal/integer columns in the UI.
    for column in ("Actual", "Expected"):
        checks[column] = checks[column].map(lambda value: f"{value:,}")
    return checks
