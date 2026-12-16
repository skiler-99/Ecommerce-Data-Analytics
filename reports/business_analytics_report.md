# Business Analytics Report

**Project:** E-Commerce Sales Analytics Platform  
**Dataset:** Brazilian E-Commerce Public Dataset by Olist  
**Database:** MySQL 8.0.44 — `ecommerce_analytics`  
**Phase:** 6 — SQL Business Analytics  
**Status:** SQL analysis and export validation complete for the current Olist snapshot. Phase 7 Python analysis and notebook verification are complete; see [Python EDA report](python_eda_report.md) for expanded evidence.

## 1. Scope and methodology

The database contains ten validated tables and 1,308,108 records. The analysis covers historical orders purchased from September 2016 to October 2018. Commercial performance uses delivered orders unless otherwise specified. Amounts are in Brazilian reais (BRL); merchandise is the sum of recorded item prices rather than profit or realized platform revenue. Freight and recorded payments are reported separately. The order-level financial view (`vw_order_financials`) and item-level view (`vw_order_item_details`) prevent inappropriate fanout when joining different grains. See [KPI definitions](kpi_definitions.md) for metric denominators and eligibility rules.

## 2. Executive summary

| Metric | Verified value |
|---|---:|
| All orders | 99,441 |
| Delivered orders | 96,478 |
| Delivered share of all orders | 97.02% |
| Purchasing customers (delivered) | 93,358 |
| Delivered items | 110,197 |
| Delivered merchandise value | R$13,221,498.11 |
| Delivered freight value | R$2,198,275.64 |
| Recorded payments for delivered orders | R$15,422,461.77 |
| Average merchandise value per delivered order | R$137.04 |
| Average items per delivered order | 1.14 |
| Participating sellers | 2,970 |
| Repeat purchase rate | 3.00% |
| Average eligible delivery duration | 12.56 days |
| On-time delivery rate | 93.23% |
| Average latest review score | 4.16/5 |
| Positive review rate | 78.93% |

The marketplace experienced substantial growth in order volume, while average order value remained stable. Repeat purchasing was uncommon within the historical observation window. Sales were concentrated among leading categories, sellers and customer states. Late delivery was associated with substantially lower rating-based satisfaction.

## 3. Sales and growth

Compare January–August in each year rather than incomplete calendar years. September–October 2018 have no delivered orders, and observations from September–December 2016 are sparse.

| Metric | Jan–Aug 2017 | Jan–Aug 2018 | YoY |
|---|---:|---:|---:|
| All orders | 22,968 | 53,991 | +135.07% |
| Delivered orders | 21,998 | 52,783 | +139.94% |
| Delivered items | 24,943 | 60,324 | +141.85% |
| Merchandise value | R$2,993,456.13 | R$7,218,125.12 | +141.13% |
| Average order value | R$136.08 | R$136.75 | +0.49% |

Merchandise value increased by R$4,224,668.99. Every comparable month in 2018 exceeded the corresponding 2017 month. January's 727.06% YoY growth reflects a low comparison base; August's growth was 51.18%. November 2017 was the peak delivered merchandise month (R$987,765.37), with 7,289 delivered orders. Order volume accounted for most of the growth.

Evidence: `02_sales_analysis.sql`; monthly sales performance and growth exports; `yearly_sales_comparison.csv`, `monthly_yoy_growth.csv`.

## 4. Product and category performance

73 eligible English categories account for 108,660 delivered items and R$13,050,771.48 (98.71% of delivered merchandise). Ineligible items account for 1,537 items and R$170,726.63; they remain in all-merchandise totals.

| Leading category | Delivered items | Merchandise BRL |
|---|---:|---:|
| Health & beauty | 9,465 | 1,233,131.72 |
| Watches & gifts | 5,859 | 1,166,176.98 |
| Bed, bath & table | 10,953 | 1,023,434.76 |
| Sports & leisure | 8,431 | 954,852.55 |
| Computers & accessories | 7,644 | 888,724.61 |

Bed, bath & table leads by unit volume; health & beauty leads by merchandise value. Watches & gifts has an average item price of R$199.04. The top five categories contribute 40.35% and top ten 63.25% of eligible merchandise. The top 20 individual products contribute R$720,405.30, or 5.45% of all delivered merchandise value.

