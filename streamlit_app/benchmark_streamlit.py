"""Run from the repo root with python -m streamlit_app.benchmark_streamlit.

Read-only MySQL service benchmark. Run in a separate CLI process, never as an
app page. Measures in-process Streamlit data cache, not browser rendering.
"""
import csv
import gc
import platform
from datetime import datetime, timezone
from pathlib import Path
from statistics import median
from time import perf_counter

import pandas as pd
import streamlit as st

from streamlit_app.services import (
    overview, sales, customer_seller, geography, logistics, snapshot, explorer,
)

CASES = [
    ("Overview", overview.load_orders, (), 99441),
    ("Sales", sales.load_items, (), 110197),
    ("Customers and sellers", customer_seller.load_activity, (), None),
    ("Geography", geography.load_geography, (), 110197),
    ("Delivery", logistics.load_logistics, (), 96478),
    ("Validation results", snapshot.load_snapshot_checks, (), 20),
    ("Explorer orders", explorer.load_view, ("Orders",), 99441),
    ("Explorer items", explorer.load_view, ("Order items",), 112650),
]


def timed(fn, *args):
    start = perf_counter()
    result = fn(*args)
    return result, (perf_counter() - start) * 1000


def measure(name, loader, args, expected):
    loader.clear(*args)
    first, cold = timed(loader, *args)
    if expected is not None and len(first) != expected:
        raise ValueError(f"{name} returned {len(first)} rows, expected {expected}")
    if first.empty:
        raise ValueError(f"{name} returned no rows")
    warm = []
    for _ in range(3):
        repeat, elapsed = timed(loader, *args)
        warm.append(elapsed)
        if not first.equals(repeat):
            raise ValueError(f"{name} changed between reads")
        del repeat
    mid = median(warm)
    row = dict(service=name, rows=len(first), first_ms=round(cold, 2),
               cached_median_ms=round(mid, 2), cached_runs=3,
               speedup=round(cold/mid, 2) if mid else None,
               dataframe_mib=round(first.memory_usage(index=True, deep=True).sum()/2**20, 2),
               csv_ms=None, csv_mib=None)
    if name.startswith("Explorer "):
        blob, elapsed = timed(explorer.export_csv, first, list(first.columns))
        row.update(csv_ms=round(elapsed, 2), csv_mib=round(len(blob)/2**20, 2))
        del blob
    loader.clear(*args)
    return row


def main():
    stamp = datetime.now(timezone.utc)
    rows = []
    for case in CASES:
        print(f"Testing {case[0]}...", flush=True)
        row = measure(*case)
        rows.append(row)
        print(f"  First {row['first_ms']} ms | cached median {row['cached_median_ms']} ms"
              + (f" | CSV {row['csv_ms']} ms" if row['csv_ms'] is not None else ""))
        gc.collect()
    folder = Path(__file__).resolve().parent / "performance"
    folder.mkdir(exist_ok=True)
    output = folder / f"service_timings_{stamp:%Y%m%d_%H%M%S_%f}.csv"
    for row in rows:
        row.update(run_utc=stamp.isoformat(), python=platform.python_version(),
                   pandas=pd.__version__, streamlit=st.__version__)
    with output.open("x", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"Completed {len(rows)} service benchmarks. All repeated reads matched.")
    print(f"Saved {output}")


if __name__ == "__main__":
    main()
