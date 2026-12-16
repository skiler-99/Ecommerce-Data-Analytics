# Python Exploratory Data Analysis Report

**Project:** E-Commerce Data Analytics Platform  
**Dataset:** Brazilian E-Commerce Public Dataset by Olist (historical 2016–2018)  
**Phase:** 7 — Python Exploratory Data Analysis and Statistical Testing  
**Database:** MySQL 8.0.44 — `ecommerce_analytics`  
**Notebook:** [03_exploratory_data_analysis.ipynb](../notebooks/03_exploratory_data_analysis.ipynb)  
**Status:** Completed. All reported analytical checks passed (including 18/18 final checks). Dependency consistency verified. The project owner confirmed a fresh-kernel notebook run from beginning to end in the project `.venv`.

## 1. Objectives and scope

Phase 7 independently reproduces selected Phase 6 SQL metrics with Python and extends the analysis through distributional statistics, scored RFM segmentation, seller concentration, geospatial distance analysis, delivery and review comparisons, and exploratory statistical inference. It uses the validated relational database rather than repeating data cleaning or modifying the source records.

The default commercial population is delivered orders. Merchandise value is the sum of recorded item prices (BRL), excluding freight; it is not profit, platform revenue or seller payout. Recorded freight is a charge, not verified transportation cost. Metric-specific exclusions follow the analytical eligibility flags documented in [KPI Definitions](kpi_definitions.md). Historical findings do not establish causal effects or future purchasing behavior.

## 2. Environment and extraction

The reported development environment is Windows, VS Code, Jupyter and a project-local `.venv`.

| Component | Reported version |
|---|---|
| Python | 3.13.14 |
| pandas | 3.0.5 |
| NumPy | 2.5.1 |
| Matplotlib | 3.11.2 |
| Seaborn | 0.13.2 |
| SciPy | 1.18.1 |
| mysql-connector-python | 26.10.0 |
| python-dotenv | 1.2.2 |
| MySQL Server | 8.0.44 |

`python -m pip check` returned `No broken requirements found`. Keep compatible pinned versions in `requirements.txt` (including `scipy==1.18.1`). The connection module `src/data/db_connection.py` uses local configuration; credentials must not appear in the notebook or repository. The extraction helper `src/analysis/extract_data.py` reads the analytical views and validates their structure, keys and monetary totals.

| DataFrame / source | Grain | Observed shape |
|---|---|---:|
| `df_orders` / `vw_order_financials` | Order | 99,441 × 17 |
| `df_items` / `vw_order_item_details` | Order item | 112,650 × 21 |
| `logistics` / orders plus one selected review | Delivered order | 96,478 × 13 |

The initial extraction took 6.48 seconds in one reported local run (not a performance guarantee). All 20 initial analytical-view checks passed. The views separate order/item grains, preventing multiplication of financial amounts. Currency reconciliation uses original Decimal amounts or integer centavos; conversion to floating point is used for statistical summaries and display.

### 2.1 Verified commercial population

| Metric | Value |
|---|---:|
| All orders | 99,441 |
| All order items | 112,650 |
| Delivered orders | 96,478 |
| Delivered items | 110,197 |
| Unique purchasing customers | 93,358 |
| Delivered merchandise | R$13,221,498.11 |
| Delivered freight | R$2,198,275.64 |
| Recorded delivered-order payments | R$15,422,461.77 |
| Average merchandise value per delivered order | R$137.04 |
| Average items per delivered order | 1.14 |

## 3. Descriptive statistics and outlier analysis

| Delivered-order attribute | Count | Mean | Standard deviation | Median | Maximum | Skewness | Missing |
|---|---:|---:|---:|---:|---:|---:|---:|
| Item count | 96,478 | 1.14 | 0.54 | 1.00 | 21.00 | 7.56 | 0 |
| Merchandise (BRL) | 96,478 | 137.04 | 209.05 | 86.57 | 13,440.00 | 9.89 | 0 |
| Freight (BRL) | 96,478 | 22.79 | 21.56 | 17.17 | 1,794.96 | 12.28 | 0 |
| Recorded payment (BRL) | 96,477 | 159.86 | 218.81 | 105.28 | 13,664.08 | 9.37 | 1 |

