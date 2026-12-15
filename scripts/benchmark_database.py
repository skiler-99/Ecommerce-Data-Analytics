"""
Repeatable MySQL EXPLAIN ANALYZE benchmark for Phase 5.7.

Run from the project root:
    python -m scripts.benchmark_database

After the date-first index is implemented:
    python -m scripts.benchmark_database --stage after_a

After both analytical indexes are implemented:
    python -m scripts.benchmark_database --stage after

Only SELECT, EXPLAIN ANALYZE and session-local SET statements are used.
No database data or schema is modified.
"""

import argparse
import csv
import re
from contextlib import closing
from pathlib import Path
from statistics import median

from src.data.db_connection import database_session

PROJECT_ROOT = Path(__file__).resolve().parents[1]
WARMUPS = 1
RUNS = 5
EXPECTED_INDEX_COUNTS = {"before": 19, "after_a": 20, "after": 21}

# Same six SELECT statements as Section 8 of 04_create_indexes.sql.
# Expected result counts come from the user's exported baseline plans.
QUERIES = (
    ("Q1", "Primary key lookup", 1, """
        SELECT *
        FROM orders
        WHERE order_id = @sample_order_id
    """),
    ("Q2", "Product lookup", 1, """
        SELECT *
        FROM order_items
        WHERE product_id = @sample_product_id
    """),
    ("Q3", "Date range", 7269, """
        SELECT order_id, order_status, order_purchase_timestamp
        FROM orders
        WHERE order_purchase_timestamp >= '2018-01-01'
          AND order_purchase_timestamp < '2018-02-01'
    """),
    ("Q4", "Canceled orders", 625, """
        SELECT *
        FROM orders
        WHERE order_status = 'canceled'
    """),
    ("Q5", "Delivered orders", 96478, """
        SELECT *
        FROM orders
        WHERE order_status = 'delivered'
    """),
    ("Q6", "Status and date", 7069, """
        SELECT order_id, order_status, order_purchase_timestamp
        FROM orders
        WHERE order_status = 'delivered'
          AND order_purchase_timestamp >= '2018-01-01'
          AND order_purchase_timestamp < '2018-02-01'
    """),
)

# Accept ordinary decimals and scientific notation (e.g. 200e-6).
NUMBER = r"(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?"
TIMING = re.compile(
    rf"actual time=({NUMBER})\.\.({NUMBER}) "
    rf"rows=({NUMBER}) loops=(\d+)"
)


def fetch_tuple(cursor, size):
    result = cursor.fetchone()
    if not isinstance(result, tuple) or len(result) != size:
        raise RuntimeError("Unexpected database result.")
    return result


def parse_plan(plan):
    """Extract the root iterator's timing, rows and loop count."""
    root = next((line.strip() for line in plan.splitlines()
                 if line.strip()), "")
    match = TIMING.search(root)
    if match is None:
        raise RuntimeError(f"No root iterator timing found: {root}")

    first_ms, end_ms, rows, loops = match.groups()
    if int(loops) != 1:
        raise RuntimeError("Unexpected root loop count; inspect the plan.")

    row_count = float(rows)
    if not row_count.is_integer():
        raise RuntimeError("Unexpected fractional root row count.")

    return {
        "first_ms": float(first_ms),
        "end_ms": float(end_ms),
        "rows": int(row_count),
        "constant_plan": "Rows fetched before execution" in root,
        "root_operation": root.split("  (cost=", 1)[0],
    }


def run_plan(cursor, query):
    cursor.execute("EXPLAIN ANALYZE " + query.strip())
    result = fetch_tuple(cursor, 1)
    if not isinstance(result[0], str):
        raise RuntimeError("Expected a textual EXPLAIN ANALYZE plan.")
    plan = result[0]
    # Consume any remaining results before the next statement.
    if cursor.fetchall():
        raise RuntimeError("Unexpected extra plan rows.")
    return plan, parse_plan(plan)


