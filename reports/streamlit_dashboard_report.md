# Streamlit dashboard guide

Use the sidebar to switch between five analytical pages and two data-management tools. Each page has its own filter scope. Prices, recorded payments and freight answer different questions. Merchandise value excludes freight.

## Executive Overview

For the original full selection, 96,478 delivered orders generated R$ 13,221,498.11 in merchandise value. The 93,358 distinct purchasing customers include 2,801 repeat buyers. Average order value was R$ 137.04. Delivered order share was 97.02% of all 99,441 orders.

Select one customer state to replace the top-five ranking with monthly delivered orders. Trend charts use the intersection of the selection and January 2017–August 2018. The KPI cards and monthly CSV retain the full selected date range. Boundary months can be partial.

## Sales & Products

The 110,197 delivered items represent 32,216 products and average R$ 119.98 per item. The category ranking covers 108,660 eligible items worth R$ 13,050,771.48. An additional 1,537 items worth R$ 170,726.63 remain in the unfiltered KPI totals.

Monthly growth uses complete selected months in the comparison period and omits undefined growth after zero sales. The fixed January–August comparison uses state and category filters independently of the date picker. Merchandise value increased from R$ 2,993,456.13 in 2017 to R$ 7,218,125.12 in 2018, up 141.13%.

## Customers & Sellers

Repeat purchase rate measures customers with at least two distinct delivered orders within the selection. The top 533 of 2,970 sellers accounted for at least 80% of merchandise value. The seller CSV includes full IDs and cumulative shares. The seven historical RFM groups cover all 93,358 purchasing customers regardless of filters.

## Geography & Trade

Routes run from seller origin to customer destination. Interstate shipments accounted for 70,331 of 110,197 delivered items. Average recorded freight was R$ 23.63 interstate and R$ 13.45 intrastate. The difference was 75.7% relative to intrastate freight.

Both endpoints need valid ZIP reference coordinates. The Haversine calculation uses a 6,371 km radius and covers 90,276 items (81.92%), averaging 584.39 km. These estimates measure straight-line distance. The five bands begin at 0, 50, 200, 500 and 1,000 km, matching the Python and Power BI analysis. Phase 6 SQL uses different bands.

## Delivery & Reviews

On-time delivery compares calendar dates, while average delivery duration uses elapsed seconds. Of 96,470 eligible orders, 89,936 arrived on time and 6,534 were late. The on-time rate was 93.23%. Average delivery took 12.56 days. Late deliveries averaged 10.62 days beyond the estimate.

For each order the latest answer timestamp wins, followed by latest creation date and ascending review ID. Of 95,832 reviewed orders, 95,824 also qualify for the status comparison. On-time orders averaged 4.29 stars versus 2.27 for late orders. Negative ratings were 9.27% and 62.42% respectively. This association alone cannot establish causality. Neutral ratings remain in the denominator.

## Data Explorer and Data Validation

Choose **Orders** for order-level financials or **Order items** for products and sellers. Each dataset uses its own purchase-date bounds. Filtering on delivered status aligns the matching rows with the delivered KPI population. Preview limits and sorting do not restrict the full filtered download.

The validation page checks the fixed snapshot independently of dashboard filters. Its 20 checks and the 20 command-line Explorer tests cover different questions. See the [validation report](streamlit_validation_report.md).
