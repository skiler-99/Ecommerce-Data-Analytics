# E-Commerce Data Analytics Platform

An end-to-end data analytics portfolio project based on the Brazilian E-Commerce Public Dataset by Olist. The platform is designed to turn raw marketplace data into validated relational datasets, SQL business analysis, Python analytics, interactive Power BI dashboards and a Streamlit application.

**Current status:** Data understanding, cleaning, enrichment, CSV export, MySQL database implementation, post-ingestion integrity validation, index optimization and analytical SQL views are completed. Phase 5 documentation and version control are being finalized. SQL business analytics is the next implementation phase.

## Project objectives

- Build a reproducible data preparation pipeline that preserves source records and monetary values.
- Model orders, products, customers, sellers, payments, reviews and geographical references at their correct analytical granularity.
- Analyze sales, customer behavior, seller performance, payment methods, delivery performance and customer satisfaction.
- Develop reliable KPIs, interactive dashboards and an analytical application in subsequent project phases.
- Document data quality decisions, validation results and analytical limitations.

## Technology stack

| Technology | Role | Status |
|---|---|---|
| Python, Pandas, NumPy | Data inspection, cleaning, enrichment and validation | Implemented |
| Jupyter Notebook | Reproducible exploration and preprocessing | Implemented |
| Git and GitHub | Version control and project documentation | In use |
| Kaggle CLI | Source dataset acquisition | In use |
| MySQL 8.0.44 and SQL | Relational storage, constraints, indexing and analytical views | Database implemented; business analysis next |
| MySQL Connector/Python | Secure database connectivity and automated batch ingestion | Implemented |
| python-dotenv | Environment-based database configuration | Implemented |
| Matplotlib and Seaborn | Exploratory analysis and visualization | Planned analytical phase |
| Power BI | Interactive business intelligence dashboards | Planned |
| Streamlit | Analytical web application | Planned |

## Data source

**[Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)**

The source contains nine CSV datasets covering orders, order items, customers, products, sellers, payments, reviews, geolocation and Portuguese-to-English product category translations.

The original data is retained locally and is not included in this repository. Obtain the dataset from its original Kaggle listing and follow its applicable license and usage terms. The generated processed CSV files are also excluded from Git; they can be reproduced using the notebooks.

## Data pipeline and architecture

```mermaid
flowchart TD
    A[Olist source CSVs] --> B[Data understanding]
    B --> C[Data cleaning and standardization]
    C --> D[Geographical and category enrichment]
    D --> E[Consolidated integrity validation]
    E --> F[Ten processed CSV files]
    F --> G[Strict CSV round-trip verification]
    G --> H[Schema-aware transactional ingestion]
    H --> M[MySQL relational database]
    M --> N[Integrity validation and index optimization]
    N --> O[Analytical SQL views]
    O --> I[SQL business analysis - planned]
    I --> J[Python EDA and KPIs - planned]
    O --> K[Power BI dashboards - planned]
    O --> L[Streamlit application - planned]
    J --> K
    J --> L
```

The completed preprocessing pipeline uses independent working copies, reusable Python functions, validated joins and explicit analytical eligibility flags. Raw input files remain unchanged. The model avoids direct joins that could multiply transaction records or inflate monetary totals.

## Completed data engineering milestones

| Metric | Result |
|---|---:|
| Original source datasets | 9 |
| Original source records | 1,550,922 |
| Exact duplicate geolocation observations removed | 261,831 |
| Supplemental category mappings added | 2 |
| Cleaned source records | 1,289,093 |
| Derived geographical ZIP references | 19,015 |
| Total processed tables | 10 |
| Total processed records | 1,308,108 |
| Processed column definitions | 194 |
| Known product category translation coverage | 100% (73 of 73) |
| Strict CSV round-trip verification | 10 of 10 passed |
| Local processed CSV storage | 190.78 MiB |

Record and column totals are summed across tables, not counts of unique transactions or distinct features.

### Cleaning and enrichment highlights

