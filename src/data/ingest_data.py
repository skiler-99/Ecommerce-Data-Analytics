
"""
Automated MySQL data ingestion pipeline.

Project: E-Commerce Sales Analytics Platform

Purpose:
    Transfer validated processed CSV datasets into MySQL
    while preserving data types and relational integrity.
"""

import csv
import math
import re
import pandas as pd

import argparse

from pathlib import Path
from contextlib import closing
from dataclasses import dataclass

from decimal import Decimal
from datetime import datetime
from itertools import islice

from src.data.db_connection import database_session

# ============================================================
# PROJECT CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

PROCESSED_DATA_PATH = PROJECT_ROOT / "data" / "processed"

REPORTS_PATH = PROJECT_ROOT / "reports"

METADATA_PATH = REPORTS_PATH / "processed_schema_metadata.csv"

DEFAULT_BATCH_SIZE = 1000

EXPECTED_TOTAL_ROWS = 1_308_108

EXPECTED_CSV_COLUMNS = 194


# ============================================================
# TABLE CONFIGURATION
# Ordered according to foreign key dependencies
# ============================================================

TABLE_CONFIG = {

    "category_translation": {
        "dataset": "Category Translation",
        "filename": "category_translation_cleaned.csv",
        "expected_rows": 73,
        "expected_columns": 3
    },

    "geolocation_zip_lookup": {
        "dataset": "Geolocation ZIP Lookup",
        "filename": "geolocation_zip_lookup.csv",
        "expected_rows": 19015,
        "expected_columns": 29
    },

    "customers": {
        "dataset": "Customers",
        "filename": "customers_cleaned.csv",
        "expected_rows": 99441,
        "expected_columns": 34
    },

    "sellers": {
        "dataset": "Sellers",
        "filename": "sellers_cleaned.csv",
        "expected_rows": 3095,
        "expected_columns": 33
    },

    "products": {
        "dataset": "Products",
        "filename": "products_cleaned.csv",
        "expected_rows": 32951,
        "expected_columns": 26
    },

    "geolocation": {
        "dataset": "Geolocation",
        "filename": "geolocation_cleaned.csv",
        "expected_rows": 738332,
        "expected_columns": 15
    },

    "orders": {
        "dataset": "Orders",
        "filename": "orders_cleaned.csv",
        "expected_rows": 99441,
        "expected_columns": 26
    },

    "order_items": {
        "dataset": "Order Items",
        "filename": "order_items_cleaned.csv",
        "expected_rows": 112650,
        "expected_columns": 8
    },

    "payments": {
        "dataset": "Payments",
        "filename": "payments_cleaned.csv",
        "expected_rows": 103886,
        "expected_columns": 9
    },

    "reviews": {
        "dataset": "Reviews",
        "filename": "reviews_cleaned.csv",
        "expected_rows": 99224,
        "expected_columns": 11
    }
}


# ============================================================
# MYSQL COLUMN METADATA
# ============================================================

@dataclass(frozen=True)
class MySQLColumn:
    """Metadata describing a MySQL database column."""

    name: str
    data_type: str
    column_type: str
    nullable: bool
    extra: str


# ============================================================
# METADATA MANAGEMENT
# ============================================================

def load_schema_metadata():
    """Load and validate the existing processed schema metadata."""

    if not METADATA_PATH.is_file():
        raise FileNotFoundError(
            f"Schema metadata not found: {METADATA_PATH}"
        )

    metadata = pd.read_csv(METADATA_PATH)

    required_columns = {
        "Dataset",
        "Column_Position",
        "Column_Name",
        "Pandas_Data_Type",
        "Missing_Values",
        "Contains_Missing_Values"
    }

    missing_columns = required_columns - set(metadata.columns)

    if missing_columns:
        raise ValueError(
            f"Metadata columns missing: {missing_columns}"
        )

    if len(metadata) != EXPECTED_CSV_COLUMNS:
        raise ValueError(
            "Unexpected number of schema definitions."
        )

    if metadata.duplicated(
        subset=["Dataset", "Column_Name"]
    ).any():
        raise ValueError(
            "Duplicate column definitions detected."
        )

    expected_datasets = {
        config["dataset"]
        for config in TABLE_CONFIG.values()
    }

    if set(metadata["Dataset"]) != expected_datasets:
        raise ValueError(
            "Metadata dataset inventory mismatch."
        )

    return metadata


def get_table_metadata(metadata, table_name):
    """Return ordered schema metadata for a specific table."""

    if table_name not in TABLE_CONFIG:
        raise ValueError(f"Unknown table: {table_name}")

    config = TABLE_CONFIG[table_name]

    table_metadata = metadata.loc[
        metadata["Dataset"].eq(config["dataset"])
    ].sort_values("Column_Position").reset_index(drop=True)

    if len(table_metadata) != config["expected_columns"]:
        raise ValueError(
            f"Column count mismatch for {table_name}"
        )

    expected_positions = list(
        range(1, config["expected_columns"] + 1)
    )

    if table_metadata["Column_Position"].tolist() != expected_positions:
        raise ValueError(
            f"Invalid column positions for {table_name}"
        )

    return table_metadata



# ============================================================
# CONFIGURATION VERIFICATION
# ============================================================

