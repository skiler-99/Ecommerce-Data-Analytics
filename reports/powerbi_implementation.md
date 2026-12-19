# Power BI implementation

Phase 8 connects the Olist MySQL database to five interactive report pages. The local report is stored at `powerbi/Ecommerce_Analytics.pbix`. The [dashboard guide](powerbi_dashboard_report.md) describes the business findings and the [performance report](powerbi_performance_report.md) documents the Desktop recording.

## 1. Inputs and refresh order

1. Prepare the validated MySQL database `ecommerce_analytics` and its order and item views. Configure credentials locally in Power BI Desktop.
2. Run the [EDA notebook](../notebooks/03_exploratory_data_analysis.ipynb) through the RFM export. Verify seven rows in `powerbi/data/rfm_segment_summary.csv` with 93,358 customers and 96,478 delivered orders for the original snapshot.
3. Check the CSV source path in Power Query after moving the repository. The CSV is a separate input. Refreshing MySQL alone does not update customer segments.
4. Refresh the model, clear report selections and rerun the validation queries. Compare a new data snapshot against independently refreshed source totals before revising any benchmarks.

## 2. Power Query and model design

Staging queries have load disabled. The two analytical views supply separate fact tables so a multi-item order does not multiply order-level payments. Product translation is available in the enriched product data.

| Table | Grain or purpose | Baseline rows |
|---|---|---:|
| FactOrders | One order from vw_order_financials, enriched with logistics | 99,441 |
| FactOrderItems | One order_id and order_item_id pair from vw_order_item_details | 112,650 |
| DimCustomer | Customer record keyed by customer_id | 99,441 |
| DimProduct | Product keyed by product_id | 32,951 |
| DimSeller | Seller keyed by seller_id | 3,095 |
| DimOrderStatus | Distinct order status | 8 |
| DimDate | Daily calendar covering 2016–2018 | 1,096 |
| RfmSegmentSnapshot | Historical segment totals | 7 |
| Seller Pareto Axis | Integer percentage points from 0 through 100 | 101 |
| KPI Measures | Home table for 50 measures in ten folders | Hidden placeholder |

Eight active one-to-many relationships filter from dimensions to facts in one direction. DimCustomer, DimOrderStatus and DimDate each filter both facts through customer_id, order_status and purchase_date respectively. DimProduct and DimSeller filter only FactOrderItems. The two facts have no direct relationship. The final three tables above remain disconnected.

Use DimDate[Date] for purchase-date filtering. Sort YearMonth by YearMonthSort. Use the shared Date and Customer State slicers for order and item comparisons. For seller or product breakdowns, count distinct orders through the item table. For repeat purchases, group orders by customer_unique_id.

## 3. Logistics enrichment

The MySQL staging query selects one review per order using ROW_NUMBER partitioned by order_id, ordered by review_answer_timestamp descending, review_creation_date descending and review_id ascending. A left join retains orders without reviews. Power Query merges stg_order_logistics into FactOrders on order_id and expands four fields.

| Field | Rule |
|---|---|
| delivery_status | For eligible delivered orders, compare actual and estimated calendar dates. Delivery on the estimate counts as on-time. |
| delivery_days | Elapsed purchase-to-delivery seconds divided by 86,400 for valid durations. |
| late_delay_days | Calendar days beyond the estimate for late deliveries only. |
| review_score | Selected review score. Filter to delivered orders in review measures. |

Preserve nulls. After expansion both row count and distinct order count were 99,441. Matching all keys in the merge preview alone would not catch duplicate matches.

## 4. Validation evidence

The owner reported successful slicer testing across all five pages. The consolidated DAX output passed 25 of 25 comparisons. The inventory returned 50 measures across ten folders, including eight in Order & Revenue and eight in Logistics. Folder counts do not identify the individual assignments.

After a refresh, check order uniqueness, RFM totals, order and item merchandise agreement, and the delivered population before reviewing visual interactions. Use the [KPI definitions](kpi_definitions.md) and [Python EDA report](python_eda_report.md) for eligibility rules. Confirm that selecting a state changes the Pareto curve while the RFM snapshot stays fixed.

Keep imported PBIX files and raw performance traces local. The Markdown reports describe the design and results. Reproducing the interactive pages requires the local report or a separately shared model definition.
