# Power BI Desktop performance baseline

The longest visual in the exported session took 417 ms. The seller concentration curve had the longest recorded DAX execution at 97 ms. The evidence supports retaining the current measures while monitoring those two visuals as the dataset grows.

## 1. Capture and interpretation

The Performance Analyzer JSON records one manual refresh followed by four page changes. It contains 55 visual lifecycle events and 40 DAX executions. Each page was identified by its visual titles. Durations below use the elapsed time between the start and end of each visual lifecycle. Screenshots document separate refreshes taken after the export.

| Page | JSON action | Visuals | Longest visual in JSON | Longest visual in screenshot |
|---|---|---:|---:|---:|
| Executive Overview | Refresh | 11 | 322 ms | 227 ms |
| Sales & Product Analytics | Navigation | 12 | 417 ms | 408 ms |
| Customer & Seller Analytics | Navigation | 11 | 416 ms | 328 ms |
| Geographical & Trade Analytics | Navigation | 10 | 345 ms | 222 ms |
| Logistics & Customer Satisfaction | Navigation | 11 | 371 ms | 228 ms |

Visuals can execute concurrently. Adding their durations would overstate elapsed page time. Differences between these captures cannot establish an optimization gain because the actions and cache conditions may differ.

## 2. Selected visual timings from the JSON

| Visual | Lifecycle | DAX execution | Render |
|---|---:|---:|---:|
| Product matrix | 417 ms | 8 ms | 152 ms |
| Customer purchase behaviour | 416 ms | 54 ms | 26 ms |
| Seller concentration | 415 ms | 97 ms | 25 ms |
| Monthly merchandise growth | 389 ms | 25 ms | 68 ms |
| RFM segmentation | 378 ms | 6 ms | 59 ms |
| Monthly on-time performance | 371 ms | 11 ms | 55 ms |
| Average freight by distance | 344 ms | 8 ms | 51 ms |

DAX and render events describe only parts of the lifecycle. Scheduling, waiting and other work can contribute to elapsed time. For the matrix, investigate rendering and formatting before changing the measure. For seller concentration, check ranking cost as the number of sellers increases.

## 3. Repeatable follow-up

1. Record the Power BI Desktop version, machine, data snapshot and active filters. Use the same page and selections for each comparison.
2. Open Optimize → Performance analyzer. Clear previous events, start recording, refresh visuals, wait for completion and stop. Record navigation separately.
3. Keep the first run separate. Repeat at least three times under the same conditions and report the median and range for the target visual.
4. After any change, repeat the KPI checks and compare equivalent runs. Retain raw traces locally because they can include query text and model identifiers.

This baseline covers one local Desktop recording. It cannot establish service concurrency, database refresh duration or production latency.