def verify_ingestion_configuration():
    """Verify ingestion configuration and input file availability."""

    metadata = load_schema_metadata()

    total_rows = 0
    total_columns = 0

    print("=" * 75)
    print("INGESTION CONFIGURATION VERIFICATION")
    print("=" * 75)

    for position, (table_name, config) in enumerate(
        TABLE_CONFIG.items(), start=1
    ):

        file_path = PROCESSED_DATA_PATH / config["filename"]

        if not file_path.is_file():
            raise FileNotFoundError(
                f"Processed dataset not found: {file_path}"
            )

        table_metadata = get_table_metadata(
            metadata, table_name
        )

        # Read CSV header only
        csv_columns = pd.read_csv(
            file_path,
            nrows=0,
            encoding="utf-8"
        ).columns.tolist()

        if csv_columns != table_metadata["Column_Name"].tolist():
            raise ValueError(
                f"CSV header mismatch for {table_name}"
            )

        total_rows += config["expected_rows"]
        total_columns += len(table_metadata)

        print(
            f"{position:02d}. {table_name:<25}"
            f" | Expected rows: {config['expected_rows']:>8,}"
            f" | Columns: {len(table_metadata):>2}"
            f" | PASS"
        )

    if total_rows != EXPECTED_TOTAL_ROWS:
        raise ValueError("Configured record total mismatch.")

    if total_columns != EXPECTED_CSV_COLUMNS:
        raise ValueError("Configured column total mismatch.")

    print("-" * 75)
    print(f"Configured tables: {len(TABLE_CONFIG)}")
    print(f"Expected records: {total_rows:,}")
    print(f"CSV column definitions: {total_columns}")
    print(f"Default batch size: {DEFAULT_BATCH_SIZE:,}")
    print("Configuration verification: PASSED")
    print("No data inserted into MySQL.")


def load_mysql_schema():
    """Retrieve the actual MySQL physical schema."""

    query = """
        SELECT
            TABLE_NAME,
            COLUMN_NAME,
            DATA_TYPE,
            COLUMN_TYPE,
            IS_NULLABLE,
            EXTRA
        FROM information_schema.COLUMNS
        WHERE TABLE_SCHEMA = DATABASE()
        ORDER BY TABLE_NAME, ORDINAL_POSITION
    """

    schema: dict[str, list[MySQLColumn]] = {}

    with database_session() as connection:

        with closing(connection.cursor()) as cursor:

            cursor.execute(query)

            for row in cursor.fetchall():

                if not isinstance(row, tuple) or len(row) != 6:
                    raise RuntimeError(
                        "Unexpected MySQL metadata result."
                    )

                column = MySQLColumn(
                    name=str(row[1]),
                    data_type=str(row[2]),
                    column_type=str(row[3]),
                    nullable=row[4] == "YES",
                    extra=str(row[5])
                )

                table_name = str(row[0])

                schema.setdefault(
                    table_name, []
                ).append(column)

    return schema


def validate_mysql_schema(metadata, mysql_schema):
    """Validate alignment between CSV and MySQL schemas."""

    if set(mysql_schema) != set(TABLE_CONFIG):
        raise ValueError("MySQL table inventory mismatch.")

    total_mysql_columns = 0
    total_insertable_columns = 0
    generated_columns = []

    print("\n" + "=" * 75)
    print("MYSQL SCHEMA ALIGNMENT VERIFICATION")
    print("=" * 75)

    for table_name in TABLE_CONFIG:

        table_metadata = get_table_metadata(
            metadata, table_name
        )

        expected_columns = (
            table_metadata["Column_Name"].tolist()
        )

        mysql_columns = mysql_schema[table_name]

        insertable_columns = []

        for column in mysql_columns:

            if "auto_increment" in column.extra.lower():

                generated_columns.append(
                    (table_name, column.name)
                )

            else:
                insertable_columns.append(column.name)

        if insertable_columns != expected_columns:
            raise ValueError(
                f"MySQL column mismatch for {table_name}"
            )

        total_mysql_columns += len(mysql_columns)

        total_insertable_columns += len(
            insertable_columns
        )

        print(
            f"{table_name:<25}"
            f" | CSV: {len(expected_columns):>2}"
            f" | MySQL: {len(mysql_columns):>2}"
            f" | PASS"
        )

    if generated_columns != [
        ("geolocation", "geolocation_id")
    ]:
        raise ValueError(
            "Unexpected auto-increment column configuration."
        )

    if total_mysql_columns != EXPECTED_CSV_COLUMNS + 1:
        raise ValueError("MySQL column total mismatch.")

    if total_insertable_columns != EXPECTED_CSV_COLUMNS:
        raise ValueError("Insertable column total mismatch.")

    print("-" * 75)

    print(f"MySQL columns: {total_mysql_columns}")

    print(
        f"Insertable columns: {total_insertable_columns}"
    )

    print(f"Auto-increment columns: {len(generated_columns)}")

    data_types = {
        column.data_type
        for columns in mysql_schema.values()
        for column in columns
    }

    print("Detected SQL data types:")
    print(", ".join(sorted(data_types)))

    print("MySQL schema alignment: PASSED")

# ============================================================
# DATA TYPE CONVERSION
# ============================================================

