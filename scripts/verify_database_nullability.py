
"""
Post-ingestion missing-value reconciliation.

Project: E-Commerce Sales Analytics Platform
"""

import csv

from src.data.ingest_data import (
    PROJECT_ROOT,
    TABLE_CONFIG,
    load_schema_metadata,
    get_table_metadata
)

AUDIT_PATH = (
    PROJECT_ROOT
    / "data"
    / "exports"
    / "database_nullability_audit.csv"
)

EXPECTED_TOTAL_COLUMNS = 195
EXPECTED_NULLABLE_COLUMNS = 52
EXPECTED_TOTAL_MISSING = 158_950

def verify_database_nullability():
    """Reconcile database NULL counts with CSV metadata."""

    metadata = load_schema_metadata()

    expected = {}

    # Build expected column-level results

    for table_name in TABLE_CONFIG:

        table_metadata = get_table_metadata(
            metadata, table_name
        )

        for column_name, missing_count in zip(
            table_metadata["Column_Name"],
            table_metadata["Missing_Values"]
        ):

            missing_count = int(missing_count)

            expected[(table_name, column_name)] = (
                "YES" if missing_count > 0 else "NO",
                missing_count
            )

    # Include database-generated surrogate key

    expected[("geolocation", "geolocation_id")] = (
        "NO",
        0
    )

    # Read exported MySQL audit

    actual = {}

    with AUDIT_PATH.open(
        mode="r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.DictReader(file)

        for row in reader:

            key = (
                row["table_name"],
                row["column_name"]
            )

            if key in actual:
                raise ValueError(
                    f"Duplicate audit column: {key}"
                )

            actual[key] = (
                row["is_nullable"],
                int(row["missing_values"])
            )

    # Verify column inventory

    if set(actual) != set(expected):

        missing = set(expected) - set(actual)
        unexpected = set(actual) - set(expected)

        raise RuntimeError(
            f"Column inventory mismatch.\n"
            f"Missing: {missing}\n"
            f"Unexpected: {unexpected}"
        )

    # Compare individual column results

    mismatches = []

    for key, expected_result in expected.items():

        actual_result = actual[key]

        if actual_result != expected_result:

            mismatches.append(
                (key, expected_result, actual_result)
            )

    if mismatches:

        for key, expected_result, actual_result in mismatches:

            print(
                f"Mismatch: {key} | "
                f"Expected: {expected_result} | "
                f"Actual: {actual_result}"
            )

        raise RuntimeError(
            "Database nullability reconciliation failed."
        )

    # Consolidated metrics

    total_columns = len(actual)

    nullable_columns = sum(
        nullable == "YES"
        for nullable, count in actual.values()
    )

    non_nullable_columns = (
        total_columns - nullable_columns
    )

    columns_with_missing = sum(
        count > 0
        for nullable, count in actual.values()
    )

    total_missing = sum(
        count
        for nullable, count in actual.values()
    )

    invalid_nulls = sum(
        count
        for nullable, count in actual.values()
        if nullable == "NO"
    )

    if (
        total_columns != EXPECTED_TOTAL_COLUMNS
        or nullable_columns != EXPECTED_NULLABLE_COLUMNS
        or columns_with_missing != EXPECTED_NULLABLE_COLUMNS
        or total_missing != EXPECTED_TOTAL_MISSING
        or invalid_nulls != 0
    ):
        raise RuntimeError(
            "Consolidated NULL validation failed."
        )

    print("=" * 75)
    print("DATABASE NULLABILITY RECONCILIATION")
    print("=" * 75)

    print(f"Validated columns: {total_columns}")
    print(f"Nullable columns: {nullable_columns}")
    print(f"Non-nullable columns: {non_nullable_columns}")
    print(f"Columns with NULL values: {columns_with_missing}")
    print(f"Total NULL values: {total_missing:,}")
    print(f"Invalid NULL values: {invalid_nulls}")
    print(f"Column mismatches: {len(mismatches)}")

    print("-" * 75)
    print("Database nullability reconciliation: PASSED")

if __name__ == "__main__":
    verify_database_nullability()