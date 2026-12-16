"""Read and reconcile the two Phase 6 analytical views.

The caller supplies an open MySQL connection from src.data.db_connection
and remains responsible for closing it. These functions issue SELECTs only.
"""

from decimal import Decimal

import pandas as pd


def read_analytical_views(connection):
    """Return order-level and item-level DataFrames in that order."""
    def fetch(query):
        cursor = connection.cursor()
        try:
            cursor.execute(query)
            # Connector/Python's normal tuple cursor preserves DECIMAL values.
            return pd.DataFrame.from_records(
                cursor.fetchall(),
                columns=cursor.column_names,
                coerce_float=False,
            )
        finally:
            cursor.close()

    orders = fetch("SELECT * FROM ecommerce_analytics.vw_order_financials")
    items = fetch("SELECT * FROM ecommerce_analytics.vw_order_item_details")
    return orders, items


def validate_analytical_views(orders, items):
    """Reconcile against the verified Phase 6 Olist snapshot.

    Return a table of checks. Fail immediately if any check disagrees with
    the expected snapshot. Currency checks use Decimal rather than float.
    """

    def money_total(frame, column):
        values = frame[column].dropna()
        if not all(isinstance(value, Decimal) for value in values):
            raise TypeError(
                f"Expected Decimal values in {column}; check the cursor configuration."
            )
        return sum(values, Decimal("0.00"))

    order_keys = orders["order_id"]
    item_keys = items[["order_id", "order_item_id"]]
    delivered_orders = orders.loc[orders["order_status"].eq("delivered")]
    delivered_items = items.loc[items["order_status"].eq("delivered")]

    checks = [
        ("All orders", len(orders), 99441),
        ("All order items", len(items), 112650),
        ("Null order IDs", int(order_keys.isna().sum()), 0),
        ("Duplicate order IDs", int(order_keys.duplicated().sum()), 0),
        ("Null item key rows", int(item_keys.isna().any(axis=1).sum()), 0),
        ("Duplicate item keys", int(item_keys.duplicated().sum()), 0),
        ("Items without matching order", int((~items["order_id"].isin(order_keys)).sum()), 0),
        ("All merchandise", money_total(items, "price"), Decimal("13591643.70")),
        ("All freight", money_total(items, "freight_value"), Decimal("2251909.54")),
        ("All merchandise (orders)", money_total(orders, "total_item_price"), Decimal("13591643.70")),
        ("All freight (orders)", money_total(orders, "total_freight"), Decimal("2251909.54")),
        ("All recorded payments", money_total(orders, "total_payment"), Decimal("16008872.12")),
        ("Delivered orders", len(delivered_orders), 96478),
        ("Delivered items", len(delivered_items), 110197),
        ("Delivered purchasing customers", delivered_orders["customer_unique_id"].nunique(), 93358),
        ("Delivered merchandise (items)", money_total(delivered_items, "price"), Decimal("13221498.11")),
        ("Delivered merchandise (orders)", money_total(delivered_orders, "total_item_price"), Decimal("13221498.11")),
        ("Delivered freight (items)", money_total(delivered_items, "freight_value"), Decimal("2198275.64")),
        ("Delivered freight (orders)", money_total(delivered_orders, "total_freight"), Decimal("2198275.64")),
        ("Delivered recorded payments", money_total(delivered_orders, "total_payment"), Decimal("15422461.77")),
    ]

    results = pd.DataFrame(checks, columns=["Check", "Actual", "Expected"])
    results["Passed"] = results["Actual"] == results["Expected"]
    if not results["Passed"].all():
        failures = results.loc[~results["Passed"]]
        raise ValueError("Analytical view validation failed:\n" + failures.to_string(index=False))
    return results