def convert_value(value: str, column: MySQLColumn):
    """Convert a CSV field into a MySQL-compatible value."""

    # 1. Handle missing values
    if value == "":
        if column.nullable:
            return None

        raise ValueError(
            f"NULL not allowed in column: {column.name}"
        )

    data_type = column.data_type.lower()
    column_type = column.column_type.lower()

    # 2. Preserve textual values
    if data_type in {"char", "varchar", "text"}:
        return value

    # 3. Convert Boolean flags
    if column_type == "tinyint(1)":

        if value == "True":
            return True

        if value == "False":
            return False

        raise ValueError(
            f"Invalid Boolean value in {column.name}"
        )

    # 4. Convert integer values
    if data_type in {"tinyint", "int", "bigint"}:

        number = Decimal(value)

        if not number.is_finite():
            raise ValueError(
                f"Non-finite integer in {column.name}"
            )

        if number != number.to_integral_value():
            raise ValueError(
                f"Non-integral value in {column.name}"
            )

        integer_bits = {
            "tinyint": 8,
            "int": 32,
            "bigint": 64
        }

        bits = integer_bits[data_type]

        if "unsigned" in column_type:
            minimum = 0
            maximum = (2 ** bits) - 1
        else:
            minimum = -(2 ** (bits - 1))
            maximum = (2 ** (bits - 1)) - 1

        if not minimum <= number <= maximum:
            raise ValueError(
                f"Integer out of range in {column.name}"
            )

        return int(number)

    # 5. Convert exact decimal values
    if data_type == "decimal":

        number = Decimal(value)

        if not number.is_finite():
            raise ValueError(
                f"Invalid decimal in {column.name}"
            )

        match = re.fullmatch(
            r"decimal\((\d+),(\d+)\)",
            column_type
        )

        if match is None:
            raise ValueError(
                f"Unsupported decimal type: {column_type}"
            )

        precision = int(match.group(1))
        scale = int(match.group(2))

        limit = Decimal(10) ** (precision - scale)

        if abs(number) >= limit:
            raise ValueError(
                f"Decimal out of range in {column.name}"
            )

        quantum = Decimal(1).scaleb(-scale)
        normalized = number.quantize(quantum)

        if normalized != number:
            raise ValueError(
                f"Decimal precision loss in {column.name}"
            )

        return normalized

    # 6. Convert floating-point values
    if data_type == "double":

        number = float(value)

        if not math.isfinite(number):
            raise ValueError(
                f"Invalid floating-point value in {column.name}"
            )

        return number

    # 7. Convert datetime values
    if data_type == "datetime":

        return datetime.strptime(
            value,
            "%Y-%m-%d %H:%M:%S"
        )

    # 8. Reject unsupported SQL data types
    raise ValueError(
        f"Unsupported MySQL data type: {data_type}"
    )



# ============================================================
# DATA CONVERSION VERIFICATION
# ============================================================

def verify_value_conversion(
    mysql_schema,
    sample_size: int = 100
):
    """Test conversion using actual processed CSV records."""

    total_sampled_rows = 0
    total_converted_values = 0

    print("\n" + "=" * 75)
    print("DATA TYPE CONVERSION VERIFICATION")
    print("=" * 75)

    for table_name, config in TABLE_CONFIG.items():

        file_path = (
            PROCESSED_DATA_PATH / config["filename"]
        )

        columns = [
            column
            for column in mysql_schema[table_name]
            if "auto_increment" not in column.extra.lower()
        ]

        sampled_rows = 0
        converted_values = 0

        with file_path.open(
            mode="r",
            encoding="utf-8",
            newline=""
        ) as file:

            reader = csv.reader(file, strict=True)

            headers = next(reader)

            expected_headers = [
                column.name for column in columns
            ]

            if headers != expected_headers:
                raise ValueError(
                    f"CSV header mismatch: {table_name}"
                )

            for row_number, row in enumerate(
                islice(reader, sample_size),
                start=1
            ):

                if len(row) != len(columns):
                    raise ValueError(
                        f"Invalid row width: "
                        f"{table_name}, row {row_number}"
                    )

                for value, column in zip(row, columns):

                    try:
                        convert_value(value, column)

                    except (ValueError, ArithmeticError) as error:
                        raise ValueError(
                            f"Conversion failed: "
                            f"table={table_name}, "
                            f"row={row_number}, "
                            f"column={column.name}"
                        ) from error

                    converted_values += 1

                sampled_rows += 1

        expected_sample = min(
            sample_size,
            config["expected_rows"]
        )

        if sampled_rows != expected_sample:
            raise ValueError(
                f"Unexpected sample size: {table_name}"
            )

        total_sampled_rows += sampled_rows
        total_converted_values += converted_values

        print(
            f"{table_name:<25}"
            f" | Rows: {sampled_rows:>3}"
            f" | Values: {converted_values:>5,}"
            f" | PASS"
        )

    print("-" * 75)

    print(f"Sampled records: {total_sampled_rows:,}")

    print(
        f"Converted values: {total_converted_values:,}"
    )

    print("Data conversion verification: PASSED")
    print("No data inserted into MySQL.")


# ============================================================
# PARAMETERIZED SQL GENERATION
# ============================================================

def get_insertable_columns(mysql_schema, table_name):
    """Return columns that require CSV values."""

    if table_name not in TABLE_CONFIG:
        raise ValueError(
            f"Unknown table: {table_name}"
        )

    return [
        column
        for column in mysql_schema[table_name]
        if "auto_increment" not in column.extra.lower()
    ]


def quote_identifier(identifier: str) -> str:
    """Validate and quote a SQL identifier."""

    if not re.fullmatch(
        r"[A-Za-z_][A-Za-z0-9_]*",
        identifier
    ):
        raise ValueError(
            f"Invalid SQL identifier: {identifier}"
        )

    return f"`{identifier}`"


def build_insert_query(table_name, columns):
    """Generate a parameterized INSERT statement."""

    if table_name not in TABLE_CONFIG:
        raise ValueError(
            f"Unknown table: {table_name}"
        )

    if not columns:
        raise ValueError(
            "No insertable columns available."
        )

    column_names = ", ".join(
        quote_identifier(column.name)
        for column in columns
    )

    placeholders = ", ".join(
        ["%s"] * len(columns)
    )

    query = (
        f"INSERT INTO {quote_identifier(table_name)} "
        f"({column_names}) "
        f"VALUES ({placeholders})"
    )

    return query


