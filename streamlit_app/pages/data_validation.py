"""Run from the project root with python -m streamlit run streamlit_app/app.py."""
import streamlit as st
from mysql.connector import Error as MySQLError
from streamlit_app.components.header import render_page_header

from streamlit_app.services.snapshot import load_snapshot_checks

render_page_header(
    title="Data Validation",
    subtitle="Full historical snapshot · Results cached for 10 minutes"
)

if st.button("Refresh from MySQL"):
    load_snapshot_checks.clear()

try:
    with st.spinner("Reading both MySQL views and checking the Olist snapshot…"):
        checks = load_snapshot_checks()
except MySQLError as error:
    st.error(f"MySQL error {error.errno}. Check the server, account and access to both analytical views.")
    st.stop()
except (ValueError, TypeError, KeyError) as error:
    st.error("Configuration or snapshot validation failed.")
    st.code(str(error))
    st.stop()

st.success(f"{len(checks)} of {len(checks)} checks passed")
values = checks.set_index("Check")["Actual"]
labels = ["All orders", "All order items", "Delivered orders", "Delivered items"]
for column, label in zip(st.columns(len(labels)), labels):
    column.metric(
    label=label,
    value=values[label],
    border=True
    )

st.subheader("Snapshot comparison")
st.dataframe(checks, hide_index=True, width="stretch")
