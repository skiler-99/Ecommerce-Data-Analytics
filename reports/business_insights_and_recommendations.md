# Olist business insights and recommendations

**Investigate late deliveries first.** Among reviewed orders with eligible delivery dates, late orders represented **6.66% of orders but 32.46% of negative reviews**. The March 2018 purchase cohort offers a useful starting point for finding where delays occurred.

This analysis covers the historical Olist snapshot. Delivered merchandise totaled R$ 13,221,498.11 across 96,478 orders. Merchandise measures item prices excluding freight. Platform revenue, margins and the financial impact of the proposed actions cannot be inferred from these amounts.

## 1. Identify where delivery delays occurred

| Delivery status | Reviewed orders | Negative reviews (1–2) | Negative rate | Mean score out of 5 |
| --- | ---: | ---: | ---: | ---: |
| On time | 89,443 | 8,289 | 9.27% | 4.29 |
| Late | 6,381 | 3,983 | 62.42% | 2.27 |
| Combined | 95,824 | 12,272 | | |

The comparison uses the latest review per order. Eight of the 95,832 reviewed delivered orders fall outside the delivery comparison. The two headline percentages use different denominators, 6,381 / 95,824 and 3,983 / 12,272. Most negative reviews still came from on-time orders, so a separate review of those complaints is worthwhile.

Across all 96,470 delivery-eligible orders, 6,534 arrived late. Purchases made in March 2018 accounted for **20.32% of late orders** (1,328 / 6,534) and **7.26% of eligible orders** (7,003 / 96,470). Only 81.04% arrived on time, compared with 93.23% across the snapshot.

**Operations pilot.** Compare March with February and April on the same state routes and sellers. Separate the time before carrier handoff from transit time. For multi-seller orders, keep one record per order and analyse them separately. If delays cluster before handoff, test earlier dispatch reminders. If they cluster in transit, review carrier performance on those routes.

Track late orders per 100 eligible orders, actual delivery days and promised delivery days together. Longer delivery promises alone can improve the on-time rate. Track review coverage alongside negative ratings. The observed association cannot establish how much a delivery intervention would change ratings.

## 2. Plan for order volume and test repeat purchasing

| January–August | 2017 | 2018 | Change |
| --- | ---: | ---: | ---: |
| Delivered merchandise | R$ 2,993,456.13 | R$ 7,218,125.12 | +141.13% |
| Delivered orders | 21,998 | 52,783 | +139.94% |
| Merchandise per delivered order | R$ 136.08 | R$ 136.75 | +0.49% |

Order volume explains most of the increase. Use order counts to plan dispatch capacity and monitor late deliveries during peak weeks. Both periods cover the same eight months. Changes use unrounded values.

Across the full history, 2,801 of 93,358 purchasing customers placed at least two delivered orders (3.00%). Customers who entered near the end had less time to return. The remaining 90,557 customers cannot all be classified as lost.

**Customer pilot.** Estimate a baseline using first observed deliveries with 90 days of complete follow-up. For a future test, randomly assign eligible first-time buyers to a relevant reminder or a control group. Compare the share with a second delivered order within 90 days of first delivery. Report the percentage-point difference and uncertainty. Measure opt-outs and campaign cost before extending the pilot. The historical 3.00% uses a different observation window.

## 3. Check dependence on major sellers

The leading 532 sellers accounted for 79.98% of merchandise. Adding the next seller brought the share to 80.02%. That places the 80% threshold at **533 of 2,970 participating sellers** (17.95%).

**Marketplace action.** Rank categories by merchandise value and measure the leading seller's share within each. Start with Health & Beauty, the highest-value eligible English category at R$ 1,233,131.72. Check whether comparable products have alternate sellers before prioritising recruitment. Marketplace-wide concentration alone cannot identify a vulnerable category.

Track the share of category merchandise associated with single-seller products. Keep the 1,537 items without eligible English categories in marketplace totals and report them separately in category analysis.

## 4. Compare freight on equivalent shipments

Interstate shipments represented 70,331 of 110,197 delivered items (63.82%). Average recorded freight was R$ 23.63 per interstate item and R$ 13.45 per intrastate item. The R$ 10.18 difference between displayed averages combines differences in shipment mix and distance.

**Logistics action.** Compare the same product going to the same destination from local and interstate sellers. Match purchase month and order size, and report how many items have a comparable alternative. Track freight per item, delivered price and delivery days together. Only 90,276 items have eligible distance estimates. Recorded freight is a customer charge and cannot establish carrier costs or potential savings.

## Evidence and follow-up

| Decision | Evidence |
| --- | --- |
| Delivery reliability and customer ratings | [Logistics SQL](../sql/analytics/07_logistics_analysis.sql), [satisfaction SQL](../sql/analytics/09_customer_satisfaction.sql), [Python analysis](python_eda_report.md) |
| Growth and purchasing behaviour | [Sales SQL](../sql/analytics/02_sales_analysis.sql), [customer SQL](../sql/analytics/04_customer_analysis.sql) |
| Seller and category exposure | [Seller SQL](../sql/analytics/05_seller_analysis.sql), [product SQL](../sql/analytics/03_product_analysis.sql) |
| Trade and freight | [Geography SQL](../sql/analytics/06_geographical_analysis.sql), [business analytics report](business_analytics_report.md) |
| Definitions and scope | [KPI definitions](kpi_definitions.md), [cross-platform reconciliation](cross_platform_kpi_reconciliation.md) |

The recommendations are proposed tests. Refresh the baselines with current data and define a minimum worthwhile improvement before running a pilot.
