"""Run from repository root: python -m streamlit_app.validate_explorer

Read-only integration checks for the original Olist snapshot. No exports are saved.
"""
from contextlib import closing
from decimal import Decimal
from io import BytesIO
from time import perf_counter

import pandas as pd
from mysql.connector import Error as MySQLError

from src.data.db_connection import database_session
from streamlit_app.services.explorer import QUERIES, prepare, select_rows, export_csv


def read_views():
    frames = []
    with database_session() as db:
        for name in ("Orders", "Order items"):
            start = perf_counter()
            with closing(db.cursor()) as cur:
                cur.execute(QUERIES[name])
                raw = pd.DataFrame.from_records(cur.fetchall(), columns=cur.column_names,
                                                coerce_float=False)
            frames.append(prepare(raw, name))
            print(f"{name} query and preparation: {perf_counter()-start:.2f} s")
    return frames


def validate(orders, items):
    results = []

    def check(name, actual, expected):
        ok = bool(actual == expected)
        results.append(ok)
        print(f"{'PASS' if ok else 'FAIL'}  {name}: {actual}" +
              ("" if ok else f" (expected {expected})"))

    def total(frame):
        return sum(frame.merchandise_brl.dropna(), Decimal("0.00"))

    check("Orders", len(orders), 99441)
    check("Item rows", len(items), 112650)
    check("Distinct orders with items", items.order_id.nunique(), 98666)
    check("Item rows without a matching order", (~items.order_id.isin(orders.order_id)).sum(), 0)
    missing = orders.loc[~orders.order_id.isin(items.order_id)]
    check("Orders without item rows", len(missing), 775)
    check("Delivered orders without item rows", missing.order_status.eq("delivered").sum(), 0)
    print("Orders without items by status:", missing.order_status.value_counts().to_dict())

    start, end = orders.purchase_date.min(), orders.purchase_date.max()
    status = {"order_status": "delivered"}
    delivered = select_rows(orders, start, end, status, "")
    lines = select_rows(items, start, end, status, "")
    check("Delivered orders", len(delivered), 96478)
    check("Delivered items", len(lines), 110197)
    check("Delivered order merchandise", total(delivered), Decimal("13221498.11"))
    check("Delivered item merchandise", total(lines), Decimal("13221498.11"))
    totals = lines.groupby("order_id").merchandise_brl.sum()
    amounts = delivered.set_index("order_id").merchandise_brl
    a, b = amounts.align(totals, join="outer")
    check("Delivered order totals differing from item sums", (a.isna() | b.isna() | a.ne(b)).sum(), 0)
    sp = select_rows(orders, start, end, dict(status, customer_state="SP"), "")
    check("SP delivered orders", len(sp), 40501)
    check("SP merchandise", total(sp), Decimal("5067633.16"))
    category = select_rows(items, start, end, status, "HEALTH_BEAUTY")
    check("Category search (case insensitive)", len(category), 9465)
    check("Health Beauty merchandise", total(category), Decimal("1233131.72"))
    check("Literal search for .*", len(select_rows(items, start, end, {}, ".*")), 0)
    day = orders.purchase_date.min()
    check("Inclusive single-day selection", len(select_rows(orders, day, day, {}, "")),
          orders.purchase_date.eq(day).sum())

    columns = ["purchase_date", "merchandise_brl"]
    raw = export_csv(sp, columns)
    restored = pd.read_csv(BytesIO(raw), dtype=str, encoding="utf-8-sig")
    check("CSV selected columns", list(restored.columns), columns)
    check("CSV rows beyond preview", len(restored), len(sp))
    check("CSV merchandise to the cent", sum(map(Decimal, restored.merchandise_brl)), Decimal("5067633.16"))
    print(f"\n{sum(results)} of {len(results)} checks passed")
    return all(results)


if __name__ == "__main__":
    try:
        passed = validate(*read_views())
    except MySQLError as exc:
        raise SystemExit(f"MySQL error {exc.errno}. Check local connection and view permissions.") from None
    except ValueError:
        raise SystemExit("Check database settings, row keys, purchase dates and export values.") from None
    raise SystemExit(0 if passed else 1)
