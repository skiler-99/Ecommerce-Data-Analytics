"""Inspect and export order or item records using the existing read-only views."""
import streamlit as st
from mysql.connector import Error as MySQLError

from streamlit_app.components.header import render_page_header
from streamlit_app.services.explorer import QUERIES, export_csv, load_view, select_rows

render_page_header(title="Data Explorer", subtitle="Search order records and export a filtered CSV")
dataset = st.radio("Dataset", list(QUERIES), horizontal=True, key="explorer_dataset")
items = dataset == "Order items"
prefix = "explorer_items_" if items else "explorer_orders_"
with st.sidebar:
    st.subheader("Explorer filters")
    if st.button("Refresh dataset"):
        load_view.clear(dataset)
    st.caption("Each dataset is cached for 10 minutes.")

try:
    with st.spinner("Reading the selected MySQL view…"):
        data = load_view(dataset)
except MySQLError as exc:
    st.error(f"MySQL error {exc.errno}. Check read access to the analytical views.")
    st.stop()
except ValueError:
    st.error("Check database settings, purchase dates and unique row identifiers.")
    st.stop()

first, last = data.purchase_date.min().date(), data.purchase_date.max().date()
fields = {"order_status": "Order status", "customer_state": "Customer state"}
if items:
    fields.update(seller_state="Seller state", category="English category")


def reset_filters():
    for name in ["start", "end", "search", "columns", *fields]:
        st.session_state.pop(prefix + name, None)


with st.sidebar:
    st.button("Reset filters and columns", on_click=reset_filters, key=prefix+"reset")
    start = st.date_input("Purchased from", first, min_value=first, max_value=last,
                          format="DD/MM/YYYY", key=prefix+"start")
    end = st.date_input("Purchased through", last, min_value=first, max_value=last,
                        format="DD/MM/YYYY", key=prefix+"end")
    filters = {field: st.selectbox(label, ["All", *sorted(data[field].dropna().unique())],
                                   key=prefix+field) for field, label in fields.items()}

if start > end:
    st.info("Choose an end date on or after the start date.")
    st.stop()

if items:
    st.caption("One row per order item. Orders without items are absent. Categories use the English names from MySQL.")
else:
    st.caption("One row per order. Orders without items are included. Blank financial fields indicate missing values.")
term = st.text_input("Search IDs or category" if items else "Search order or customer IDs",
                     placeholder="Enter a full or partial value", key=prefix+"search", max_chars=100)
rows = select_rows(data, start, end, filters, term)
delivered = rows.order_status.eq("delivered")
value = sum(rows.loc[delivered, "merchandise_brl"].dropna())
a, b, c, d = st.columns(4)
a.metric("Matching rows", f"{len(rows):,}", border=True)
b.metric("Distinct orders", f"{rows.order_id.nunique():,}", border=True)
c.metric("Delivered items" if items else "Delivered orders", f"{delivered.sum():,}", border=True)
d.metric("Delivered merchandise", f"R$ {value:,.2f}", border=True)
if rows.empty:
    st.info("No matching rows. Clear the search or reset the sidebar filters.")
    st.stop()
st.caption("Matching rows include every selected status. The last two cards count only delivered records.")
with st.expander("Choose columns for preview and download"):
    columns = st.multiselect("Columns", list(data.columns), default=list(data.columns), key=prefix+"columns")
if not columns:
    st.info("Choose at least one column.")
    st.stop()
limit = st.selectbox("Preview rows", [100, 500, 1000], key="explorer_preview")
preview = rows.head(limit).loc[:, columns].copy()
config = {"purchase_date": st.column_config.DateColumn("Purchase date", format="DD/MM/YYYY")}
for col in columns:
    if col.endswith("_brl"):
        preview[col] = preview[col].astype(float)
        config[col] = st.column_config.NumberColumn(col[:-4].replace("_", " ").title()+" (R$)", format="%.2f")
st.dataframe(preview, column_config=config, hide_index=True, width="stretch", height=410)
st.caption(f"Showing {len(preview):,} of {len(rows):,} rows. The button below exports all matches in the selected columns. Table sorting affects the preview only.")
# Pass the function itself so Streamlit serializes only on download.
# Capture the preview's selection without reading session state in the worker.
def make_download(frame, fields):
    def build_download():
        return export_csv(frame, list(fields))
    return build_download


st.download_button(
    f"Download {len(rows):,} rows as CSV",
    data=make_download(rows, tuple(columns)),
    file_name=f"olist_{dataset.lower().replace(' ', '_')}_{start}_{end}.csv",
    mime="text/csv",
    key=prefix+"download",
    on_click="ignore",
)