Evidence: `03_product_analysis.sql`; `category_analytical_coverage.csv`, `category_performance.csv`, `category_sales_concentration.csv`, `top_products_by_sales.csv`.

## 5. Customer behavior

| Metric | One-time | Repeat |
|---|---:|---:|
| Customers | 90,557 | 2,801 |
| Delivered orders | 90,557 | 5,921 |
| Merchandise value | R$12,493,089.36 | R$728,408.75 |
| Average value per customer | R$137.96 | R$260.05 |
| Average value per order | R$137.96 | R$123.02 |

Repeat customers represent 3.00% of customers and account for 5.51% of delivered merchandise. Their cumulative average customer spending is 88.50% greater despite a 10.83% lower average order value. Maximum observed order frequency is 15. Historical recency/frequency/monetary profiling reconciles to 93,358 customers and R$13,221,498.11. The 0–90-day recency group contains 18,390 customers. These historical observations do not establish churn, lifetime value or customer retention beyond the dataset window.

Evidence: `04_customer_analysis.sql`; `customer_purchase_kpis.csv`, `customer_purchase_frequency.csv`, `customer_segment_performance.csv`, `customer_rfm_summary.csv`.

## 6. Seller performance

2,970 of 3,095 registered seller records recorded delivered sales (95.96% participation). Average merchandise value per participating seller was R$4,451.68. Top 10 sellers contribute 13.27%, top 50 contribute 33.20%, and top 100 contribute 45.52% (R$6,018,244.15) of delivered merchandise value. The top 100 account for 3.37% of participating sellers. Of 96,478 delivered orders, 95,203 involve one seller and 1,275 involve multiple sellers. Multi-seller orders carry 2.43 items per order on average versus 1.13 for single-seller orders. Summed seller-order participation counts equal 97,819, not the distinct order count.

Evidence: `05_seller_analysis.sql`; `seller_performance_kpis.csv`, `seller_performance_ranking.csv`, `seller_sales_concentration.csv`, `multi_seller_order_analysis.csv`.

## 7. Geographical analysis

| Item-level eligibility | Items | Share of delivered items |
|---|---:|---:|
| Customer state | 110,197 | 100.00% |
| Customer city | 109,655 | 99.51% |
| Customer map | 109,560 | 99.42% |
| Seller state | 110,197 | 100.00% |
| Seller city | 107,100 | 97.19% |
| Seller map | 107,099 | 97.19% |
| Both endpoints for distance | 90,276 | 81.92% |

São Paulo (38.33%), Rio de Janeiro (13.31%) and Minas Gerais (11.74%) represent 63.38% of merchandise value across all 27 customer states. The 412 state-to-state combinations reconcile to 110,197 items and full delivered merchandise and freight totals. Interstate flows account for 70,331 items (63.82%), R$9,087,193.44 merchandise and R$23.63 average freight per item, versus R$13.45 for same-state items. Distances are approximate spherical distances between screened ZIP reference coordinates, not road distances.

| Distance band | Items | Average freight per item BRL |
|---|---:|---:|
| 0–100 km | 17,857 | 11.59 |
| >100–500 km | 34,940 | 18.10 |
| >500–1,000 km | 23,859 | 20.90 |
| >1,000–2,000 km | 8,436 | 28.88 |
| >2,000 km | 5,184 | 35.49 |

Freight is positively associated with estimated distance in the eligible subset; these are recorded freight charges, not actual carrier costs. 19,921 items are excluded from distance analysis; results need not generalize to excluded items.

**City export verification.** The full export contains 4,171 unique state and city pairs across 27 state codes, covering 95,999 orders and 109,655 items. Merchandise totals R$13,153,362.42 and freight totals R$2,186,340.30. The customer city eligibility rule excludes 542 items across 479 delivered orders. All 4,171 reported average order values agree with merchandise divided by order count to two decimal places.

Evidence: `06_geographical_analysis.sql`; `geographical_analytical_coverage.csv`, `customer_state_performance.csv`, `customer_city_performance_full.csv`, `interstate_marketplace_flows.csv`, `distance_freight_analysis.csv`.

## 8. Logistics and delivery

