# Olist KPI reconciliation across MySQL, Python, Power BI and Streamlit

19 December 2026 · Full historical snapshot · All states

**All 24 comparable metrics agree at reporting precision.** Nineteen have evidence from all four platforms and five have evidence from three. The remaining Power BI check covers the calendar model alone.

The [validation matrix](cross_platform_kpi_validation.csv) records each observed value, its unit and the number of sources compared. A blank means the comparison did not use a value from that platform. It never means zero.

## What reconciles

| Check | Result | Interpretation |
| --- | ---: | --- |
| Orders across all statuses | 99,441 | Includes 775 orders without item rows |
| Delivered orders | 96,478 | Every delivered order has at least one item |
| Delivered items | 110,197 | 70,331 interstate plus 39,866 intrastate |
| Merchandise | R$ 13,221,498.11 | Delivered item prices, excluding freight |
| Average order value | R$ 137.04 | Merchandise divided by delivered orders |
| Average item value | R$ 119.98 | Merchandise divided by delivered items |
| Repeat purchase rate | 3.00% | 2,801 buyers with multiple delivered orders out of 93,358 |
| On-time delivery rate | 93.23% | 89,936 on time out of 96,470 eligible orders |
| Review coverage | 99.33% | 95,832 reviewed orders out of 96,478 delivered orders |

Rates above are derived checks. The matrix counts their component metrics separately. Use the full history for totals even when a trend chart displays January 2017 through August 2018.

## What the differences mean

- **Order and item counts.** The item view contains 112,650 rows across 98,666 orders. The remaining 775 orders explain the gap with the order view. Summing an order payment after joining to multiple items would overstate payments.
- **Financial scope.** Merchandise plus R$ 2,198,275.64 freight gives R$ 15,419,773.75 in charges. Recorded payments total R$ 15,422,461.77. One order lacks a payment. Excluding that order from both sides gives a comparable net difference of +R$ 2,831.48. Platform agreement preserves these source discrepancies.
- **Delivery and reviews.** Eight delivered orders lack an eligible on-time comparison. Of 96,470 eligible orders, 6,534 were late. Review scoring uses the latest review per reviewed order. Delivery-status comparisons require both sets of eligibility conditions.
- **Geography.** Distance calculations cover 90,276 items. The SQL spherical distance method differs from the Haversine implementation used for the displayed mean. Only eligibility is compared across all four sources.

## Coverage and method

This is a review of recorded outputs from the same underlying dataset. No live database or dashboard refresh was performed for this report. Counts must agree exactly. Currency, distances, durations and scores are compared at two decimal places. MATCH requires equal values across the populated cells.

| Evidence | Use |
| --- | --- |
| [MySQL analytics](business_analytics_report.md) and associated SQL exports | Order count from the report. Customer, seller, payment, geography, logistics and satisfaction totals from aggregate exports. Route counts grouped by equality of origin and destination. Both merchandise averages recomputed from totals. |
| [Python EDA](python_eda_report.md) | Commercial, customer, product, geographic, delivery, review and RFM results |
| [Power BI validation](../powerbi/validation/consolidated_kpi_validation.csv) | Values transcribed from the displayed validation results. The 1,096 calendar days span 2016 through 2018, including leap day. |
| [Streamlit dashboards](../streamlit_app/screenshots/) and [validation report](streamlit_validation_report.md) | Displayed totals and filtered export checks |

The SQL column omits participating products, mean distance and scored RFM population where comparable evidence was unavailable or definitions differed. Streamlit freight and payment totals were left blank because the reviewed dashboard captures did not show those full-history figures. RFM covers all historical purchasing customers regardless of dashboard filters.

## Filtered export check

In Data Explorer, choose Orders, the full purchase window from 4 September 2016 through 17 October 2018, delivered status and customer state SP. Export all matches with order ID, status, customer state and merchandise.

The supplied CSV contained 40,501 rows and 40,501 unique orders. Every row matched SP and delivered status. Summing merchandise with decimal arithmetic gave R$ 5,067,633.16, matching the filtered dashboard to the cent. The 100-row preview limit did not restrict the export.

When refreshing the matrix, use the same snapshot and [KPI definitions](kpi_definitions.md), clear filters, and compare the same order or item population before investigating monetary differences.
