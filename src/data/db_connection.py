
"""
Reusable MySQL database connectivity module.

Project: E-Commerce Sales Analytics Platform
"""

import os
from pathlib import Path
from contextlib import contextmanager, closing

import mysql.connector
from dotenv import load_dotenv


# Project configuration
PROJECT_ROOT = Path(__file__).resolve().parents[2]
ENV_PATH = PROJECT_ROOT / ".env"


def get_db_config():
    """Load and validate database configuration."""

    load_dotenv(ENV_PATH, interpolate=False)

    config = {
        "host": os.getenv("DB_HOST"),
        "port": int(os.getenv("DB_PORT", "3306")),
        "database": os.getenv("DB_NAME"),
        "user": os.getenv("DB_USER"),
        "password": os.getenv("DB_PASSWORD"),
        "connection_timeout": int(
            os.getenv("DB_CONNECTION_TIMEOUT", "10")
        ),
        "charset": "utf8mb4",
        "autocommit": False
    }

    required_fields = [
        "host",
        "database",
        "user",
        "password"
    ]

    missing_fields = [
        field for field in required_fields
        if not config[field]
    ]

    if missing_fields:
        raise ValueError(
            "Missing database configuration: "
            + ", ".join(missing_fields)
        )

    if not 1 <= config["port"] <= 65535:
        raise ValueError("Invalid database port.")

    if config["connection_timeout"] <= 0:
        raise ValueError("Invalid connection timeout.")

    return config


def get_connection():
    """Establish and return a MySQL connection."""

    return mysql.connector.connect(**get_db_config())


@contextmanager
def database_session():
    """Manage a transactional database session."""

    connection = get_connection()

    try:
        yield connection
        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def test_connection():
    """Verify authenticated project database connectivity."""

    with database_session() as connection:

        with closing(connection.cursor()) as cursor:

            cursor.execute("""
                SELECT
                    VERSION(),
                    DATABASE(),
                    CURRENT_USER(),
                    @@autocommit,
                    @@foreign_key_checks,
                    @@unique_checks
            """)

            result = cursor.fetchone()

            if not isinstance(result, tuple) or len(result) != 6:
                raise RuntimeError(
                    "Unexpected database verification result."
                )

            print("\nDATABASE CONNECTION VERIFICATION")
            print("-" * 50)

            print("Connected:", connection.is_connected())
            print("Server version:", result[0])
            print("Database:", result[1])
            print("Authenticated user:", result[2])
            print("Autocommit:", result[3])
            print("Foreign key checks:", result[4])
            print("Unique checks:", result[5])

            cursor.execute("""
                SELECT COUNT(*)
                FROM information_schema.TABLES
                WHERE TABLE_SCHEMA = DATABASE()
                    AND TABLE_TYPE = 'BASE TABLE'
            """)

            table_result = cursor.fetchone()

            if not isinstance(table_result, tuple) or len(table_result) != 1:
                raise RuntimeError(
                    "Unexpected table count result."
                )

            print("Available tables:", table_result[0])

    print("Database session closed successfully.")


if __name__ == "__main__":
    test_connection()
