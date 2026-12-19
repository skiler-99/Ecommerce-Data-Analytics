# Streamlit service performance

[Benchmark CSV](../streamlit_app/performance/service_timings_20261219_063203_933740.csv) · 19 December 2026, 06:32 UTC · Python 3.13.14 · pandas 3.0.5 · Streamlit 1.68.0

## Results

All 24 repeated reads matched their first result. The five analytical loaders took 1.91–3.11 seconds on first read and 0.90–45.58 ms on a typical cached read.

| Service | Rows | First (ms) | Cached median (ms) | Frame (MiB) | CSV (ms) | CSV (MiB) |
|---|---:|---:|---:|---:|---:|---:|
| Overview | 99,441 | 2387.53 | 45.58 | 22.97 | — | — |
| Sales | 110,197 | 2157.36 | 4.04 | 14.26 | — | — |
| Customers and sellers | 97,819 | 2558.16 | 3.55 | 13.62 | — | — |
| Geography | 110,197 | 3112.18 | 0.9 | 6.31 | — | — |
| Delivery | 96,478 | 1910.37 | 1.92 | 7.54 | — | — |
| Validation results | 20 | 6826.01 | 0.35 | 0.0 | — | — |
| Explorer orders | 99,441 | 3735.93 | 132.43 | 47.93 | 329.99 | 10.79 |
| Explorer items | 112,650 | 2632.63 | 104.84 | 52.64 | 515.65 | 20.21 |

## Method and limits

Run `python -m streamlit_app.benchmark_streamlit` from the repository root with the project environment active and MySQL available. Each service cache entry was cleared before one timed call. Three more calls in the same process supplied the median cached time. The script compared the returned DataFrames for equality. Streamlit used in-process memory storage in this command-line run. MySQL and operating system caches may have remained warm.

The benchmark measures service calls. Browser rendering, chart generation, interactive filter latency and file transfer are outside its scope. Frame sizes estimate the returned DataFrames only. The validation service reads both analytical views but returns just 20 checks, so its 0.00 MiB figure reflects rounding. The 97,819 customer and seller rows represent order–seller pairs.

## Decision

Retain the existing ten-minute cache. Validation had the slowest first call (6.83 seconds) and runs on a dedicated page. Preserve its data checks. The Explorer generated 10.79 MiB of order CSV in 329.99 ms and 20.21 MiB of item CSV in 515.65 ms. The original page serialized on every rerun. The accompanying update defers serialization until download and selects the preview rows before copying columns.

## Follow-up

Verify filtered downloads in the browser. Compare preview-only interactions on the same dataset with a warm cache. The timing above is a baseline. The service benchmark explicitly generates CSV, so it cannot measure time saved by deferring a page's download.
