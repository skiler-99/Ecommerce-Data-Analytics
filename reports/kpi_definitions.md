# KPI Definitions and Analytical Conventions

**Project:** E-Commerce Sales Analytics Platform  
**Dataset:** Olist, historical 2016–2018  
**Phase:** 6 — SQL Business Analytics  
**Companion:** [Business analytics report](business_analytics_report.md)

## 1. General policies

- Default commercial population: delivered orders (`order_status = 'delivered'`). All-status metrics are explicitly labeled.
- Amounts are recorded BRL. Merchandise means recorded item price; freight means recorded freight charge; payments mean recorded payment value. These are not profit, realized revenue, actual shipping expense or seller payouts.
- Grain: `vw_order_financials` has one row per order; `vw_order_item_details` has one row per order item. Use the appropriate grain. Do not join raw payments and raw items together without pre-aggregation.
- Distinct purchasing customer means `customer_unique_id`, not order-associated `customer_id`. Customer counts are not additive across periods, categories, states or seller segments. Order counts may overlap across categories, sellers, routes and payment methods.
- Use `NULLIF(denominator,0)` for rates, with NULL for undefined results. Distinguish missing amounts from recorded zero. Round for display only; totals of rounded shares may differ from 100%.
- Dates use recorded timestamps without inventing a timezone. Group sales and logistics trends by purchase date/month, not delivery date; intervals use elapsed seconds for fractional days. On-time comparison is by calendar date.
- Data-quality flags define specific analytic populations and exclusions, not universal invalidity. Preserve source observations and report excluded populations. No causal or predictive interpretation is implied.

## 2. Executive KPIs — `01_executive_kpis.sql`

| Metric | Formula / grain | Denominator / scope |
|---|---|---|
| Total orders | COUNT(*) at order grain | All orders |
| Delivered orders | COUNT(*) where delivered | Delivered orders |
| Delivered share | Delivered orders / all orders × 100 | All orders |
| Cancelled share | Cancelled orders / all orders × 100 | All orders |
| Purchasing customers | COUNT(DISTINCT customer_unique_id) | Delivered orders |
| Total items | SUM(item_count) or COUNT(*) at item grain | Delivered orders |
| Merchandise value | SUM(total_item_price) or SUM(price) | Delivered orders |
| Freight value | SUM(total_freight) or SUM(freight_value) | Delivered orders |
| Recorded payment value | SUM(total_payment) | Delivered orders with recorded payments; missing is NULL |
| Average order value (AOV) | Merchandise value / delivered orders | All delivered orders; all have item records in this snapshot |
| Average items per order | Delivered items / delivered orders | All delivered orders |

## 3. Sales and growth — `02_sales_analysis.sql`

| Metric | Definition |
|---|---|
| Monthly sales | Delivered merchandise grouped by purchase calendar month; separate all-status and delivered order counts |
| Absolute growth | Current merchandise value − previous comparable merchandise value |
| MoM growth | (Current month merchandise − previous calendar month merchandise) / previous calendar month merchandise × 100; NULL if comparator missing/zero |
| YoY growth | (Current period merchandise − prior-year same period merchandise) / prior-year same-period merchandise × 100; NULL if comparator missing/zero |
| YoY order growth | Same YoY formula using delivered order counts |
| Comparable YTD period | Jan–Aug 2017 versus Jan–Aug 2018; same number of calendar months |

Sparse/missing boundary months and no delivered observations in Sep–Oct 2018 require explicit qualification. Do not compare incomplete annual periods as full-year results or interpret missing months as recorded zeros.

## 4. Product and category — `03_product_analysis.sql`

| Metric | Definition |
|---|---|
| Category eligibility | Delivered item with is_valid_english_category_analysis = 1 and non-null English category |
| Category merchandise coverage | Eligible merchandise / all delivered merchandise × 100 |
| Category items, products and orders | Item count; distinct product_id; distinct order_id within each eligible category |
| Average item price | Category merchandise / category items |
| Category share | Category merchandise / eligible category merchandise × 100 |
| Top-N category concentration | Sum merchandise for N largest eligible categories / eligible category merchandise × 100 |
| Product sales rank | Merchandise at product ID grain for all delivered items, including products without eligible category |