The merchandise median is substantially below the mean, consistent with a strongly right-skewed distribution. Delivered-item price has a mean of R$119.98 and median of R$74.90; recorded item freight has mean R$19.95 and median R$16.26. One delivered order lacks a recorded payment, consistent with the SQL financial analysis.

| Delivered-order merchandise percentile | Value (BRL) |
|---|---:|
| 25th | 45.90 |
| 50th | 86.57 |
| 75th | 149.90 |
| 90th | 269.00 |
| 95th | 399.00 |
| 99th | 990.00 |

The histogram is limited to observations at or below P99 for readability; 964 orders above R$990 remain in the data. The logarithmic boxplot uses the full positive merchandise distribution. The 1.5 × IQR rule was also evaluated independently on full delivered-order merchandise values in integer centavos.

| IQR diagnostic | Result |
|---|---:|
| First quartile | R$45.90 |
| Third quartile | R$149.90 |
| Interquartile range | R$104.00 |
| Lower fence | −R$110.10 |
| Upper fence | R$305.90 |
| Potential outlier orders | 7,659 |
| Share of delivered orders | 7.94% |
| Share of delivered merchandise | 36.62% |

Because the observed minimum merchandise value is R$0.85, all flagged orders exceed the upper fence. These orders are not automatically erroneous. Removing them solely because of their unusually high values would discard more than one-third of recorded delivered merchandise and substantially bias commercial KPIs. **No observations were removed.**

## 4. Sales trends and comparable annual periods

Monthly groups are based on purchase month using Pandas Period values, with a complete calendar for the observed purchase window. All-status counts and delivered-order commercial metrics are kept separate. Months with no recorded delivered observations have zero delivered volume in the snapshot; average order value and growth with an unavailable or zero comparison denominator are undefined. Trend charts and growth comparisons focus on January 2017–August 2018 due to sparse boundary months. No recurring seasonal pattern can be established with confidence from such a short history.

| Metric | Jan–Aug 2017 | Jan–Aug 2018 | YoY change |
|---|---:|---:|---:|
| All orders | 22,968 | 53,991 | +135.07% |
| Delivered orders | 21,998 | 52,783 | +139.94% |
| Delivered items | 24,943 | 60,324 | +141.85% |
| Merchandise (BRL) | 2,993,456.13 | 7,218,125.12 | +141.13% |
| Average order value (BRL) | 136.08 | 136.75 | +0.49% |

The five monthly reconciliation checks and the yearly comparison checks passed. Growth was predominantly associated with higher order volume rather than higher average merchandise value. November 2017 had the highest merchandise value in the core period (R$987,765.37 and 7,289 delivered orders). Its rise may be consistent with promotional activity, but campaign data is unavailable.

## 5. Customer purchasing behavior and RFM segmentation

Customers are identified across orders using `customer_unique_id`. Recency is the number of calendar days between the latest delivered purchase and one day after the latest delivered purchase date in the dataset. Frequency is the distinct delivered-order count; monetary value is delivered merchandise excluding freight. Scores and segments describe historical behavior, not predicted churn or customer lifetime value.

| Metric | Result |
|---|---:|
| Purchasing customers | 93,358 |
| One-time customers | 90,557 (97.00%) |
| Repeat customers | 2,801 (3.00%) |
| Mean customer merchandise | R$141.62 |
| Median customer merchandise | R$89.73 |
| Median purchase recency | 219 days |
| Maximum order frequency | 15 |
| Repeat-customer merchandise | R$728,408.75 (5.51%) |
| Average historical merchandise per repeat customer | R$260.05 |
| Average historical merchandise per one-time customer | R$137.96 |

### 5.1 Scoring conventions

Phase 7 extends, rather than replaces, Phase 6's fixed recency bands. The numeric components reconcile to the same population and monetary totals, but the segment definitions are different and should not be compared by label alone.