# ============================================================
# CONVERTED ROW GENERATOR
# ============================================================

def iter_converted_rows(table_name, columns):
    """Yield converted CSV records one at a time."""

    config = TABLE_CONFIG[table_name]

    file_path = (
        PROCESSED_DATA_PATH / config["filename"]
    )

    with file_path.open(
        mode="r",
        encoding="utf-8",
        newline=""
    ) as file:

        reader = csv.reader(file, strict=True)

        headers = next(reader, None)

        expected_headers = [
            column.name for column in columns
        ]

        if headers != expected_headers:
            raise ValueError(
                f"CSV header mismatch: {table_name}"
            )

        for row_number, row in enumerate(
            reader, start=1
        ):

            if len(row) != len(columns):
                raise ValueError(
                    f"Invalid row width: "
                    f"{table_name}, row {row_number}"
                )

            converted_row = []

            for value, column in zip(row, columns):

                try:
                    converted_value = convert_value(
                        value, column
                    )

                except (ValueError, ArithmeticError) as error:
                    raise ValueError(
                        f"Conversion failed: "
                        f"table={table_name}, "
                        f"row={row_number}, "
                        f"column={column.name}"
                    ) from error

                converted_row.append(
                    converted_value
                )

            yield tuple(converted_row)


# ============================================================
# BATCH GENERATOR
# ============================================================

def iter_batches(rows, batch_size: int):
    """Group incoming records into fixed-size batches."""

    if batch_size <= 0:
        raise ValueError(
            "Batch size must be greater than zero."
        )

    batch = []

    for row in rows:

        batch.append(row)

        if len(batch) == batch_size:

            yield batch

            batch = []

    # Yield the final incomplete batch
    if batch:
        yield batch


# ============================================================
# BATCH INSERTION
# ============================================================

def insert_batch(cursor, query, batch):
    """Insert one batch using parameterized SQL."""

    if not batch:
        return 0

    cursor.executemany(query, batch)

    inserted_rows = cursor.rowcount

    if inserted_rows != len(batch):
        raise RuntimeError(
            f"Batch insertion mismatch: "
            f"expected={len(batch)}, "
            f"actual={inserted_rows}"
        )

    return inserted_rows


# ============================================================
# DATABASE READINESS AND ROW COUNT VERIFICATION
# ============================================================

def get_table_row_count(cursor, table_name):
    """Retrieve the exact number of records in a table."""

    if table_name not in TABLE_CONFIG:
        raise ValueError(
            f"Unknown table: {table_name}"
        )

    query = (
        f"SELECT COUNT(*) "
        f"FROM {quote_identifier(table_name)}"
    )

    cursor.execute(query)

    result = cursor.fetchone()

    if not isinstance(result, tuple) or len(result) != 1:
        raise RuntimeError(
            f"Unexpected row count result: {table_name}"
        )

    return int(result[0])



# ============================================================
# BATCH PREPARATION VERIFICATION
# ============================================================

def verify_batch_preparation(mysql_schema, batch_size=DEFAULT_BATCH_SIZE):
    
    """Verify SQL generation and first-batch preparation."""

    total_prepared_rows = 0

    print("\n" + "=" * 80)
    print("SQL AND BATCH PREPARATION VERIFICATION")
    print("=" * 80)

    for table_name, config in TABLE_CONFIG.items():

        columns = get_insertable_columns(
            mysql_schema, table_name
        )

        query = build_insert_query(
            table_name, columns
        )

        if query.count("%s") != len(columns):
            raise ValueError(
                f"Placeholder mismatch: {table_name}"
            )

        with closing(
            iter_converted_rows(table_name, columns)
        ) as rows:

            batches = iter_batches(
            rows, batch_size
            )

            first_batch = next(batches, [])

        expected_batch_size = min(
            batch_size,
            config["expected_rows"]
        )

        if len(first_batch) != expected_batch_size:
            raise ValueError(
                f"Unexpected batch size: {table_name}"
            )

        if not all(
            len(row) == len(columns)
            for row in first_batch
        ):
            raise ValueError(
                f"Batch row width mismatch: {table_name}"
            )

        total_prepared_rows += len(first_batch)

        print(
            f"{table_name:<25}"
            f" | Columns: {len(columns):>2}"
            f" | Parameters: {query.count('%s'):>2}"
            f" | Batch: {len(first_batch):>5,}"
            f" | PASS"
        )

    print("-" * 80)

    print(
        f"Prepared records: {total_prepared_rows:,}"
    )

    print("SQL and batch preparation: PASSED")
    print("No data inserted into MySQL.")



