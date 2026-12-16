"""One-time recovery of complete city performance export for the Olist snapshot.

Run from the repository root using the existing virtual environment:
    python scripts/export_city_performance.py
The helper makes only a SELECT, prompts for the local app password, checks
the verified snapshot baselines, and writes a CSV only after validation.
"""
from __future__ import annotations

import argparse
import csv
from getpass import getpass
from pathlib import Path

import mysql.connector

EXPECTED_GROUPS = 4171
EXPECTED_ITEMS = 109655

QUERY = """
SELECT
    v.customer_state,
    v.customer_city_normalized AS customer_city,
    COUNT(DISTINCT v.customer_unique_id) AS purchasing_customers,
    COUNT(DISTINCT v.order_id) AS delivered_orders,
    COUNT(*) AS total_items,
    ROUND(SUM(v.price), 2) AS merchandise_value_brl,
    ROUND(SUM(v.freight_value), 2) AS freight_value_brl,
    ROUND(
        SUM(v.price) / NULLIF(COUNT(DISTINCT v.order_id), 0),
        2
    ) AS average_order_value_brl
FROM vw_order_item_details AS v
INNER JOIN customers AS c ON v.customer_id = c.customer_id
WHERE v.order_status = 'delivered'
    AND c.is_valid_customer_city_analysis = 1
GROUP BY v.customer_state, v.customer_city_normalized
ORDER BY merchandise_value_brl DESC, v.customer_state, customer_city
"""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output", type=Path,
        default=Path("data/exports/customer_city_performance_full.csv"),
    )
    args = parser.parse_args()

    password = getpass("MySQL password for ecommerce_app: ")
    conn = mysql.connector.connect(
        host="127.0.0.1",
        port=3306,
        database="ecommerce_analytics",
        user="ecommerce_app",
        password=password,
        connection_timeout=10,
        autocommit=False,
    )
    try:
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(QUERY)
            rows = cursor.fetchall()
            columns = cursor.column_names
        finally:
            cursor.close()
    finally:
        conn.close()

    groups = len(rows)
    unique_groups = len({(r["customer_state"], r["customer_city"]) for r in rows})
    items = sum(int(r["total_items"]) for r in rows)
    print(f"City-state groups: {groups:,}")
    print(f"Unique groups: {unique_groups:,}")
    print(f"Eligible items: {items:,}")

    if (groups, unique_groups, items) != (
        EXPECTED_GROUPS, EXPECTED_GROUPS, EXPECTED_ITEMS
    ):
        raise SystemExit("Validation FAILED — output not written. Check database snapshot.")

    # Write to a temporary file first to avoid leaving a partial CSV.
    target = args.output
    if target.exists():
        raise SystemExit(f"Output exists: {target}. Choose a new --output or remove it after review.")
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_suffix(target.suffix + ".tmp")
    try:
        with temporary.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=columns)
            writer.writeheader()
            writer.writerows(rows)
        with temporary.open(newline="", encoding="utf-8") as handle:
            check_rows = list(csv.DictReader(handle))
        if len(check_rows) != EXPECTED_GROUPS or sum(
            int(r["total_items"]) for r in check_rows
        ) != EXPECTED_ITEMS:
            raise RuntimeError("CSV round-trip validation failed")
        temporary.rename(target)
    finally:
        if temporary.exists():
            temporary.unlink()

    print(f"CSV saved: {target.resolve()}")
    print("Complete city export: PASSED")


if __name__ == "__main__":
    main()
