
import csv
import mysql.connector
from getpass import getpass
from pathlib import Path
import time

# Configuration
CSV_FILE = Path(__file__).resolve().parent / "dataset" / "library_books.csv"
BATCH_SIZE = 1000

print("=" * 55)
print("MYSQL DATABASE IMPLEMENTATION")
print("=" * 55)

password = getpass("Enter MySQL root password: ")

connection = None
cursor = None

try:
    # Connect to MySQL Server
    connection = mysql.connector.connect(
        host="127.0.0.1",
        port=3306,
        user="root",
        password=password
    )

    cursor = connection.cursor()

    print("\nMySQL connection successful!")

    # Create database
    cursor.execute(
        "CREATE DATABASE IF NOT EXISTS library_pagination"
    )

    cursor.execute(
        "USE library_pagination"
    )

    # Create books table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS books (
            book_id INT PRIMARY KEY,
            title VARCHAR(255) NOT NULL,
            author VARCHAR(150) NOT NULL,
            isbn VARCHAR(20) NOT NULL,
            category VARCHAR(100) NOT NULL,
            publication_year SMALLINT NOT NULL,
            publisher VARCHAR(150) NOT NULL,
            available_copies INT NOT NULL,
            shelf_location VARCHAR(20) NOT NULL
        ) ENGINE=InnoDB
    """)

    # Clear previous records for repeatable loading
    cursor.execute("TRUNCATE TABLE books")
    connection.commit()

    print("Database and table created successfully.")

    # Read CSV and insert records in batches
    insert_query = """
        INSERT INTO books (
            book_id, title, author, isbn, category,
            publication_year, publisher,
            available_copies, shelf_location
        )
        VALUES (
            %s, %s, %s, %s, %s,
            %s, %s, %s, %s
        )
    """

    start_time = time.perf_counter()
    batch = []
    total_inserted = 0

    with open(CSV_FILE, "r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            batch.append((
                int(row["book_id"]),
                row["title"],
                row["author"],
                row["isbn"],
                row["category"],
                int(row["publication_year"]),
                row["publisher"],
                int(row["available_copies"]),
                row["shelf_location"]
            ))

            if len(batch) >= BATCH_SIZE:
                cursor.executemany(insert_query, batch)
                connection.commit()

                total_inserted += len(batch)
                batch.clear()

                if total_inserted % 10000 == 0:
                    print(f"Inserted {total_inserted:,} records...")

    # Insert remaining records
    if batch:
        cursor.executemany(insert_query, batch)
        connection.commit()
        total_inserted += len(batch)

    end_time = time.perf_counter()

    # Verify records
    cursor.execute("SELECT COUNT(*) FROM books")
    record_count = cursor.fetchone()[0]

    cursor.execute("""
        SHOW INDEX FROM books
        WHERE Key_name = 'PRIMARY'
    """)
    primary_index = cursor.fetchall()

    print("\n" + "=" * 55)
    print("MYSQL IMPORT COMPLETED")
    print("=" * 55)

    print(f"Total inserted: {total_inserted:,}")
    print(f"Verified records: {record_count:,}")
    print(f"Import time: {end_time - start_time:.4f} seconds")
    print(f"Primary key index exists: {len(primary_index) > 0}")

    if record_count != total_inserted:
        raise RuntimeError("Record count verification failed!")

    print("\nMySQL database setup successful!")

except Exception as error:
    if connection and connection.is_connected():
        connection.rollback()

    print("\nMySQL setup failed:", error)

finally:
    if cursor:
        cursor.close()

    if connection and connection.is_connected():
        connection.close()
