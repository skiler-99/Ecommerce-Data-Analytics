# E-Commerce Data Analytics Platform

An end-to-end data analytics portfolio project based on the Brazilian E-Commerce Public Dataset by Olist. The platform is designed to turn raw marketplace data into validated relational datasets, SQL business analysis, Python analytics, interactive Power BI dashboards and a Streamlit application.

**Current status:** Data understanding, cleaning, enrichment, CSV export and integrity verification completed. MySQL database design and ingestion are next.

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
| MySQL and SQL | Relational storage, constraints and business queries | Planned next |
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
    G --> H[MySQL database - planned]
    H --> I[SQL business analysis - planned]
    I --> J[Python EDA and KPIs - planned]
    J --> K[Power BI dashboards - planned]
    J --> L[Streamlit application - planned]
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

The validated logical model includes six single-column natural keys, three composite keys and ten configured foreign key relationships. A surrogate key for detailed Geolocation is planned for the physical MySQL schema. See the [data model](reports/data_model.md) for the ER diagram and relational design.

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

Known limitations remain visible: 610 products lack original categories; 278 customer records and seven seller records lack ZIP references; geographical estimates are approximate; and original financial and temporal anomalies are retained and flagged. The database schema has not yet been deployed, so MySQL-specific compatibility and post-ingestion integrity checks remain pending.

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
│   └── processed_schema_metadata.csv
├── scripts/
│   └── generate_processed_schema.py
├── src/
│   ├── data/
│   │   ├── load_data.py
│   │   └── clean_data.py
│   ├── analysis/
│   └── visualization/
├── sql/                           # MySQL implementation (planned)
├── powerbi/                       # Dashboards (planned)
├── streamlit_app/                 # Application (planned)
├── .gitignore
├── main.py
├── README.md
└── requirements.txt
```

The local `.venv/` directory and generated datasets are excluded from version control. Each data subdirectory contains a `.gitkeep` placeholder so its structure can be retained in Git.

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

## Project documentation

| Document | Purpose |
|---|---|
| [Data dictionary](reports/data_dictionary.md) | Original source attributes and processed documentation links |
| [Data model](reports/data_model.md) | ER diagrams, keys, cardinality, relationships and proposed MySQL design |
| [Data quality report](reports/data_quality_report.md) | Original source quality assessment |
| [Data cleaning report](reports/data_cleaning_report.md) | Cleaning methods, transformations, results and limitations |
| [Processed schema](reports/processed_schema.md) | Processed column definitions and proposed database types |
| [Schema metadata](reports/processed_schema_metadata.csv) | Machine-readable column positions, Pandas dtypes and observed missing-value counts |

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
- [ ] MySQL database design, ingestion and post-ingestion validation
- [ ] SQL business analysis
- [ ] Python exploratory data analysis and KPI development
- [ ] Power BI dashboard development
- [ ] Streamlit application development
- [ ] Final portfolio presentation and deployment

## Acknowledgements

The dataset is provided by Olist through Kaggle. This is an independent educational and portfolio project, not an official Olist product. The original dataset remains subject to its applicable licensing terms.