def verify_database_readiness(cursor):
    """Verify that the database is safe for initial ingestion."""

    print("\n" + "=" * 75)
    print("DATABASE READINESS VERIFICATION")
    print("=" * 75)

    # 1. Verify session configuration

    cursor.execute("""
        SELECT
            DATABASE(),
            CURRENT_USER(),
            @@session.autocommit,
            @@session.foreign_key_checks,
            @@session.unique_checks,
            @@session.sql_mode
    """)

    result = cursor.fetchone()

    if not isinstance(result, tuple) or len(result) != 6:
        raise RuntimeError(
            "Unexpected session configuration result."
        )

    database, user, autocommit, fk, unique, sql_mode = result

    if database != "ecommerce_analytics":
        raise RuntimeError("Incorrect target database.")

    if user != "ecommerce_app@localhost":
        raise RuntimeError("Incorrect database account.")

    if autocommit != 0 or fk != 1 or unique != 1:
        raise RuntimeError(
            "Unsafe database session configuration."
        )

    strict_modes = {
        "STRICT_TRANS_TABLES",
        "STRICT_ALL_TABLES"
    }

    if not strict_modes.intersection(
        str(sql_mode).split(",")
    ):
        raise RuntimeError("Strict SQL mode is disabled.")

    print("Session configuration: PASS")

    # 2. Verify storage engines and table collations

    cursor.execute("""
        SELECT
            TABLE_NAME,
            ENGINE,
            TABLE_COLLATION
        FROM information_schema.TABLES
        WHERE TABLE_SCHEMA = DATABASE()
            AND TABLE_TYPE = 'BASE TABLE'
    """)

    actual_tables = {}

    for row in cursor.fetchall():

        if not isinstance(row, tuple) or len(row) != 3:
            raise RuntimeError(
                "Unexpected table metadata result."
            )

        actual_tables[row[0]] = (row[1], row[2])

    expected_tables = {
        table_name: (
            "InnoDB",
            "utf8mb4_0900_ai_ci"
        )
        for table_name in TABLE_CONFIG
    }

    if actual_tables != expected_tables:
        raise RuntimeError(
            "Table engine or collation mismatch."
        )

    print("InnoDB storage engines: 10/10 PASS")
    print("Table collations: 10/10 PASS")

    # 3. Verify relational constraints

    cursor.execute("""
        SELECT
            CONSTRAINT_TYPE,
            COUNT(*)
        FROM information_schema.TABLE_CONSTRAINTS
        WHERE TABLE_SCHEMA = DATABASE()
        GROUP BY CONSTRAINT_TYPE
    """)

    actual_constraints = {}

    for row in cursor.fetchall():

        if not isinstance(row, tuple) or len(row) != 2:
            raise RuntimeError(
                "Unexpected constraint metadata result."
            )

        actual_constraints[row[0]] = int(row[1])

    expected_constraints = {
        "PRIMARY KEY": 10,
        "FOREIGN KEY": 10,
        "UNIQUE": 2,
        "CHECK": 22
    }

    for constraint_type, expected in (
        expected_constraints.items()
    ):

        actual = actual_constraints.get(
            constraint_type, 0
        )

        print(
            f"{constraint_type:<20}"
            f" | Expected: {expected:>2}"
            f" | Actual: {actual:>2}"
        )

    if actual_constraints != expected_constraints:
        raise RuntimeError("Constraint count mismatch.")

    print("Relational constraint counts: PASS")

    # 4. Prevent duplicate or partial ingestion

    for table_name in TABLE_CONFIG:

        row_count = get_table_row_count(
            cursor, table_name
        )

        if row_count != 0:
            raise RuntimeError(
                f"Table is not empty: {table_name} "
                f"({row_count:,} existing records)"
            )

        print(
            f"{table_name:<25}"
            f" | Existing rows: {row_count:>8,}"
            f" | PASS"
        )

    print("-" * 75)
    print("Database readiness verification: PASSED")


# ============================================================
# SINGLE TABLE INGESTION
# ============================================================

def ingest_table(
    cursor,
    mysql_schema,
    table_name,
    batch_size=DEFAULT_BATCH_SIZE
):
    """Ingest one table without committing the transaction."""

    config = TABLE_CONFIG[table_name]

    expected_rows = config["expected_rows"]

    columns = get_insertable_columns(
        mysql_schema, table_name
    )

    query = build_insert_query(
        table_name, columns
    )

    inserted_rows = 0
    batch_count = 0

    print(f"\nIngesting table: {table_name}")
    print(f"Expected records: {expected_rows:,}")

    with closing(
        iter_converted_rows(table_name, columns)
    ) as rows:

        for batch in iter_batches(rows, batch_size):

            if inserted_rows + len(batch) > expected_rows:
                raise RuntimeError(
                    f"Unexpected extra records: {table_name}"
                )

            inserted_rows += insert_batch(
                cursor, query, batch
            )

            batch_count += 1

            if (
                batch_count % 25 == 0
                or inserted_rows == expected_rows
            ):

                progress = (
                    inserted_rows / expected_rows
                ) * 100

                print(
                    f"  Processed: "
                    f"{inserted_rows:,}/{expected_rows:,}"
                    f" ({progress:.2f}%)"
                )

    if inserted_rows != expected_rows:
        raise RuntimeError(
            f"Ingestion count mismatch: {table_name}"
        )

    actual_rows = get_table_row_count(
        cursor, table_name
    )

    if actual_rows != expected_rows:
        raise RuntimeError(
            f"Database row count mismatch: {table_name}"
        )

    print(f"Batches processed: {batch_count:,}")
    print(f"Verified records: {actual_rows:,}")
    print("Table ingestion: PASSED (uncommitted)")

    return inserted_rows

# ============================================================
# FULL INGESTION ORCHESTRATOR
# ============================================================

def ingest_all_tables(
    mysql_schema,
    batch_size=DEFAULT_BATCH_SIZE
):
    """Ingest all configured tables in one transaction."""

    if batch_size <= 0:
        raise ValueError("Invalid batch size.")

    total_inserted_rows = 0
    ingestion_results = {}

    print("\n" + "=" * 75)
    print("FULL DATABASE INGESTION")
    print("=" * 75)

    with database_session() as connection:

        with closing(connection.cursor()) as cursor:

            # Verify database before any insertion
            verify_database_readiness(cursor)

            # Follow foreign key dependency order
            for table_name in TABLE_CONFIG:

                inserted_rows = ingest_table(
                    cursor,
                    mysql_schema,
                    table_name,
                    batch_size
                )

                ingestion_results[table_name] = (
                    inserted_rows
                )

                total_inserted_rows += inserted_rows

            # Validate the complete ingestion
            if total_inserted_rows != EXPECTED_TOTAL_ROWS:
                raise RuntimeError(
                    "Total ingestion record mismatch."
                )

            # Verify financial integrity before committing
            verify_database_monetary_totals(cursor)

            print("\nAll tables reconciled successfully.")
            print("Transaction ready for commit.")

    # Reached only after the session exits successfully
    print("\n" + "=" * 75)
    print("DATABASE INGESTION COMPLETED")
    print("=" * 75)

    for table_name, row_count in ingestion_results.items():

        print(
            f"{table_name:<25}"
            f" | Committed rows: {row_count:>8,}"
        )

    print("-" * 75)

    print(
        f"Total committed records: "
        f"{total_inserted_rows:,}"
    )

    print("Transaction committed successfully.")

    return ingestion_results