- Converted lifecycle timestamps into datetime attributes and flagged temporal anomalies.
- Preserved original prices, freight charges, payment amounts and review text.
- Standardized ZIP prefixes as five-digit strings and normalized city names.
- Constructed a unique ZIP-level reference using screened observations, representative coordinates and reliability criteria.
- Enriched customer and seller records through validated many-to-one joins.
- Added two project-defined category translations with explicit translation provenance.
- Retained legitimate missing values and introduced metric-specific analytical eligibility flags rather than unsupported imputation.
- Implemented reusable schema-aware CSV loading, including restoration of nullable Boolean values and leading-zero ZIP prefixes.

## Processed data inventory

| Table | Rows | Columns |
|---|---:|---:|
| Orders | 99,441 | 26 |
| Order Items | 112,650 | 8 |
| Payments | 103,886 | 9 |
| Reviews | 99,224 | 11 |
| Customers | 99,441 | 34 |
| Products | 32,951 | 26 |
| Sellers | 3,095 | 33 |
| Geolocation | 738,332 | 15 |
| Category Translation | 73 | 3 |
| Geolocation ZIP Lookup | 19,015 | 29 |
| **Total** | **1,308,108** | **194** |

The implemented relational model includes six single-column natural primary keys, three composite primary keys and one database-generated surrogate primary key. Ten foreign key relationships are enforced. The `geolocation_id` column is a `BIGINT AUTO_INCREMENT` surrogate in MySQL only, bringing the physical schema to 195 column definitions without changing the 194 processed CSV columns. See the [data model](reports/data_model.md) for the ER diagram and relational design.

## Financial integrity and reconciliation

| Recorded monetary attribute | Original and processed total (BRL) | Change |
|---|---:|---:|
| Merchandise value | R$ 13,591,643.70 | R$ 0.00 |
| Freight charges | R$ 2,251,909.54 | R$ 0.00 |
| Payments | R$ 16,008,872.12 | R$ 0.00 |

All 99,441 orders were included in the financial reconciliation assessment. Of these, 98,665 had comparable item and payment records; 98,362 reconciled within the project-defined R$ 0.01 tolerance, and 303 exhibited discrepancies. The remaining 776 orders lacked item or payment information required for comparison.

These are source-data findings, not cleaning failures. Recorded values across all order statuses are not necessarily realized revenue. Item and payment amounts are aggregated separately at order level before joining to avoid financial duplication.

## Data quality and verification

All implemented consolidated validation stages passed:

- Dataset inventory and structural integrity.
- Primary and composite key validation.
- Cross-dataset referential integrity.
- Record-level, aggregate and order-level financial integrity.
- Geographical and category reference consistency.
- Strict round-trip verification of all ten processed CSV files.

Known limitations remain visible: 610 products lack original categories; 278 customer records and seven seller records lack ZIP references; geographical estimates are approximate; and original financial and temporal anomalies are retained and flagged. MySQL compatibility and post-ingestion integrity checks have passed, including column-level missing-value count reconciliation and selected quality and analytical eligibility rules. These checks do not establish exhaustive field-by-field equivalence or independently verified real-world geographical accuracy.

## MySQL database implementation

The `ecommerce_analytics` database is implemented in MySQL 8.0.44 using InnoDB, `utf8mb4` and a default collation of `utf8mb4_0900_ai_ci`.

| Physical database metric | Verified result |
|---|---:|
| Base tables | 10 |
| Committed records | 1,308,108 |
| Database column definitions | 195 |
| Primary key constraints | 10 |
| Foreign key constraints | 10 |
| Additional UNIQUE constraints | 2 |
| CHECK constraints | 22 |
| Total relational constraints | 44 |
| Database indexes | 21 |
| Analytical views | 2 |
| Orphan foreign key references | 0 |
| Preserved NULL values | 158,950 |
| Column-level missing-value and nullability mismatches | 0 |

The database column count includes the database-only geographical surrogate key. View rows are derived from base tables and are not included in the stored-record total.

### Automated ingestion and integrity validation

