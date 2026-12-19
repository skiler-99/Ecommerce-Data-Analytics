# Power BI dashboard guide

The five pages cover delivered merchandise, customer behaviour, freight and delivery reliability. Unless a specific period is shown, the figures below use all purchase dates and all customer states. Money is in Brazilian reais. Merchandise excludes freight.

## 1. Executive Overview

96,478 delivered orders generated R$13,221,498.11 in merchandise across 93,358 purchasing customers. Average order value was R$137.04. São Paulo accounted for R$5,067,633.16, or 38.33% of merchandise.

The 97.02% delivered share answers how many orders reached delivered status. The 93.23% on-time rate on page five answers how often eligible deliveries met their estimates. The trend covers January 2017 through August 2018, while the cards include the full selected history.

## 2. Sales & Product Analytics

January–August merchandise rose from R$2,993,456.13 in 2017 to R$7,218,125.12 in 2018. Delivered orders increased from 21,998 to 52,783 while average order value rose only 0.49%. Order volume accounts for most of the growth.

The comparison uses the same eight months in both years. Changing the date slicer should leave those periods fixed. Select Health Beauty with all dates and states to check for 9,465 items and R$1,233,131.72 in merchandise.

The cards include 110,197 delivered items. The category matrix includes 108,660 items with eligible English categories, worth R$13,050,771.48. This explains the difference between the matrix total and the cards.

## 3. Customer & Seller Analytics

Of 93,358 purchasing customers, 2,801 placed multiple delivered orders and 90,557 placed one. The repeat rate changes with the selected purchase period. One observed order does not establish churn.

The seven RFM segments use the fixed Phase 7 snapshot, including 931 Champions. Filtering the page by state changes current customer counts and seller rankings while the RFM bars retain the full historical population.

Python identified 533 of 2,970 sellers as the first group reaching 80% of merchandise. The Power BI curve samples whole percentage points, so use the Python result for the exact 17.95% threshold. Review operational exposure among leading sellers before planning capacity changes.

## 4. Geographical & Trade Analytics

70,331 delivered items crossed state boundaries and 39,866 stayed within one state. São Paulo to Rio de Janeiro led interstate routes with R$1,064,913.74. Mean freight was R$23.63 interstate and R$13.45 intrastate.

Both ZIP-prefix endpoints passed distance checks for 90,276 items, or 81.92% of delivered items. Average estimated distance was 584.39 km. The Haversine calculation uses a 6,371 km Earth radius. These estimates describe straight-line separation.

| Distance in km | Eligible items | Average freight |
|---|---:|---:|
| 0 to under 50 | 11,984 | R$11.38 |
| 50 to under 200 | 12,017 | R$13.33 |
| 200 to under 500 | 28,796 | R$18.85 |
| 500 to under 1,000 | 23,859 | R$20.90 |
| 1,000 or more | 13,620 | R$31.39 |

The distance bands follow the Python analysis. Compare product weight and route mix before attributing freight differences to distance.

## 5. Logistics & Customer Satisfaction

89,936 of 96,470 eligible orders arrived on time. The remaining 6,534 arrived an average of 10.62 days late. March 2018 had the lowest monthly on-time rate in the displayed period and warrants a review of dispatch and transit times.

| Delivery group | Reviewed orders | Mean score | Positive | Negative |
|---|---:|---:|---:|---:|
| On-time | 89,443 | 4.29 | 82.66% | 9.27% |
| Late | 6,381 | 2.27 | 26.70% | 62.42% |

The overall rating of 4.16 includes 95,832 reviewed delivered orders. Eight lack an eligible delivery classification, leaving 95,824 in this comparison. Three-star reviews remain in the denominator. The 55.96 percentage point positive-rating gap is an observational order-level result. The [Python analysis](python_eda_report.md) uses a separate unique-customer sample for statistical testing.

## Related documentation

[Business analysis](business_analytics_report.md) · [KPI definitions](kpi_definitions.md) · [Model and refresh](powerbi_implementation.md) · [Performance baseline](powerbi_performance_report.md)
