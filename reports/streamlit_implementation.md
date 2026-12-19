# Streamlit implementation

The Olist application serves five analytical pages, a record explorer and a snapshot validation page. Start with the [page guide](streamlit_dashboard_report.md) or inspect the [test evidence](streamlit_validation_report.md).

![Application architecture](../streamlit_app/diagrams/streamlit_architecture_final.png)

## Run locally

1. Use the project virtual environment and install the pinned dependencies with `python -m pip install -r requirements.txt`. The benchmark environment used Python 3.13.14, pandas 3.0.5 and Streamlit 1.68.0.
2. Prepare the existing MySQL 8 database and analytical views. The application reads from `ecommerce_analytics`. Set `DB_HOST`, `DB_NAME`, `DB_USER` and `DB_PASSWORD` in the local root `.env`. Port and connection timeout default to 3306 and 10 seconds. Keep credentials out of version control.
3. Confirm that `powerbi/data/rfm_segment_summary.csv` exists. The Phase 7 notebook produces this file. Refresh it separately if the source snapshot changes.
4. From the repository root, run `python -m streamlit run streamlit_app/app.py`. The working directory supplies the project imports and `.streamlit/config.toml`.

## Responsibilities and data grain

| Module or folder | Responsibility |
|---|---|
| streamlit_app/app.py | Register seven pages with st.navigation and display grouped sidebar links |
| streamlit_app/components/header.py | Escape heading text and apply shared page and metric styles |
| streamlit_app/pages | Collect page-specific filters, display KPIs, Plotly charts and downloads |
| streamlit_app/services | Read MySQL or the RFM snapshot, prepare records and calculate measures |
| src/data/db_connection.py | Load configuration and close each database session |
| src/analysis/extract_data.py | Read both analytical views and reconcile the historical snapshot |

The order view has one row per order. The item view uses the combination of order ID and item number. Customer frequency counts distinct delivered orders even when sellers share an order. Geography joins customer and seller records by ID. Logistics ranks reviews before joining them to orders. These choices avoid multiplying payments, orders or reviews across items.

## Cache and downloads

![Explorer cache and CSV flow](../streamlit_app/diagrams/streamlit_explorer_flow.png)

The app caches prepared data or validation results for 600 seconds. A page refresh clears its relevant entry. After changing the database snapshot, restart the app or refresh each affected service before comparing pages. Page filters apply to the loaded data. The fixed RFM snapshot is independent of these filters.

Explorer loads one of two predefined queries and retains MySQL decimal amounts for CSV output. It applies literal, case-insensitive search. The preview copies only the rows and columns shown. The download callback generates a UTF-8 CSV with BOM for all matches when clicked. Keep record-level exports with customer and order identifiers out of project documentation.

## Maintenance

Recheck the custom metric styling after Streamlit upgrades. The CSS uses Streamlit widget selectors that may change. Reconcile intentional data updates before revising fixed benchmarks. See the existing `reports/streamlit_performance_report.md` for the pre-optimization service timings.