Rank descending by merchandise; category ranking uses DENSE_RANK, concentration uses ROW_NUMBER with a stable category tie-break. Product ranking uses merchandise then product_id.

## 5. Customer — `04_customer_analysis.sql`

| Metric | Definition |
|---|---|
| Customer purchase frequency | COUNT(*) of delivered orders per customer_unique_id |
| One-time / repeat customer | Exactly 1 / more than 1 delivered order in observed window |
| Repeat purchase rate | Repeat customers / purchasing customers × 100 |
| Average orders per customer | Delivered orders / purchasing customers |
| Average customer value | Delivered merchandise / distinct purchasing customers within segment; historical spending, not predicted CLV |
| Segment AOV | Segment merchandise / segment delivered orders |
| Segment merchandise share | Segment merchandise / all delivered merchandise × 100 |
| Recency | Calendar days from latest delivered purchase to one day after MAX(purchase_date) of all delivered orders |
| Frequency (RFM) | Delivered orders per customer |
| Monetary (RFM) | Sum of delivered merchandise per customer |

Recency groups are 0–90, 91–180, 181–365, and >365 days, crossed with one-time/repeat frequency groups. This is exploratory RFM profiling, not scored or validated lifecycle/churn segmentation. Customers have unequal exposure/follow-up time in the historical data.

## 6. Seller — `05_seller_analysis.sql`

| Metric | Definition |
|---|---|
| Registered sellers | COUNT(*) of sellers dimension |
| Participating sellers | Distinct seller_id with at least one delivered item |
| Seller participation rate | Participating sellers / registered sellers × 100 |
| Average merchandise per participating seller | Delivered merchandise / participating sellers |
| Seller merchandise | SUM(price) of delivered items for seller |
| Seller average order value | Seller merchandise / distinct delivered orders containing seller; includes only that seller's item prices |
| Seller share | Seller merchandise / all delivered merchandise × 100 |
| Top-N seller concentration | Sum merchandise of N leading participating sellers / all delivered merchandise × 100 |
| Single/multi-seller order | Distinct seller_id count per delivered order equals 1 / greater than 1 |
| Multi-seller share | Multi-seller orders / all delivered orders × 100 |

Seller-level order counts represent participation, and are non-additive over sellers. Rank using descending merchandise; top-N concentration ties are broken by seller_id.

## 7. Geography — `06_geographical_analysis.sql`

| Metric | Definition |
|---|---|
| Geography coverage | Eligible delivered item count / all delivered item count × 100 |
| State analysis | Original recorded state with corresponding customer/seller state eligibility flag = 1 |
| City analysis | Normalized city plus original state with corresponding city eligibility flag = 1 |
| Map analysis | Entity map eligibility flag = 1; coordinates are approximate reference ZIP points |
| State customer market share | State-delivered merchandise / customer-state-eligible merchandise × 100 |
| State/city AOV | Merchandise from eligible item rows / distinct delivered orders within reporting group |
| State route | Seller state → customer state; both state flags valid, same state if codes match |
| Route freight per item | SUM(freight_value) / delivered items in route |
| Distance | ST_Distance_Sphere(POINT(seller longitude, latitude), POINT(customer longitude, latitude)) / 1000, in kilometres; both entity distance flags = 1 |
| Distance band | 0–100, >100–500, >500–1000, >1000–2000, >2000 km |
| Distance freight rate | SUM(freight_value) / eligible delivered items within distance band |
| Distance item share | Band item count / all distance-eligible delivered items × 100 |

No direct raw ZIP-observation join is used. ZIP reference coordinates are approximate; same ZIP may have zero reference distance, and spherical distance is not road distance. For the current snapshot, the full city export contains 4,171 distinct state and normalized city pairs covering 109,655 delivered items.

## 8. Logistics — `07_logistics_analysis.sql`

Each metric uses delivered orders with its specific eligibility flag = 1.