- Recency score: ceiling of five times the descending percentile rank of calendar-day recency, with average ranks for ties. Lower recency is better.
- Monetary score: ceiling of five times the ascending percentile rank of merchandise centavos, with average ranks for ties.
- Frequency score: 1 for one order, 3 for two orders, 5 for three or more orders. Explicit thresholds avoid artificial splitting of the 90,557 customers with a frequency of one.
- Total RFM score: sum of the three scores; the three-digit RFM profile is retained separately. Scoring boundaries are project-defined, not validated universal standards.
- Segment priority: champions are repeat customers with recency and monetary scores of 4–5; active repeat customers are the remaining recent repeats; established repeat customers have recency 2–3; inactive repeat customers have recency 1. One-time customers are divided into recent (recency score 4–5), moderately recent (3) and older (1–2). Rules are evaluated in order to produce mutually exclusive categories.

### 5.2 Segment outcomes

| Customer segment | Customers | Orders | Merchandise (BRL) | Customer share | Merchandise share |
|---|---:|---:|---:|---:|---:|
| Older One-Time Customers | 36,392 | 36,392 | 5,080,115.48 | 38.98% | 38.42% |
| Recent One-Time Customers | 36,118 | 36,118 | 5,066,986.08 | 38.69% | 38.32% |
| Moderately Recent One-Time Customers | 18,047 | 18,047 | 2,345,987.80 | 19.33% | 17.74% |
| Champions | 931 | 2,038 | 305,122.29 | 1.00% | 2.31% |
| Established Repeat Customers | 1,163 | 2,427 | 298,117.05 | 1.25% | 2.25% |
| Inactive Repeat Customers | 437 | 908 | 105,133.95 | 0.47% | 0.80% |
| Active Repeat Customers | 270 | 548 | 20,035.46 | 0.29% | 0.15% |
| **Total** | **93,358** | **96,478** | **13,221,498.11** | **100%** | **100%** |

Shares are rounded; displayed components may not sum to 100%. All five RFM validation checks and segment reconciliation passed. Champions average R$327.74 historical merchandise per customer. Repeat customers spend approximately 88.5% more cumulatively per customer; observation time varies, so one-time behavior must not be interpreted as verified churn.

## 6. Product and seller performance

The delivered-item population contains 32,216 distinct products and 2,970 participating sellers. English-category eligibility limits category analyses to 73 categories and 108,660 items (excluding 1,537 items). Eligible merchandise totals R$13,050,771.48. Category and seller results use separate denominators, and distinct orders or sellers may overlap across categories.

| Category | Delivered items | Merchandise (BRL) | Mean item value (BRL) |
|---|---:|---:|---:|
| Health & Beauty | 9,465 | 1,233,131.72 | 130.28 |
| Watches & Gifts | 5,859 | 1,166,176.98 | 199.04 |
| Bed Bath Table | 10,953 | 1,023,434.76 | 93.44 |

Health & Beauty leads by merchandise value; Bed Bath Table leads by delivered item volume. All three category checks passed.

### Seller concentration

| Leading sellers | Share of participating sellers | Share of delivered merchandise |
|---|---:|---:|
| 1 | 0.03% | 1.72% |
| 10 | 0.34% | 13.27% |
| 25 | 0.84% | 23.81% |
| 50 | 1.68% | 33.20% |
| 100 | 3.37% | 45.52% |
| 250 | 8.42% | 63.40% |
| 500 | 16.84% | 78.64% |
| 533 | 17.95% | At least 80% |

The descending cumulative merchandise curve shows a Pareto-like distribution: 533 of 2,970 participating sellers reach the 80% threshold (the first ranked seller at which cumulative contribution is at least 80%). This is concentration within observed marketplace sales, not a statement about external market share or market power. Seller count, items and merchandise passed reconciliation.

## 7. Geographical analysis

### State and city contribution

The full verified city CSV `data/exports/customer_city_performance_full.csv` includes 4,171 unique normalized city–state pairs, 95,999 distinct delivered orders and 109,655 eligible items. It contains R$13,153,362.42 merchandise and R$2,186,340.30 freight. São Paulo (SP) leads city-level merchandise with 14.14% of eligible value, followed by Rio de Janeiro (RJ) with 7.26%. City-level figures are not directly additive with state totals because some records are excluded from city eligibility.