- Secure database connectivity through `src/data/db_connection.py`, with local environment variables and a dedicated application account.
- Metadata-driven ingestion through `src/data/ingest_data.py`, with schema alignment, explicit type conversion, exact decimal monetary values and parameterized batch insertion.
- Full dry-run validation of 1,308,108 records, followed by a rollback-only pilot covering 19,088 reference records.
- Initial ingestion in a single transaction with a default batch size of 1,000 records, pre-commit reconciliation and independent post-commit verification.
- Read-only post-ingestion audits of keys, foreign key references, missing-value counts, geographical and category enrichment, selected quality indicators and financial reconciliation.

The application account has `SELECT` and `INSERT` privileges on the project database. Administrative schema operations are performed separately. The initial-load pipeline prevents repeat ingestion into populated tables and is not an incremental synchronization system.

### Indexing and measured query performance

Two composite indexes were added to the original 19 indexes:

| Index | Indexed columns, in order |
|---|---|
| `idx_orders_purchase_status` | `order_purchase_timestamp`, `order_status` |
| `idx_orders_status_purchase` | `order_status`, `order_purchase_timestamp` |

The automated benchmark in `scripts/benchmark_database.py` compares six queries across three index configurations. Each configuration uses one warm-up and five measured executions per query, with median root-iterator completion times from `EXPLAIN ANALYZE`.

| Query | Baseline (ms) | Index A (ms) | Both indexes (ms) | Time reduction vs. baseline |
|---|---:|---:|---:|---:|
| Date-range filtering | 79.7 | 4.52 | 4.94 | 93.80% |
| Canceled order retrieval | 192 | 206 | 5.96 | 96.90% |
| Delivered order retrieval | 190 | 196 | 417 | -119.47% |
| Combined status and date filtering | 120 | 6.12 | 8.9 | 92.58% |

The delivered-orders query became slower when MySQL chose a non-covering secondary index for a condition matching approximately 97% of orders. An `IGNORE INDEX` test restored a full scan (211 ms in one execution, not a five-run median). Both composite indexes were retained for their benefits to selective analytical queries. All 13 final baseline health checks passed.

These are warm-cache, instrumented server-side measurements for a selected workload, not application response times or a guarantee of universal improvement. Primary key lookup timing was excluded from representative comparisons because the record was fetched before iterator execution. The reported database allocation was 286.50 MiB; the incremental storage cost of the two new indexes could not be reliably quantified.

### Analytical SQL views

| View | Granularity | Verified rows | Purpose |
|---|---|---:|---|
| `vw_order_financials` | One row per order | 99,441 | Financial totals, order trends and reconciliation |
| `vw_order_item_details` | One row per order item | 112,650 | Product, category, seller and customer geography analysis |

The order-level view independently aggregates items and payments before joining to prevent financial fanout. Both views use `SQL SECURITY INVOKER`. Their row counts, key uniqueness and relevant monetary totals matched the validated base-table benchmarks. Use the order-level view for order and payment KPIs and the item-level view for merchandise, freight and product or seller analysis; avoid joining them in a way that multiplies order-level amounts.

See the [Database Implementation Report](reports/database_implementation.md) for the full implementation and validation methodology.

## Repository structure

```text
Ecommerce-Data-Analytics/
├── .github/
├── data/
│   ├── raw/                       # Original source files (local)
│   ├── interim/                   # Intermediate data (local)
│   ├── processed/                 # Validated CSVs (local)
│   └── exports/                   # Analytical exports (local)
├── notebooks/
│   ├── 01_data_understanding.ipynb
│   └── 02_data_cleaning.ipynb
├── reports/
│   ├── data_dictionary.md
│   ├── data_model.md
│   ├── data_quality_report.md
│   ├── data_cleaning_report.md
│   ├── processed_schema.md
│   ├── processed_schema_metadata.csv
│   ├── database_implementation.md
│   ├── mysql_compatibility_profile.csv
│   ├── database_performance_baseline.csv
│   ├── database_performance_after_a.csv
│   └── database_performance_after.csv
├── scripts/
│   ├── generate_processed_schema.py
│   ├── test_mysql_connection.py
│   ├── profile_reference_tables.py
│   ├── profile_mysql_compatibility.py
│   ├── verify_database_nullability.py
│   └── benchmark_database.py
├── src/
│   ├── data/
│   │   ├── load_data.py
│   │   ├── clean_data.py
│   │   ├── db_connection.py
│   │   └── ingest_data.py
│   ├── analysis/
│   ├── visualization/
│   └── utils/
├── sql/
│   ├── 01_create_database.sql
│   ├── 02_create_tables.sql
│   ├── 03_validate_database.sql
│   ├── 04_create_indexes.sql
│   ├── 05_create_views.sql
│   └── 06_create_database_user.sql
├── powerbi/                       # Dashboards (planned)
├── streamlit_app/                 # Application (planned)
├── .env.example                   # Configuration template
├── .gitignore
├── main.py
├── README.md
└── requirements.txt
```