def benchmark(stage):
    records = []
    raw_plans = []

    with database_session() as connection:
        with closing(connection.cursor()) as cursor:
            cursor.execute("SELECT DATABASE(), CURRENT_USER(), VERSION()")
            database, user, version = fetch_tuple(cursor, 3)

            if database != "ecommerce_analytics":
                raise RuntimeError("Incorrect target database.")
            if user != "ecommerce_app@localhost":
                raise RuntimeError("Incorrect application account.")

            cursor.execute("""
                SELECT COUNT(DISTINCT TABLE_NAME, INDEX_NAME)
                FROM information_schema.STATISTICS
                WHERE TABLE_SCHEMA = DATABASE()
            """)
            index_count = fetch_tuple(cursor, 1)[0]
            if not isinstance(index_count, int):
                raise RuntimeError("Expected an integer index count.")

            expected_count = EXPECTED_INDEX_COUNTS[stage]
            if index_count != expected_count:
                raise RuntimeError(
                    f"Stage {stage}: expected {expected_count} indexes; "
                    f"found {index_count}. Check index inventory."
                )

            cursor.execute("""
                SELECT INDEX_NAME, SEQ_IN_INDEX, COLUMN_NAME, IS_VISIBLE
                FROM information_schema.STATISTICS
                WHERE TABLE_SCHEMA = DATABASE()
                  AND TABLE_NAME = 'orders'
                ORDER BY INDEX_NAME, SEQ_IN_INDEX
            """)
            actual_order_indexes = set(cursor.fetchall())
            expected_order_indexes = {
                ("PRIMARY", 1, "order_id", "YES"),
                ("uq_orders_customer_id", 1, "customer_id", "YES"),
            }
            if stage in {"after_a", "after"}:
                expected_order_indexes.update({
                    ("idx_orders_purchase_status", 1, "order_purchase_timestamp", "YES"),
                    ("idx_orders_purchase_status", 2, "order_status", "YES"),
                })
            if stage == "after":
                expected_order_indexes.update({
                    ("idx_orders_status_purchase", 1, "order_status", "YES"),
                    ("idx_orders_status_purchase", 2, "order_purchase_timestamp", "YES"),
                })
            if actual_order_indexes != expected_order_indexes:
                raise RuntimeError(f"Stage {stage}: Orders index definition mismatch.")

            cursor.execute("""
                SET @sample_order_id = (SELECT MIN(order_id) FROM orders)
            """)
            cursor.execute("""
                SET @sample_product_id = (
                    SELECT MIN(product_id) FROM order_items
                )
            """)

            raw_plans.append(
                f"Stage: {stage}\nDatabase: {database}\n"
                f"MySQL version: {version}\nIndex count: {index_count}\n"
                f"Warm-ups per query: {WARMUPS}\n"
                f"Measured runs per query: {RUNS}\n"
            )

            for query_id, name, expected_rows, query in QUERIES:
                print(f"{query_id} - {name}", flush=True)
                timings = []
                operations = []
                constant_flags = []

                for run in range(WARMUPS + RUNS):
                    plan, metrics = run_plan(cursor, query)

                    if metrics["rows"] != expected_rows:
                        raise RuntimeError(
                            f"{query_id}: expected {expected_rows} rows, "
                            f"got {metrics['rows']}."
                        )

                    label = ("Warm-up" if run < WARMUPS
                             else f"Run {run - WARMUPS + 1}")
                    raw_plans.append(
                        f"\n{'=' * 70}\n{query_id} - {name} - {label}\n"
                        f"SQL:\n{query.strip()}\n\n{plan.rstrip()}\n"
                    )

                    if run >= WARMUPS:
                        timings.append(metrics["end_ms"])
                        operations.append(metrics["root_operation"])
                        constant_flags.append(metrics["constant_plan"])
                        print(f"  {label}: {metrics['end_ms']:.12g} ms",
                              flush=True)

                # Constant-table plans omit the actual pre-execution lookup.
                # Keep all observed times, but do not treat them as a
                # representative lookup median for before/after comparison.
                comparable = not any(constant_flags)
                median_ms = median(timings) if comparable else None
                note = (
                    "Root iterator timing includes EXPLAIN ANALYZE overhead."
                    if comparable else
                    "Rows fetched before execution; representative lookup "
                    "median unavailable. Raw iterator timings retained."
                )
                if len(set(operations)) > 1:
                    note += " Root execution operation varied across runs."

                record = {
                    "stage": stage,
                    "query_id": query_id,
                    "query_name": name,
                    "mysql_version": version,
                    "index_count": index_count,
                    "warmup_runs": WARMUPS,
                    "measured_runs": RUNS,
                    "actual_rows": expected_rows,
                    **{f"run_{i}_ms": v
                       for i, v in enumerate(timings, start=1)},
                    "median_ms": median_ms if comparable else "",
                    "root_operation": " | ".join(dict.fromkeys(operations)),
                    "notes": note,
                }
                records.append(record)
                print("  Median: " + (
                    f"{median_ms:.12g} ms" if median_ms is not None
                    else "N/A (constant-table optimization)"
                ), flush=True)

    return records, raw_plans


def main():
    parser = argparse.ArgumentParser(
        description="Measure the six Phase 5.7 benchmark queries.",
        allow_abbrev=False,
    )
    parser.add_argument("--stage", choices=("before", "after_a", "after"), default="before")
    parser.add_argument("--overwrite", action="store_true",
                        help="Explicitly replace existing results for this stage.")
    args = parser.parse_args()

    stem = {
        "before": "database_performance_baseline",
        "after_a": "database_performance_after_a",
        "after": "database_performance_after",
    }[args.stage]
    csv_path = PROJECT_ROOT / "reports" / f"{stem}.csv"
    plan_path = PROJECT_ROOT / "data" / "exports" / f"{stem}_plans.txt"

    if not args.overwrite and (csv_path.exists() or plan_path.exists()):
        parser.error("Output exists. Preserve it or use --overwrite explicitly.")

    records, raw_plans = benchmark(args.stage)

    csv_path.parent.mkdir(parents=True, exist_ok=True)
    plan_path.parent.mkdir(parents=True, exist_ok=True)
    with csv_path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)

    plan_path.write_text("\n".join(raw_plans), encoding="utf-8")

    print("\nBENCHMARK COMPLETED")
    print(f"Queries: {len(records)}")
    print(f"Warm-up executions: {len(records) * WARMUPS}")
    print(f"Measured executions: {len(records) * RUNS}")
    print(f"Summary: {csv_path}")
    print(f"Execution plans: {plan_path}")
    print("No database records or indexes modified.")


if __name__ == "__main__":
    main()
