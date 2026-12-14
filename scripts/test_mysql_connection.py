
import mysql.connector
from mysql.connector import Error
from getpass import getpass


def test_mysql_connection():

    connection = None
    cursor = None

    try:
        # Establish MySQL connection
        connection = mysql.connector.connect(
            host="127.0.0.1",
            port=3306,
            user="root",
            password=getpass("Enter MySQL password: "),
            connection_timeout=10
        )

        # Create database cursor
        cursor = connection.cursor()

        # Execute server version query
        cursor.execute("SELECT VERSION();")

        server_version = cursor.fetchone()

        print("\nMYSQL CONNECTION VERIFICATION")
        print("-" * 50)

        print("Connection successful:", connection.is_connected())
        print("Server version:", server_version[0])
        print("Connector version:", mysql.connector.__version__)

        # Verify SQL execution
        cursor.execute("SELECT 1;")

        print("SQL execution successful:",
              cursor.fetchone()[0] == 1)

    except Error as error:

        print("MySQL connection failed:", error)

    finally:

        # Release database resources
        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()

            print("Database connection closed.")


if __name__ == "__main__":
    test_mysql_connection()