The local `.venv/` directory, `.env` credentials file, generated datasets and local analytical exports (including raw benchmark plans) are excluded from version control. Each data subdirectory contains a `.gitkeep` placeholder so its structure can be retained in Git.

## Getting started

Run the following commands from the repository root. These examples use Windows PowerShell.

### 1. Set up the Python environment

Create a virtual environment if one does not already exist, then install the project dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Select the `.venv` interpreter as the notebook kernel in VS Code or Jupyter. Use the project's compatible Python version and dependencies.

### 2. Download the source dataset

Configure the Kaggle CLI with your own credentials. If the CLI is not installed in the environment, install it using `python -m pip install kaggle`.

```powershell
kaggle datasets download -d olistbr/brazilian-ecommerce -p data/raw --unzip
```

If the nine original CSV files are already available in `data/raw/`, skip this step. Do not commit Kaggle credentials or downloaded data files.

### 3. Execute the data preparation notebooks

Run the notebooks in order, from the first cell to the last:

1. [01_data_understanding.ipynb](notebooks/01_data_understanding.ipynb) — dataset profiling, quality assessment, key and relationship investigation.
2. [02_data_cleaning.ipynb](notebooks/02_data_cleaning.ipynb) — cleaning, enrichment, consolidated validation, CSV export and strict round-trip verification.

Successful execution produces ten CSV files in `data/processed/`. The notebook quality gates must pass before the processed data is used for ingestion.

### 4. Regenerate processed schema documentation (optional)

With the processed schema metadata available at `reports/processed_schema_metadata.csv`, run this command from the repository root:

```powershell
python scripts/generate_processed_schema.py
```

This regenerates `reports/processed_schema.md` from the existing column metadata and documented column descriptions. Review any unmatched descriptions reported by the script. If the processed schema changes, regenerate the metadata from the cleaning notebook before running the script.

### 5. Initialize MySQL and configure credentials

Install and start a local MySQL 8.0 server (the implemented environment uses 8.0.44). MySQL Workbench is used for administrative SQL execution; Workbench alone is not a database server.

On a fresh installation, connect as a database administrator and execute `sql/01_create_database.sql`, then `sql/02_create_tables.sql`, then `sql/06_create_database_user.sql`. Account creation must precede Python ingestion even though the account script has a higher numerical filename. Follow its account creation and grant instructions and keep the generated password private. Do not execute these creation scripts again against an existing implementation.

Copy the configuration template from the repository root:

```powershell
Copy-Item .env.example .env
```

Only do this if `.env` does not already exist. Edit `.env` locally using your actual application account password and connection settings. The project uses database `ecommerce_analytics`, host `127.0.0.1`, port `3306` and user `ecommerce_app` in its local environment. Never commit the actual `.env` or embed credentials in SQL or Python source files.

Verify application connectivity:

```powershell
python -m src.data.db_connection
```

### 6. Validate and ingest the processed datasets

For a fresh database with all ten tables empty, run the ingestion CLI from the repository root with the virtual environment active:

```powershell
python -m src.data.ingest_data --help
python -m src.data.ingest_data --check
python -m src.data.ingest_data --dry-run
python -m src.data.ingest_data --pilot
python -m src.data.ingest_data --ingest
```