| Metric | Eligible delivered orders | Result |
|---|---:|---:|
| Approval time | 96,464 | 10.28 hours |
| Shipping processing time | 95,112 | 2.85 days |
| Carrier transit time | 96,446 | 9.33 days |
| Total delivery time | 96,470 | 12.56 days |
| On-time delivery | 96,470 | 93.23% (89,936) |
| Late delivery | 96,470 | 6.77% (6,534) |
| Average lateness among late orders | 6,534 | 10.62 calendar days |

Metric-specific eligibility populations differ; mean stage durations need not sum to the mean total duration. The monthly and state results reconcile to 96,470 eligible orders and 6,534 late orders. November 2017 had an 87.60% on-time rate; March 2018 had an 81.04% rate and 1,328 late orders. Average elapsed delivery duration declined from 16.95 days in February 2018 to 7.73 days in August 2018. São Paulo averaged 8.76 days, while Roraima averaged 29.39 days on a small sample of 41 delivered orders. Delivery rates depend on estimated delivery dates as well as actual speed.

Evidence: `07_logistics_analysis.sql`; `logistics_analytical_coverage.csv`, `logistics_performance_kpis.csv`, `monthly_delivery_performance.csv`, `state_delivery_performance.csv`.

## 9. Payments and financial reconciliation

There are 100,756 recorded payment rows for 96,477 delivered orders; one delivered order has no recorded payment. Recorded payments total R$15,422,461.77, compared with R$15,419,773.75 in item plus freight charges. Of 96,478 delivered orders, 96,178 reconcile within R$0.01, 299 have discrepancies and one lacks sufficient data. The comparable net difference is R$2,831.48; it excludes the order without payment (whose charge is R$143.46). Discrepancies are source differences, not ingestion failures.

| Method | Payment records | Recorded BRL | Value share |
|---|---:|---:|---:|
| Credit card | 74,586 | 12,101,094.88 | 78.46% |
| Boleto | 19,191 | 2,769,932.58 | 17.96% |
| Voucher | 5,493 | 343,013.19 | 2.22% |
| Debit card | 1,486 | 208,421.12 | 1.35% |

49,825 credit-card records (66.80% of credit-card records) have more than one installment. Six delivered-order payment records are quality flagged, including two credit-card zero-installment records. There are 93,602 single-record orders, 2,182 multiple-method orders, and 693 multiple-record same-method orders. Method order counts can overlap; payment value is a recorded amount, not realized revenue or per-installment amount.

Evidence: `08_payment_analysis.sql`; `payment_performance_kpis.csv`, `payment_method_distribution.csv`, `order_payment_composition.csv`, `credit_card_installment_analysis.csv`.

## 10. Customer satisfaction

95,832 delivered orders have reviews (99.33% coverage); 646 do not. The original 96,361 review records include multiple reviews on 525 delivered orders. Select one latest recorded response per order, not every review record.

| Score | Reviewed orders | Share |
|---|---:|---:|
| 5 | 56,755 | 59.22% |
| 4 | 18,888 | 19.71% |
| 3 | 7,916 | 8.26% |
| 2 | 2,921 | 3.05% |
| 1 | 9,352 | 9.76% |

Mean score is 4.16/5, positive rate 78.93%, negative rate 12.81%, neutral rate 8.26%. Written feedback appears on 40,582 selected reviews (42.35%).

| Metric | On-time | Late |
|---|---:|---:|
| Reviewed eligible orders | 89,443 | 6,381 |
| Average score | 4.29 | 2.27 |
| Positive rate | 82.66% | 26.70% |
| Negative rate | 9.27% | 62.42% |

Eight reviewed orders lack on-time eligibility, leaving 95,824 for comparison. The difference in positive rates is 55.96 percentage points. This strong observational association does not prove causal effects (order type, time period, geography and other factors may confound it). Positive review rate is a rating-based measure, not NPS.

Evidence: `09_customer_satisfaction.sql`; `review_analytical_coverage.csv`, `customer_satisfaction_kpis.csv`, `review_score_distribution.csv`, `delivery_satisfaction_analysis.csv`.

## 11. Prioritized business opportunities

