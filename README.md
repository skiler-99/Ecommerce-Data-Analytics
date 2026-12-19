# Olist E-Commerce Analytics

**Where should a marketplace investigate poor customer reviews first?** In the Brazilian Olist dataset, late deliveries accounted for **6.66% of reviewed orders with eligible delivery dates** and **32.46% of their negative reviews**. The analysis traces this difference from order records in MySQL to dashboards in Power BI and Streamlit.

[Business recommendations](reports/business_insights_and_recommendations.md) · [Dashboard gallery](#dashboard-gallery) · [Architecture](#architecture) · [Run locally](#run-locally) · [Validation](#validation)

![Streamlit executive overview showing delivered merchandise, customers, monthly sales and leading customer states](streamlit_app/screenshots/executive_overview.png)

| Delivered merchandise | Delivered orders | Purchasing customers | On-time delivery |
| ---: | ---: | ---: | ---: |
| R$ 13,221,498.11 | 96,478 | 93,358 | 93.23% |

The snapshot covers purchases from 4 September 2016 to 17 October 2018. Merchandise is the sum of delivered item prices, excluding freight. On-time delivery uses the 96,470 delivered orders with eligible dates. See [KPI definitions](reports/kpi_definitions.md) for population and filter rules.

## Business findings

| Question | Evidence | Recommended next step |
| --- | --- | --- |
| Where did delivery reliability fall? | The March 2018 purchase cohort accounted for 7.26% of eligible orders and 20.32% of late orders. Late deliveries averaged 2.27 stars versus 4.29 for on-time deliveries. | Compare seller handoff and carrier transit times on the same routes in February, March and April. |
| What drove sales growth? | From January–August 2017 to the same months in 2018, merchandise grew 141.13%, delivered orders grew 139.94% and average order value grew 0.49%. | Plan dispatch capacity around order volume and monitor late deliveries during peaks. |
| How often did customers return? | 2,801 of 93,358 buyers placed multiple delivered orders. Buyers entering near the end had less time to return. | Give each cohort 90 days of follow-up before comparing repeat purchases. |
| How concentrated were sales? | The top 533 of 2,970 participating sellers accounted for 80.02% of merchandise. | Check which high-value categories depend on products with only one seller. |
| Where was freight higher? | Interstate items represented 63.82% of delivered items. Mean freight was R$ 23.63 per interstate item and R$ 13.45 per same-state item. | Compare equivalent products, destinations and order sizes before testing alternative fulfilment options. |

The opening comparison uses 6,381 late orders among 95,824 reviewed orders with eligible dates. Of 12,272 ratings of one or two stars, 3,983 came from late orders. Most negative reviews still came from on-time orders. These historical associations motivate further investigation and cannot establish the impact of an intervention.

[SQL business analysis](reports/business_analytics_report.md) · [Python statistical analysis](reports/python_eda_report.md) · [Proposed tests and decision metrics](reports/business_insights_and_recommendations.md)

## Dashboard gallery

Power BI presents five report pages using 50 DAX measures. Streamlit adds a searchable Data Explorer and a snapshot validation page. Select a preview below to inspect the corresponding screenshot.

| Business question | Power BI | Streamlit |
| --- | --- | --- |
| How are sales and customers changing? | [Executive overview](powerbi/Screenshots/executive_overview.png) | [Overview](streamlit_app/screenshots/executive_overview.png) |
| Which categories lead sales? | [Sales and products](powerbi/Screenshots/sales_product_analytics.png) | [Category ranking and growth](streamlit_app/screenshots/sales_product_analytics.png) |
| Who buys and who sells? | [Customers and sellers](powerbi/Screenshots/customer_seller_analytics.png) | [Repeat purchases and seller concentration](streamlit_app/screenshots/customer_seller_analytics.png) |
| How do goods move between states? | [Geography and trade](powerbi/Screenshots/geographical_trade_analytics.png) | [Routes and freight](streamlit_app/screenshots/geographical_trade_analytics.png) |
| How does delivery relate to ratings? | [Logistics and satisfaction](powerbi/Screenshots/logistics_customer_satisfaction.png) | [Delivery and reviews](streamlit_app/screenshots/logistics_customer_satisfaction.png) |

![Power BI logistics and customer satisfaction report](powerbi/Screenshots/logistics_customer_satisfaction.png)

**Try a reproducible filter in Streamlit.** Open Data Explorer, select [Orders](streamlit_app/screenshots/data_explorer_orders.png), keep the full date range, set status to `delivered` and customer state to `SP`. The result should contain **40,501 orders** and **R$ 5,067,633.16** in merchandise. The CSV includes all matching records in the selected columns, even with a 100-row preview. Switch to [Order items](streamlit_app/screenshots/data_explorer_items.png) for seller and category filters.

[Power BI page guide](reports/powerbi_dashboard_report.md) · [Streamlit page guide](reports/streamlit_dashboard_report.md) · [Data Validation preview](streamlit_app/screenshots/data_validation.png)

## Architecture

![Nine source CSVs pass through Python checks into MySQL. SQL, Python, Power BI and Streamlit use the database. Python also supplies a customer segment file to both dashboards.](diagrams/platform_architecture.png)

| Stage | Implementation | Evidence |
| --- | --- | --- |
| 1. Project setup | Git, a Python virtual environment and local database configuration | [Dependencies](requirements.txt) · [Configuration template](.env.example) |
| 2. Data understanding | Profile nine files, inspect keys and assess missing values | [Profiling notebook](notebooks/01_data_understanding.ipynb) · [Quality report](reports/data_quality_report.md) |
| 3. Cleaning and enrichment | Normalise locations, enrich category names and preserve eligibility flags | [Cleaning notebook](notebooks/02_data_cleaning.ipynb) · [Cleaning decisions](reports/data_cleaning_report.md) |
| 4. Export and verification | Reload processed CSVs and verify 194 column definitions across ten tables | [Processed schema](reports/processed_schema.md) · [Metadata](reports/processed_schema_metadata.csv) |
| 5. MySQL implementation | Load 1,308,108 records, verify integrity and index the underlying tables and create analytical views | [Database implementation](reports/database_implementation.md) · [View definitions](sql/05_create_views.sql) |
| 6. Business analysis | Run nine SQL analyses covering orders, products, customers, sellers, geography, logistics, payments and satisfaction | [SQL scripts](sql/analytics/) |
| 7. Python analysis | Use pandas and SciPy for customer segmentation, seller concentration, Mann–Whitney U and Spearman tests | [EDA notebook](notebooks/03_exploratory_data_analysis.ipynb) |
| 8. Power BI | Transform data with Power Query and model orders and items as separate facts | [Semantic model](powerbi/diagrams/powerbi_semantic_model.png) · [DAX inventory](powerbi/validation/dax_measure_inventory.csv) |
| 9. Streamlit | Serve seven pages with cached MySQL reads, Plotly charts and filtered downloads | [Entry point](streamlit_app/app.py) · [Application design](streamlit_app/diagrams/streamlit_architecture_final.png) |

### Why two analytical views?

One order can contain several items. Joining an order payment to every item and summing it would count that payment multiple times. The order view keeps one row per order. The item view keeps one row per order and item ID pair.

![Order and item views reconcile to the same delivered merchandise value](diagrams/order_item_reconciliation.png)

Of 99,441 orders, 98,666 have item rows. None of the 775 orders without items were delivered. The two views agree on delivered merchandise while retaining different denominators for the R$ 137.04 average order and R$ 119.98 average item.

[Data model](reports/data_model.md) · [Data dictionary](reports/data_dictionary.md) · [Editable platform diagram](diagrams/platform_architecture.mmd) · [Editable reconciliation diagram](diagrams/order_item_reconciliation.mmd)

## Run locally

The documented environment uses Windows, PowerShell, Python 3.13, MySQL Server 8.0 and VS Code with Jupyter. Power BI Desktop is optional for running Streamlit. Commands below run from the repository root unless cloning.

**Already configured?** With MySQL running, the populated database and views available, local credentials configured and the historical segment CSV present, run these commands.

```powershell
.\.venv\Scripts\Activate.ps1
python -m streamlit run streamlit_app/app.py
```

<details>
<summary><strong>Fresh installation from GitHub</strong></summary>

### 1. Prepare the environment

```powershell
git clone https://github.com/skiler-99/Ecommerce-Data-Analytics.git
Set-Location Ecommerce-Data-Analytics
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip check
```

### 2. Download and process the data

Download the [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) and place the nine original CSVs directly under `data/raw/`. Alternatively, configure the Kaggle CLI and run the following command.

```powershell
kaggle datasets download -d olistbr/brazilian-ecommerce -p data/raw --unzip
```

Select the project virtual environment as the Jupyter kernel. Run [01 Data understanding](notebooks/01_data_understanding.ipynb) and then [02 Data cleaning](notebooks/02_data_cleaning.ipynb) from start to finish. Confirm the round-trip checks pass and ten CSVs exist under `data/processed/`.

### 3. Create the database and application account

Start MySQL Server. On a fresh instance, use an administrative connection in MySQL Workbench to run [01 Create database](sql/01_create_database.sql), [02 Create tables](sql/02_create_tables.sql) and [06 Create database user](sql/06_create_database_user.sql) in that order. Follow the account script's instructions and keep the generated password private.

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

Edit the local `.env` file. The documented configuration uses `DB_HOST=127.0.0.1`, `DB_PORT=3306`, `DB_NAME=ecommerce_analytics` and `DB_USER=ecommerce_app`. Set `DB_PASSWORD` locally. Keep credentials and raw data out of Git.

### 4. Load and verify the database

For a new database with ten empty tables, run each command after the previous check succeeds.

```powershell
python -m src.data.db_connection
python -m src.data.ingest_data --check
python -m src.data.ingest_data --dry-run
python -m src.data.ingest_data --pilot
python -m src.data.ingest_data --ingest
```

The pilot rolls back its inserts. The final command commits the validated load. **For populated tables, skip creation and ingestion** and run `python -m src.data.ingest_data --verify`.

Run the applicable post-load checks in [03 Validate database](sql/03_validate_database.sql). For the column audit, export its dynamic query result to `data/exports/database_nullability_audit.csv` and run `python -m scripts.verify_database_nullability`.

Use the administrative connection to create the two indexes from [04 Create indexes](sql/04_create_indexes.sql) and then the views from [05 Create views](sql/05_create_views.sql). The index script also contains benchmark queries. Select only the required sections and skip existing objects. Check Section 17 of the validation script and confirm the application account can read 99,441 order rows and 112,650 item rows.

### 5. Reproduce the analysis and segment snapshot

Run the [nine analysis scripts](sql/analytics/) in numerical order with the application account. For the EDA notebook, generate the complete city export independently of the Workbench row limit.

```powershell
python scripts/export_city_performance.py
```

The script prompts separately for the application password. Verify that `data/exports/customer_city_performance_full.csv` contains 4,171 state and city pairs for this snapshot. Reuse an existing verified export for the same snapshot.

Run [03 Exploratory data analysis](notebooks/03_exploratory_data_analysis.ipynb) with a fresh project kernel. Check the 20 extraction checks and 18 final analytical checks. The notebook exports [seven RFM segments](powerbi/data/rfm_segment_summary.csv) covering 93,358 customers. Recency, frequency and monetary value describe the full historical snapshot. A database refresh alone leaves the segment file unchanged.

### 6. Launch the application

```powershell
python -m streamlit run streamlit_app/app.py
```

Open the local URL printed by Streamlit. Visit **Data Validation** and check the historical totals before applying filters.

</details>

### Power BI Desktop

The local `powerbi/Ecommerce_Analytics.pbix` workbook is excluded from Git. The repository includes screenshots, the [model and refresh guide](reports/powerbi_implementation.md), measure inventory and [validation results](powerbi/validation/consolidated_kpi_validation.csv). If you have the workbook, configure the MySQL connection and the local RFM CSV path in Power Query before refreshing. Clear slicers before comparing full-history totals.

## Validation

| Check | Recorded result |
| --- | --- |
| Power BI | 25 of 25 validation checks passed |
| Streamlit | 20 of 20 snapshot checks and 20 of 20 Data Explorer checks passed |
| [Cross-platform comparison](reports/cross_platform_kpi_validation.csv) | 19 metrics matched across four platforms, five across three. The Power BI calendar count was model-specific. |
| [Service benchmarks](streamlit_app/performance/service_timings_20261219_063203_933740.csv) | All 24 repeated reads across eight services matched the first read. |

With the configured environment active, run the Explorer regression checks and optional benchmark.

```powershell
python -m streamlit_app.validate_explorer
python -m streamlit_app.benchmark_streamlit
```

In the recorded local run, the five analytical services took 1.91–3.11 seconds on first read. Their cached medians ranged from 0.90 to 45.58 milliseconds. These measurements exclude browser rendering and network transfer. The application caches data for ten minutes.

[Reconciliation method](reports/cross_platform_kpi_reconciliation.md) · [Streamlit implementation](reports/streamlit_implementation.md) · [Validation evidence](reports/streamlit_validation_report.md) · [Streamlit benchmarks](reports/streamlit_performance_report.md) · [Power BI performance](reports/powerbi_performance_report.md)

<details>
<summary><strong>MySQL performance and optional maintenance</strong></summary>

The [baseline](reports/database_performance_baseline.csv) and [two-index benchmark](reports/database_performance_after.csv) show a trade-off. Median date-range query time fell from 79.7 to 4.94 ms. Retrieving delivered orders slowed from 190 to 417 ms when MySQL selected a secondary index for a status matching about 97% of orders. These are warm-cache server measurements with five timed executions per query.

To reproduce the comparison on a fresh database, run `python -m scripts.benchmark_database --stage before` before creating the analytical indexes. Use `--stage after_a` after the date-first index and `--stage after` after both. Preserve the existing reports. To rebuild the schema documentation from current column metadata, run `python scripts/generate_processed_schema.py` and review the changes.

</details>

## Data and limitations

Olist provided the [original dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) under the terms listed on Kaggle. This independent educational project uses historical records. The source files, processed datasets, local exports and credentials are excluded from version control.

Category rankings exclude 1,537 delivered items without eligible English categories. Distance analysis covers 90,276 items with usable ZIP reference coordinates and estimates straight-line distance. Recorded freight represents customer charges. Profitability and actual transport costs cannot be calculated from these figures alone.
