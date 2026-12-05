from sqlalchemy import text
from app.database.connection import engine


def test_database_connection():

    try:
        with engine.connect() as connection:

            result = connection.execute(
                text("SELECT DATABASE(), VERSION()")
            )

            database_name, mysql_version = result.fetchone()

            print("Database connected successfully!")
            print("Database Name:", database_name)
            print("MySQL Version:", mysql_version)

    except Exception as error:
        print("Database connection failed!")
        print("Error:", error)


test_database_connection()
