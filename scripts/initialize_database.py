from app.database.connection import (
    DATABASE_PATH,
    get_connection,
    initialize_database,
)


def main():

    initialize_database()

    connection = get_connection()

    try:

        tables = connection.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            """
        ).fetchall()

        table_names = [
            table["name"]
            for table in tables
        ]

        print("Database:", DATABASE_PATH)
        print("Tables:", table_names)

        assert "support_tickets" in table_names

        print("DATABASE_INITIALIZATION_PASSED")

    finally:

        connection.close()


if __name__ == "__main__":
    main()