# ============================================================
# POST-COMMIT VERIFICATION
# ============================================================

def verify_committed_ingestion():
    """Independently verify permanently committed records."""

    total_committed_rows = 0

    print("\n" + "=" * 75)
    print("POST-COMMIT DATABASE VERIFICATION")
    print("=" * 75)

    with database_session() as connection:

        with closing(connection.cursor()) as cursor:

            for table_name, config in TABLE_CONFIG.items():

                expected_rows = config["expected_rows"]

                actual_rows = get_table_row_count(
                    cursor,
                    table_name
                )

                if actual_rows != expected_rows:
                    raise RuntimeError(
                        f"Committed row count mismatch: "
                        f"{table_name}, "
                        f"expected={expected_rows}, "
                        f"actual={actual_rows}"
                    )

                total_committed_rows += actual_rows

                print(
                    f"{table_name:<25}"
                    f" | Expected: {expected_rows:>8,}"
                    f" | Actual: {actual_rows:>8,}"
                    f" | PASS"
                )

            if total_committed_rows != EXPECTED_TOTAL_ROWS:
                raise RuntimeError(
                    "Committed record total mismatch."
                )

            verify_database_monetary_totals(cursor)

    print("\n" + "-" * 75)

    print(
        f"Total committed records: "
        f"{total_committed_rows:,}"
    )

    print("Post-commit verification: PASSED")
    print("Full database ingestion: PASSED")

# ============================================================
# DATABASE MONETARY RECONCILIATION
# ============================================================

def verify_database_monetary_totals(cursor):
    """Reconcile monetary values stored inside MySQL."""

    print("\n" + "=" * 75)
    print("DATABASE MONETARY RECONCILIATION")
    print("=" * 75)

    for key, expected in EXPECTED_MONETARY_TOTALS.items():

        table_name, column_name = key

        query = (
            f"SELECT SUM({quote_identifier(column_name)}) "
            f"FROM {quote_identifier(table_name)}"
        )

        cursor.execute(query)

        result = cursor.fetchone()

        if not isinstance(result, tuple) or len(result) != 1:
            raise RuntimeError(
                f"Unexpected monetary result: {key}"
            )

        actual = result[0]

        if not isinstance(actual, Decimal):
            raise RuntimeError(
                f"Unexpected monetary data type: {key}"
            )

        if actual != expected:
            raise RuntimeError(
                f"Database monetary mismatch: {key}, "
                f"expected={expected}, actual={actual}"
            )

        print(
            f"{table_name}.{column_name:<20}"
            f" | BRL {actual:,.2f}"
            f" | PASS"
        )

    print("Database monetary reconciliation: PASSED")

# ============================================================
# FULL DRY-RUN VERIFICATION
# ============================================================

EXPECTED_TOTAL_VALUES = 21_479_593

EXPECTED_MISSING_COLUMNS = 52

EXPECTED_MONETARY_TOTALS = {
    ("order_items", "price"):
        Decimal("13591643.70"),

    ("order_items", "freight_value"):
        Decimal("2251909.54"),

    ("payments", "payment_value"):
        Decimal("16008872.12")
}