All 110,197 delivered items are eligible for customer and seller state analysis across 27 customer state/federal district codes. São Paulo represents R$5,067,633.16 (38.33%), Rio de Janeiro R$1,759,651.13 (13.31%) and Minas Gerais R$1,552,481.83 (11.74%). Together they account for 63.38% of delivered merchandise. State aggregation and monetary reconciliation passed.

| Trade type (item grain) | Items | Item share | Merchandise (BRL) | Average freight per item (BRL) |
|---|---:|---:|---:|---:|
| Interstate | 70,331 | 63.82% | 9,087,193.44 | 23.63 |
| Intrastate | 39,866 | 36.18% | 4,134,304.67 | 13.45 |

SP → RJ is the largest interstate route by merchandise value (9,403 delivered items, R$1,064,913.74), followed by SP → MG (8,567 items, R$927,006.06). State trade flows describe seller-to-customer state pairs, not transport itineraries; an order may contain items with different trade types.

### Distance and freight

Both endpoints must satisfy the customer and seller distance-eligibility rules. The coordinate query returns one row per eligible item and joins to item financials on `(order_id, order_item_id)`, one-to-one. Vectorized Haversine estimates use the mean Earth radius of 6,371 km and screened ZIP-prefix reference coordinates. These are straight-line approximations, not actual road or carrier distances; zero estimated distance can indicate matching reference points.

90,276 delivered items (81.92%) are eligible; 19,921 are excluded. Mean distance is 584.39 km, median 422.05 km, maximum 3,387.26 km. Average recorded freight in the eligible subset is R$19.56 (median R$16.11).

| Python distance band (km) | Eligible delivered items | Average distance (km) | Mean freight (BRL) | Median freight (BRL) |
|---|---:|---:|---:|---:|
| [0, 50) | 11,984 | 21.14 | 11.38 | 9.04 |
| [50, 200) | 12,017 | 110.13 | 13.33 | 11.85 |
| [200, 500) | 28,796 | 362.40 | 18.85 | 15.56 |
| [500, 1,000) | 23,859 | 709.02 | 20.90 | 17.67 |
| [1,000, ∞) | 13,620 | 1,749.42 | 31.39 | 25.38 |

The Python bands use lower-inclusive, upper-exclusive boundaries and intentionally differ from the Phase 6 SQL bands; their common eligibility population reconciles. Average freight for the farthest band is approximately 2.76 times that for the shortest band. This descriptive pattern motivates the correlation analysis without claiming distance alone determines freight.

## 8. Logistics and satisfaction

The SQL extraction uses `ROW_NUMBER()` partitioned by `order_id`, ordered by answer timestamp descending, creation timestamp descending, review ID ascending. A left join retains delivered orders without reviews and chooses at most one review per order. Duration calculations use elapsed seconds (fractional hours/days); on-time classification uses calendar dates. Each metric respects its individual eligibility flag.

| Logistics metric | Eligible orders | Mean |
|---|---:|---:|
| Approval duration | 96,464 | 10.28 hours |
| Shipping processing | 95,112 | 2.85 days |
| Carrier transit | 96,446 | 9.33 days |
| Total delivery duration | 96,470 | 12.56 days |

Different eligibility samples mean stage averages need not sum to the total mean. Delivery reliability reconciles to 96,470 eligible orders: 89,936 on-time (93.23%) and 6,534 late (6.77%). Average calendar lateness for late orders is 10.62 days. The monthly chart highlights declines in November 2017 and March 2018; record volumes, delivery estimates and other factors require investigation before attribution.

Review coverage is 95,832 of 96,478 delivered orders (99.33%). Missing reviews are not negative reviews. The observed average rating is 4.16/5, positive rate (scores 4–5) 78.93%, neutral rate (3) 8.26%, negative rate (1–2) 12.81%.

| Review score | Reviewed orders | Share |
|---|---:|---:|
| 1 | 9,352 | 9.76% |
| 2 | 2,921 | 3.05% |
| 3 | 7,916 | 8.26% |
| 4 | 18,888 | 19.71% |
| 5 | 56,755 | 59.22% |

Of reviewed orders, eight lack on-time eligibility, leaving 95,824 for descriptive comparison.

