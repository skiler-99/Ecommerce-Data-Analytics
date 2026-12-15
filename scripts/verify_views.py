from src.data.db_connection import database_session

with database_session() as connection:

    cursor = connection.cursor()

    queries = {
        "Connection": """
            SELECT CURRENT_USER(), DATABASE()
        """,

        "Total orders": """
            SELECT COUNT(*) FROM vw_order_financials
        """,

        "Total items": """
            SELECT COUNT(*) FROM vw_order_item_details
        """,

        "Application privileges": """
            SHOW GRANTS FOR CURRENT_USER()
        """
    }

    for label, query in queries.items():
        cursor.execute(query)

        print(f"\n{label}:")

        for row in cursor.fetchall():
            print(row)

    cursor.close()