def run_dry_run(
    metadata,
    mysql_schema,
    batch_size=DEFAULT_BATCH_SIZE
):
    """Validate all CSV records without database insertion."""

    if batch_size <= 0:
        raise ValueError("Invalid batch size.")

    total_rows = 0
    total_values = 0
    total_batches = 0
    total_missing_values = 0
    total_missing_columns = 0

    monetary_totals = {
        key: Decimal("0.00")
        for key in EXPECTED_MONETARY_TOTALS
    }

    print("\n" + "=" * 80)
    print("FULL DATA INGESTION DRY RUN")
    print("=" * 80)

    for table_name, config in TABLE_CONFIG.items():

        print(f"\nValidating table: {table_name}")

        columns = get_insertable_columns(
            mysql_schema, table_name
        )

        table_metadata = get_table_metadata(
            metadata, table_name
        )

        expected_rows = config["expected_rows"]

        expected_missing = [
            int(value)
            for value in table_metadata["Missing_Values"]
        ]

        actual_missing = [0] * len(columns)

        table_rows = 0
        table_values = 0
        table_batches = 0

        # Identify monetary column positions
        money_positions = {
            index: (table_name, column.name)

            for index, column in enumerate(columns)

            if (table_name, column.name)
            in EXPECTED_MONETARY_TOTALS
        }

        # Verify physical schema nullability
        for column, missing_count in zip(
            columns, expected_missing
        ):

            expected_nullable = missing_count > 0

            if column.nullable != expected_nullable:
                raise RuntimeError(
                    f"Nullability mismatch: "
                    f"{table_name}.{column.name}"
                )

        # Validate every record in the CSV
        with closing(
            iter_converted_rows(table_name, columns)
        ) as rows:

            for batch in iter_batches(rows, batch_size):

                expected_batch_rows = min(
                    batch_size,
                    expected_rows - table_rows
                )

                if len(batch) != expected_batch_rows:
                    raise RuntimeError(
                        f"Unexpected batch size: {table_name}"
                    )

                for row in batch:

                    # Count missing values per column
                    for index, value in enumerate(row):

                        if value is None:
                            actual_missing[index] += 1

                    # Reconcile exact monetary totals
                    for index, key in money_positions.items():

                        value = row[index]

                        if not isinstance(value, Decimal):
                            raise RuntimeError(
                                f"Invalid monetary type: {key}"
                            )

                        monetary_totals[key] += value

                    table_values += len(row)

                table_rows += len(batch)
                table_batches += 1

                if (
                    table_batches % 25 == 0
                    or table_rows == expected_rows
                ):

                    progress = (
                        table_rows / expected_rows
                    ) * 100

                    print(
                        f"  Validated: "
                        f"{table_rows:,}/{expected_rows:,}"
                        f" ({progress:.2f}%)"
                    )

        # Verify complete record count
        if table_rows != expected_rows:
            raise RuntimeError(
                f"Record count mismatch: {table_name}"
            )

        # Verify complete field count
        expected_values = expected_rows * len(columns)

        if table_values != expected_values:
            raise RuntimeError(
                f"Field count mismatch: {table_name}"
            )

        # Verify batch count
        expected_batches = (
            expected_rows + batch_size - 1
        ) // batch_size

        if table_batches != expected_batches:
            raise RuntimeError(
                f"Batch count mismatch: {table_name}"
            )

        # Verify missing values for every column
        for column, expected, actual in zip(
            columns,
            expected_missing,
            actual_missing
        ):

            if expected != actual:
                raise RuntimeError(
                    f"Missing value mismatch: "
                    f"{table_name}.{column.name}, "
                    f"expected={expected}, actual={actual}"
                )

        missing_values = sum(actual_missing)

        missing_columns = sum(
            count > 0 for count in actual_missing
        )

        total_rows += table_rows
        total_values += table_values
        total_batches += table_batches

        total_missing_values += missing_values
        total_missing_columns += missing_columns

        print(f"  Records: {table_rows:,}")
        print(f"  Converted values: {table_values:,}")
        print(f"  Batches: {table_batches:,}")
        print(f"  Missing values: {missing_values:,}")
        print(f"  Missing-value columns: {missing_columns}")
        print("  Table validation: PASSED")

    # ========================================================
    # CONSOLIDATED VALIDATION
    # ========================================================

    if total_rows != EXPECTED_TOTAL_ROWS:
        raise RuntimeError("Total record count mismatch.")

    if total_values != EXPECTED_TOTAL_VALUES:
        raise RuntimeError("Total field count mismatch.")

    if total_missing_columns != EXPECTED_MISSING_COLUMNS:
        raise RuntimeError("Missing column count mismatch.")

    expected_total_batches = sum(
        (
            config["expected_rows"] + batch_size - 1
        ) // batch_size
        for config in TABLE_CONFIG.values()
    )

    if total_batches != expected_total_batches:
        raise RuntimeError("Total batch count mismatch.")

    print("\n" + "=" * 80)
    print("MONETARY TOTAL RECONCILIATION")
    print("=" * 80)

    for key, expected in EXPECTED_MONETARY_TOTALS.items():

        actual = monetary_totals[key]

        if actual != expected:
            raise RuntimeError(
                f"Monetary total mismatch: {key}, "
                f"expected={expected}, actual={actual}"
            )

        table_name, column_name = key

        print(
            f"{table_name}.{column_name:<20}"
            f" | BRL {actual:,.2f}"
            f" | PASS"
        )

    print("\n" + "=" * 80)
    print("FULL DRY-RUN SUMMARY")
    print("=" * 80)

    print(f"Validated tables: {len(TABLE_CONFIG)}")
    print(f"Validated records: {total_rows:,}")
    print(f"Converted values: {total_values:,}")
    print(f"Processed batches: {total_batches:,}")
    print(f"Missing values: {total_missing_values:,}")
    print(f"Missing-value columns: {total_missing_columns}")
    print(f"Monetary checks passed: {len(monetary_totals)}/3")
    print("Full dry-run verification: PASSED")
    print("No data inserted into MySQL.")
    

# ============================================================
# CONTROLLED PILOT INGESTION
# ============================================================

PILOT_TABLES = (
    "category_translation",
    "geolocation_zip_lookup"
)

EXPECTED_PILOT_ROWS = 19_088


class PilotRollback(Exception):
    """Signal an intentional pilot transaction rollback."""

    pass