| Metric | On-time | Late |
|---|---:|---:|
| Reviewed eligible orders | 89,443 | 6,381 |
| Average score | 4.29 | 2.27 |
| Positive rate | 82.66% | 26.70% |
| Negative rate | 9.27% | 62.42% |

The full observed positive-rate gap is 55.96 percentage points. Rating-based satisfaction is not Net Promoter Score (NPS). All extraction, duration, delivery, review and comparison checks passed.

## 9. Exploratory statistical inference

Two two-sided formal tests use a Bonferroni-adjusted threshold of 0.025 (familywise alpha 0.05). One eligible observation per customer is retained within each investigation to reduce dependence due to repeat customers. The delivery comparison uses the latest eligible reviewed order per customer (ties ordered by order ID ascending); the distance comparison uses the latest eligible order and first eligible item by order-item ID (ties ordered by order ID). This deterministic convention alters the analyzed population relative to the full descriptive populations. It is not random sampling, and common seller, geography or temporal dependencies may persist. The p-values depend on the test assumptions and are exploratory rather than evidence of causal effects.

### 9.1 Delivery status and ordinal review scores

- Null hypothesis: the on-time and late groups have the same review-score distribution.
- Alternative: the distributions differ.
- Method: two-sided asymptotic Mann–Whitney U, suitable for ordinal data with tied ratings; interpretation is based on distributions rather than a test solely of median difference.

| Test result | Value |
|---|---:|
| Original reviewed, delivery-eligible orders | 95,824 |
| Selected unique customers | 92,747 |
| On-time group | 86,535 |
| Late group | 6,212 |
| On-time median | 5 |
| Late median | 1 |
| U statistic | 440,487,548.50 |
| Rank-biserial effect size (on-time relative to late) | +0.6389 |
| P-value | Below numerical reporting limit (SciPy returned 0.0) |
| Decision at adjusted alpha 0.025 | Reject H0 |

The effect size, calculated as `2U/(n_on_time × n_late) − 1`, indicates substantially higher ranks for the on-time group. A p-value printed as zero is floating-point underflow, not a literal probability of zero.

### 9.2 Positive review rate difference

The same unique-customer population gives 82.64% positive reviews for on-time deliveries and 26.63% for late deliveries. The rate difference is 56.01 percentage points, with an approximate unpooled normal 95% confidence interval of **[54.89, 57.14] percentage points**. This pointwise interval is an exploratory effect estimate, not a simultaneous Bonferroni-adjusted interval; its uncertainty does not account for residual clustering or selection bias. It differs slightly from the full-order gap because the statistical population selects one observation per customer.

### 9.3 Estimated distance and freight charges

- Null hypothesis: population Spearman rank correlation between estimated distance and freight is zero.
- Alternative: it is non-zero.
- Method: two-sided Spearman rank correlation, measuring monotonic association without requiring a linear relation or normally distributed values.

| Test result | Value |
|---|---:|
| Original distance-eligible items | 90,276 |
| Selected unique customers | 76,753 |
| Spearman coefficient | +0.6565 |
| P-value | Below numerical reporting limit (SciPy returned 0.0) |
| Decision at adjusted alpha 0.025 | Reject H0 |

The positive coefficient indicates substantial monotonic association in the selected historical records. Package characteristics, carrier pricing, order composition and geography may influence freight independently of estimated distance. The notebook scatterplot uses a reproducible sample of 8,000 selected observations (`random_state=42`) for readability; the test uses all 76,753 selected observations.

## 10. Prioritized findings and recommendations

| Finding | Potential business investigation |
|---|---|
| Merchandise grew 141.13% in comparable periods, while AOV grew 0.49%. | Monitor order-volume growth, acquisition efficiency and basket value separately. |
| IQR-flagged high-value orders make up 7.94% of orders but 36.62% of merchandise. | Retain them and investigate high-value order composition rather than deleting valid observations. |
| Only 3.00% of purchasing customers made repeat purchases in the historical window. | Evaluate second-purchase incentives and retention with exposure-matched cohorts and subsequent-period outcomes. |
| Top 533 participating sellers contribute at least 80% of merchandise. | Investigate seller dependency, concentration by category, and support for smaller sellers. |
| Interstate trade accounts for 63.82% of delivered items and higher recorded freight. | Compare geographically matched fulfillment options, freight schedules and seller coverage. |
| Late deliveries are associated with a much lower rating distribution and positive review rate. | Prioritize fulfillment reliability, investigate processing and transit bottlenecks, and evaluate interventions using matched segments or experiments. |

