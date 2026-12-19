# Streamlit validation report

## Filtered CSV acceptance test

The browser export passed the SP delivered-order check. The test selected Orders, customer state SP and delivered status with no search term. The preview showed 100 rows. The downloaded file contained every matching order.

| Check | Observed | Comparison |
|---|---:|---|
| Data rows / distinct order IDs | 40,501 / 40,501 | Dashboard and SQL count match |
| Duplicate order IDs | 0 | One row per order |
| Non-SP or non-delivered rows | 0 | Both filters applied |
| Distinct purchasing customers | 39,156 | SQL state report matches |
| Items | 46,448 | SQL state report matches |
| Merchandise | R$ 5,067,633.16 | SQL and dashboard match |
| Freight | R$ 702,069.99 | SQL state report matches |
| Average order value | R$ 125.12 | Merchandise divided by orders |
| Selected dates | 2016-09-04 to 2018-10-17 | Inclusive |
| Observed purchase dates | 2016-09-15 to 2018-08-29 | All within selection |

The export was read as UTF-8 with BOM. Checks used the nine original columns, parsed ISO dates and exact decimal arithmetic. The file name contains the date range only. Record the dataset and filters when comparing downloads.

## Payment reconciliation

The file contains 40,500 recorded payments at order grain, totalling R$ 5,770,266.19. One delivered order from 15 September 2016 has a blank payment. Its R$ 134.97 merchandise and R$ 8.49 freight remain in the totals. The original SQL payment analysis also reports one delivered order without recorded payment across all states.

For each comparable order, subtract merchandise and freight from the recorded payment. Apply the project tolerance to each order before aggregating.

| Classification | Orders |
|---|---:|
| Exact match | 40,273 |
| Exactly R$ 0.01 apart | 112 |
| Absolute difference above R$ 0.01 | 115 |
| Missing payment | 1 |
| Total | 40,501 |

The 40,385 reconciled orders include exact and one-cent matches. The net difference for the 40,500 comparable orders is +R$ 706.50. Preserve the missing value and report discrepancies separately. Independently matching the SP merchandise and freight totals does not verify each individual payment against the source.

## Regression and performance evidence

| Test | Result |
|---|---|
| Data Validation page | 20 of 20 historical snapshot checks passed |
| python -m streamlit_app.validate_explorer | 20 of 20 Explorer checks passed |
| python -m streamlit_app.benchmark_streamlit | Eight service cases, three matching repeated reads each |
| Full SP browser export after the update | All 40,501 rows returned with the expected merchandise total |

There were 98,666 distinct orders among 112,650 item rows. Of the 775 orders without items, 603 were unavailable, 164 canceled, five created, two invoiced and one shipped. None was delivered. The comparison of delivered order merchandise against per-order item sums found zero mismatches.

The browser export verifies the file produced for this selection. The benchmark measured service calls before the download change. It did not measure browser interaction latency or the performance gain from deferred export.

## Reproduction

1. Start the app as described in the [implementation guide](streamlit_implementation.md). Open Data Explorer and select Orders.
2. Reset filters and columns, select delivered and SP, keep the full date range and set the preview to 100.
3. Download all matching rows. Count distinct order IDs, inspect every state and status, and compare decimal sums against the SP row of the SQL customer state report.
4. Run the Explorer validator and service benchmark from the repository root when changing queries, filter behaviour or exports.

Verified file SHA-256: `4e21c476325bad766176f62673b1d19513d5bca4778c90ef2774b01bd46c6260`. This identifies the reviewed copy. Changes in column order or line endings may change the digest without changing the financial totals.