def run_pilot_ingestion(
    mysql_schema,
    batch_size=DEFAULT_BATCH_SIZE
):
    """Test reference table insertion and rollback."""

    if batch_size <= 0:
        raise ValueError("Invalid batch size.")

    total_inserted_rows = 0

    print("\n" + "=" * 75)
    print("REFERENCE TABLE PILOT INGESTION")
    print("=" * 75)

    print("Transaction strategy: Controlled rollback")
    print(f"Batch size: {batch_size:,}")

    try:

        with database_session() as connection:

            with closing(connection.cursor()) as cursor:

                # Confirm a safe starting state
                verify_database_readiness(cursor)

                # Insert independent reference tables
                for table_name in PILOT_TABLES:

                    inserted_rows = ingest_table(
                        cursor,
                        mysql_schema,
                        table_name,
                        batch_size
                    )

                    total_inserted_rows += inserted_rows

                # Verify pilot record count
                if total_inserted_rows != EXPECTED_PILOT_ROWS:
                    raise RuntimeError(
                        "Pilot ingestion count mismatch."
                    )

                print("\n" + "-" * 75)

                print(
                    f"Pilot inserted records: "
                    f"{total_inserted_rows:,}"
                )

                print("Pilot insertion: PASSED")
                print("Triggering intentional rollback...")

                # Prevent the transaction from committing
                raise PilotRollback(
                    "Controlled pilot rollback requested."
                )

    except PilotRollback:

        print("Controlled rollback completed.")

    # Verify database state using a new connection
    print("\n" + "=" * 75)
    print("POST-ROLLBACK VERIFICATION")
    print("=" * 75)

    with database_session() as connection:

        with closing(connection.cursor()) as cursor:

            remaining_rows = 0

            for table_name in TABLE_CONFIG:

                row_count = get_table_row_count(
                    cursor, table_name
                )

                remaining_rows += row_count

                if row_count != 0:
                    raise RuntimeError(
                        f"Rollback verification failed: "
                        f"{table_name}"
                    )

                print(
                    f"{table_name:<25}"
                    f" | Remaining rows: {row_count:>8,}"
                    f" | PASS"
                )

    print("\n" + "=" * 75)
    print("PILOT INGESTION SUMMARY")
    print("=" * 75)

    print(f"Pilot tables: {len(PILOT_TABLES)}")
    print(f"Tested records: {total_inserted_rows:,}")
    print(f"Rolled-back records: {total_inserted_rows:,}")
    print(f"Remaining records: {remaining_rows:,}")

    print("Batch insertion: PASSED")
    print("Transaction rollback: PASSED")
    print("Post-rollback verification: PASSED")
    print("Pilot ingestion: PASSED")



# ============================================================
# COMMAND-LINE INTERFACE
# ============================================================

def positive_integer(value: str) -> int:
    """Validate a positive integer command-line argument."""

    try:
        number = int(value)

    except ValueError:
        raise argparse.ArgumentTypeError(
            "Value must be an integer."
        )

    if number <= 0:
        raise argparse.ArgumentTypeError(
            "Value must be greater than zero."
        )

    return number


def parse_arguments():
    """Parse command-line arguments."""

    parser = argparse.ArgumentParser(
        prog="python -m src.data.ingest_data",

        description=(
            "Automated MySQL data ingestion pipeline "
            "for the E-Commerce Sales Analytics Platform."
        ),

        epilog=(
            "Preliminary verification is the default mode. "
            "No records are inserted in this mode."
        ),

        formatter_class=(
            argparse.ArgumentDefaultsHelpFormatter
        ),
        allow_abbrev=False
    )

    parser.add_argument(
        "-b",
        "--batch-size",
        type=positive_integer,
        default=DEFAULT_BATCH_SIZE,
        help="Number of records per insertion batch."
    )

    mode_group = parser.add_mutually_exclusive_group()

    mode_group.add_argument(
        "--check",
        dest="mode",
        action="store_const",
        const="check",
        help="Run preliminary ingestion verification."
    )
    mode_group.add_argument(
        "--dry-run",
        dest="mode",
        action="store_const",
        const="dry_run",
        help=(
            "Validate all CSV records without "
            "inserting data into MySQL."
        )
    )
    mode_group.add_argument(
        "--pilot",
        dest="mode",
        action="store_const",
        const="pilot",
        help=(
            "Test reference table insertion "
            "and transaction rollback."
        )
    )
    mode_group.add_argument(
        "--ingest",
        dest="mode",
        action="store_const",
        const="ingest",
        help=(
            "Ingest all processed datasets into MySQL "
            "and commit the validated transaction."
        )
    )
    mode_group.add_argument(
        "--verify",
        dest="mode",
        action="store_const",
        const="verify",
        help=(
            "Verify committed database records "
            "and monetary totals without insertion."
        )
    )
    
    parser.set_defaults(mode="check")

    return parser.parse_args()


# ============================================================
# MAIN APPLICATION ENTRY POINT
# ============================================================

def main():
    """Execute the ingestion command-line application."""

    args = parse_arguments()

    print("=" * 75)
    print("E-COMMERCE MYSQL INGESTION ENGINE")
    print("=" * 75)

    mode_name = args.mode.upper().replace("_", "-")

    print(f"Execution mode: {mode_name}")
    print(f"Selected batch size: {args.batch_size:,}")
    
    # Verify an already populated database
    if args.mode == "verify":

        verify_committed_ingestion()

        return

    # Shared verification for all execution modes

    verify_ingestion_configuration()

    metadata = load_schema_metadata()

    mysql_schema = load_mysql_schema()

    validate_mysql_schema(
        metadata,
        mysql_schema
    )

    with database_session() as connection:

        with closing(connection.cursor()) as cursor:

            verify_database_readiness(cursor)

    # Select execution mode

    if args.mode == "check":

        verify_value_conversion(
            mysql_schema,
            sample_size=100
        )

        verify_batch_preparation(
            mysql_schema,
            batch_size=args.batch_size
        )

        print("\n" + "=" * 75)
        print("PRELIMINARY VERIFICATION COMPLETED")
        print("=" * 75)

        print("All preliminary checks passed.")
        print("No data inserted into MySQL.")

    elif args.mode == "dry_run":

        run_dry_run(
            metadata,
            mysql_schema,
            batch_size=args.batch_size
        )
    elif args.mode == "pilot":

        run_pilot_ingestion(
            mysql_schema,
            batch_size=args.batch_size
        )
    elif args.mode == "ingest":

        ingest_all_tables(
            mysql_schema,
            batch_size=args.batch_size
        )

        verify_committed_ingestion()
        
if __name__ == "__main__":
    main()