| Priority | Evidence | Proposed action and measurement |
|---|---|---|
| Delivery reliability | 6.77% eligible late; 55.96 pp positive-rating gap | Investigate carrier/processing bottlenecks and high-volume periods; track late rate and rating by matched segments. |
| Repeat purchasing | 3.00% observed repeat rate; repeat customers spend more in total | Test opt-in post-purchase engagement; measure cohort repeat purchase opportunities and rates over equal follow-up periods. |
| Marketplace concentration | Top 100 sellers contribute 45.52%; leading 10 categories 63.25% of eligible merchandise | Monitor seller/category concentration and explore supplier assortment opportunities; compare service reliability and consumer demand. |
| Regional fulfillment | Interstate items 63.82%; higher freight for longer distances | Examine region-specific fulfillment and charge patterns while controlling for product and order mix. |
| Payment monitoring | Credit cards 78.46%; 299 order charge/payment discrepancies | Keep payment options accessible; investigate discrepancy reasons rather than automatically correcting source amounts. |

These are hypotheses and measurement recommendations, not claims that a proposed intervention will succeed.

## 12. Reproducibility, limitations and handoff

- Keep scripts under `sql/analytics/`; all calculations are based on read-only SELECTs. Run against the documented validated data snapshot.
- Keep local source/processed/analytical data in the project's designated directories; do not commit raw customer-level data or credentials. Track appropriate aggregate evidence and documentation according to the existing repository policy.
- Record both the population and the metric-specific eligibility denominator. Distinct counts across segments can overlap; rounded percentages may not sum exactly to 100%.
- The dataset describes a historical period (2016–2018), not current market behavior. There are no verified profit, realized revenue, exact shipment routes or customer acquisition costs in this analysis.
- The verified city export is `data/exports/customer_city_performance_full.csv`. The earlier 1,000-row export is superseded. Use only the full file for city reporting.
- Repeat coverage and reconciliation checks after SQL changes or data refreshes. Phase 7 Python analysis and visualization have since been completed; see Section 13. The next implementation phase is Power BI dashboard development.


## 13. Phase 7 Python analytical extension

The [Python exploratory analysis notebook](../notebooks/03_exploratory_data_analysis.ipynb) independently reproduced the selected SQL benchmarks and extended them using Pandas, NumPy, Matplotlib, Seaborn and SciPy. The initial analytical-view checks passed 20/20 and final reconciliation passed 18/18. The project owner confirmed a fresh-kernel run in the project `.venv` and dependency checks reported no broken requirements. The [Python EDA report](python_eda_report.md) records the full methodology and results; [KPI Definitions, Section 12](kpi_definitions.md#12-python-analytical-conventions--phase-7) defines Python-specific metrics.

| Additional finding | Evidence and interpretation |
|---|---|
| High-value merchandise orders | 7,659 IQR-flagged orders (7.94%) contribute 36.62% of delivered merchandise. No records were removed. |
| Scored RFM | Seven rule-based segments reconcile to 93,358 customers. Champions comprise 931 customers and R$305,122.29 merchandise; the rules differ from the SQL fixed recency bands and are not churn predictions. |
| Seller Pareto threshold | 533 of 2,970 sellers (17.95%) contribute at least 80% of delivered merchandise. |
| Distance and freight | In the 90,276 distance-eligible items, mean estimated distance is 584.39 km and average freight rises across the five Python-specific distance bands. |
| Rating distribution | The unique-customer Mann–Whitney test on 92,747 selected customers found medians of 5 vs 1 (on-time vs late), U = 440,487,548.50 and rank-biserial effect size +0.6389. |
| Positive review rate gap | On the same unique-customer population, 82.64% vs 26.63% positive reviews; gap 56.01 percentage points, approximate pointwise 95% CI [54.89, 57.14]. The full-order descriptive gap remains 55.96 points. |
| Distance–freight rank association | Spearman coefficient +0.6565 in the 76,753 selected unique-customer observations. |

Both formal tests reject their null hypotheses at the Bonferroni-adjusted 0.025 threshold. P-values printed as zero are below numerical reporting limits. The historical observational design, deterministic customer selection and possible residual clustering and confounding prevent causal conclusions. The SQL payment-method and financial breakdown in Section 9 remains the reference for those analyses. No underlying database records were changed in Phase 7.