| Metric | Formula | Eligibility |
|---|---|---|
| Average approval hours | AVG(TIMESTAMPDIFF(SECOND,purchase,approval)/3600) | is_valid_approval_duration |
| Average shipping processing days | AVG(TIMESTAMPDIFF(SECOND,approval,carrier)/86400) | is_valid_shipping_duration |
| Average transit days | AVG(TIMESTAMPDIFF(SECOND,carrier,customer delivery)/86400) | is_valid_transit_duration |
| Average delivery days | AVG(TIMESTAMPDIFF(SECOND,purchase,customer delivery)/86400) | is_valid_delivery_duration |
| On-time order | DATE(actual delivery) <= DATE(estimated delivery) | is_valid_on_time_analysis |
| Late order | DATE(actual delivery) > DATE(estimated delivery) | is_valid_on_time_analysis |
| On-time rate | On-time orders / on-time eligible orders × 100 | is_valid_on_time_analysis |
| Late rate | Late orders / on-time eligible orders × 100 | is_valid_on_time_analysis |
| Average late delay | AVG(DATEDIFF(actual delivery,estimated delivery)) | On-time eligible and late only |

Eligibility coverage is eligible delivered orders / all delivered orders. Shipping processing is approval-to-carrier, not customer delivery. Stage averages may use different samples and cannot be assumed to sum exactly. Trends use purchase month; geographic metrics use eligible recorded customer state.

## 9. Payments — `08_payment_analysis.sql`

| Metric | Definition |
|---|---|
| Orders with/without recorded payment | Non-null/null total_payment from order financial view |
| Payment records | COUNT(*) of payment sequences for delivered orders |
| Order charge | Item merchandise + recorded freight |
| Financial difference | Recorded total payment − order charge for orders with both aggregates |
| Reconciled | Both aggregates available and ABS(financial_difference) <= 0.01 BRL |
| Discrepancy | Both aggregates available and ABS(financial_difference) > 0.01 BRL |
| Insufficient data | Missing item aggregate or payment aggregate |
| Comparable net difference | SUM(financial_difference); excludes NULL/noncomparable orders |
| Method value share | Recorded payments for method / all recorded delivered-order payments × 100 |
| Average payment record | Method recorded value / method payment rows |
| Payment composition | No record; single record; multiple records same method; multiple distinct methods |
| Credit card installment share | Credit-card payment rows in installment group / all credit-card payment rows × 100 |
| Multiple installment rate | Credit-card rows with payment_installments > 1 / all credit-card rows × 100 |

Include quality-flagged payment amounts for financial reconciliation, reporting the flags separately. Installment count zero is retained as flagged, not treated as an installment plan. Payment value is the recorded amount, not per-installment value. The method and installment distinct order counts overlap.

## 10. Satisfaction — `09_customer_satisfaction.sql`

| Metric | Definition |
|---|---|
| Review coverage | Distinct delivered orders with review / all delivered orders × 100 |
| Latest order review | ROW_NUMBER partition by order_id, sort review_answer_timestamp DESC, review_creation_date DESC, review_id ASC; select row 1 |
| Mean review score | AVG(review_score) of one selected review per reviewed delivered order |
| Positive / neutral / negative | Score 4–5 / score 3 / score 1–2 |
| Positive/negative rate | Selected reviews in relevant class / selected reviewed orders × 100 |
| Written feedback rate | Selected reviews with has_written_feedback = 1 / selected reviewed orders × 100 |
| Delivery satisfaction comparison | Selected review per delivered order with is_valid_on_time_analysis = 1, grouped by on-time versus late |

Latest response is a deterministic project convention; no source review rows are deleted. Missing reviews are not treated as negative. Positive review rate is not NPS. Delivery-rating comparisons are observational associations.

## 11. Quality and reproducibility checklist

- Check each export row count, item/order population, monetary totals, unique group keys and rank/share formulas where applicable.
- Reconcile eligibility-filtered analyses to the relevant coverage export, not automatically to the all-delivered total.
- Distinguish source discrepancies from ingestion failures. Never repair a missing payment by inventing a value.
- Retain original data and SQL files. Keep credentials and raw/processed personal-level data outside version control.
- Verified `customer_city_performance_full.csv` against the SQL result of 4,171 groups and 109,655 items. It covers 95,999 delivered orders. Use this file for city-level analysis.