These are investigation priorities, not demonstrated effects of proposed interventions.

## 11. Consolidated validation

All 18 reported final analytical checks passed. The checks verify expected snapshot counts and aggregate values; they do not establish correctness of every individual record or external accuracy.

| Check | Expected | Actual | Status |
|---|---:|---:|---|
| All orders | 99,441 | 99,441 | PASS |
| All order items | 112,650 | 112,650 | PASS |
| Delivered orders | 96,478 | 96,478 | PASS |
| Delivered items | 110,197 | 110,197 | PASS |
| Delivered merchandise (centavos) | 1,322,149,811 | 1,322,149,811 | PASS |
| Delivered freight (centavos) | 219,827,564 | 219,827,564 | PASS |
| Purchasing customers | 93,358 | 93,358 | PASS |
| Segmented customers | 93,358 | 93,358 | PASS |
| Eligible categories | 73 | 73 | PASS |
| Category-eligible items | 108,660 | 108,660 | PASS |
| Participating sellers | 2,970 | 2,970 | PASS |
| Customer state groups | 27 | 27 | PASS |
| Distance-eligible items | 90,276 | 90,276 | PASS |
| Delivery-eligible orders | 96,470 | 96,470 | PASS |
| Reviewed delivered orders | 95,832 | 95,832 | PASS |
| Delivery satisfaction population | 95,824 | 95,824 | PASS |
| Delivery statistical population | 92,747 | 92,747 | PASS |
| Distance statistical population | 76,753 | 76,753 | PASS |

## 12. Reproducibility and limitations

To reproduce:

1. Have the populated ten-table MySQL snapshot and both validated analytical views available; no re-ingestion is required for an existing populated database.
2. Activate the project `.venv`, install the pinned dependencies, and run `python -m pip check`.
3. Ensure local credentials are configured and the complete validated city export is present (see the repository setup guide and `scripts/export_city_performance.py`).
4. Open `notebooks/03_exploratory_data_analysis.ipynb`, select the project kernel, restart it, then run all cells in order.
5. Verify initial view checks, individual analysis checks, and final `18/18` reconciliation. Save the notebook, review outputs for sensitive data, and commit appropriate source and documentation (not credentials, local datasets or generated exports).

**Reproducibility status:** the project owner confirmed a fresh-kernel, top-to-bottom notebook run in the project `.venv` (Python 3.13.14), with the final 18/18 analytical checks passing. Dependency verification reported no broken requirements. The verification was performed in the project owner’s local environment; this report does not claim a separate independent rerun against that database.

Limitations include historical and incomplete observation windows; source-specific coverage and missing values; aggregate reconciliation rather than exhaustive row-level equivalence; estimated straight-line coordinates; project-defined RFM and distance bins; observed reviews rather than all customer experiences; and residual dependence, confounding and selection bias in statistical comparisons. Statistical significance does not imply business causation or generalization to other marketplaces or future periods. Phase 6 SQL analyses remain authoritative for the full documented payment-method and financial reconciliation breakdowns, which were not duplicated as a separate Python investigation.

## 13. Related project documentation

- [Business Analytics Report](business_analytics_report.md) — SQL business findings and export evidence.
- [KPI Definitions and Analytical Conventions](kpi_definitions.md) — shared metric definitions, denominators and eligibility rules. Section 5 of this report defines the additional Python-specific RFM scores; Section 7 defines Python-specific distance bands.
- [Database Implementation](database_implementation.md) — schema, views and ingestion validation.
- [Data Cleaning Report](data_cleaning_report.md) — preprocessing and analytical eligibility.

The Phase 7 notebook and this report are analytical evidence for subsequent Power BI and Streamlit development. They do not modify the validated database or represent completed dashboard deployment.