The first verification modes do not persist records; the pilot deliberately rolls back its test insertions. The final `--ingest` operation permanently commits the data only after its pre-commit checks succeed. Run it once on empty tables. For a populated database, skip initial ingestion and use `--verify` to check committed row counts and monetary totals (see CLI help for available options).

Execute the applicable post-ingestion sections in `sql/03_validate_database.sql`. For the column-level nullability audit, export the dynamic SQL result to `data/exports/database_nullability_audit.csv` and run:

```powershell
python -m scripts.verify_database_nullability
```

### 7. Create analytical indexes and views

After integrity validation, use the administrative connection to execute the index creation statements in `sql/04_create_indexes.sql` for the two analytical indexes, then execute the view creation and validation statements in `sql/05_create_views.sql`. The index script contains both historical benchmark queries and DDL; execute its appropriate sections rather than blindly rerunning the entire file. Do not recreate existing indexes or views.

Check that both analytical views return the expected counts (99,441 orders and 112,650 items) and that the consolidated health checks in Section 17 of `sql/03_validate_database.sql` pass. Confirm the application account can query both views before using them in downstream applications.

For optional benchmarking on a fresh reproduction, run `python -m scripts.benchmark_database --stage before` before creating analytical indexes, `--stage after_a` after creating only the date-first index and `--stage after` after creating both. The script checks the required index configuration and protects existing benchmark reports from accidental overwrites. Preserve original measurements; no re-benchmarking is required for ordinary setup.

## Project documentation

| Document | Purpose |
|---|---|
| [Data dictionary](reports/data_dictionary.md) | Original source attributes and processed documentation links |
| [Data model](reports/data_model.md) | ER diagram, keys, cardinality and relationships; see the database implementation report for physical implementation details |
| [Data quality report](reports/data_quality_report.md) | Original source quality assessment |
| [Data cleaning report](reports/data_cleaning_report.md) | Cleaning methods, transformations, results and limitations |
| [Processed schema](reports/processed_schema.md) | Processed column definitions and type-design reference (CSV layer) |
| [Schema metadata](reports/processed_schema_metadata.csv) | Machine-readable column positions, Pandas dtypes and observed missing-value counts |
| [Database implementation report](reports/database_implementation.md) | Physical schema, secure ingestion and database integrity validation |
| [MySQL compatibility profile](reports/mysql_compatibility_profile.csv) | Pre-ingestion type and schema compatibility checks |
| [Performance baseline](reports/database_performance_baseline.csv) | Benchmark measurements before analytical indexing |
| [Stage A performance](reports/database_performance_after_a.csv) | Measurements with the date-first composite index |
| [Final performance](reports/database_performance_after.csv) | Measurements with both analytical indexes |

## Planned business analysis

| Domain | Planned analysis |
|---|---|
| Sales | Sales trends, merchandise value, order volume and average order value |
| Customers | Unique customers, repeat purchases, segmentation and RFM analysis |
| Products | Category performance and product contribution |
| Sellers | Seller performance, sales contribution and fulfillment metrics |
| Payments | Payment method distribution, installments and payment reconciliation |
| Delivery | Delivery durations, on-time performance and approximate distance |
| Reviews | Satisfaction scores and written feedback patterns |
| Geography | State and city distribution and eligible ZIP-level visualizations |

Final KPI definitions, eligibility filters and dashboard calculations will be documented during the analytical phases.

## Project roadmap

- [x] Project initialization
- [x] Data understanding and source data quality assessment
- [x] Data cleaning, preprocessing and enrichment
- [x] Consolidated integrity validation and processed CSV verification
- [x] Data cleaning and processed model documentation
- [x] MySQL database design, ingestion and post-ingestion validation
- [x] Database indexing, performance benchmarking and analytical SQL views
- [ ] Phase 5 final documentation and GitHub version control
- [ ] SQL business analysis
- [ ] Python exploratory data analysis and KPI development
- [ ] Power BI dashboard development
- [ ] Streamlit application development
- [ ] Final portfolio presentation and deployment

## Acknowledgements

The dataset is provided by Olist through Kaggle. This is an independent educational and portfolio project, not an official Olist product. The original dataset remains subject to its applicable licensing terms.
