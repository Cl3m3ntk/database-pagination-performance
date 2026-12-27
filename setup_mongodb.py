import csv
import time
from pathlib import Path
from pymongo import MongoClient, ASCENDING

# Configuration
CSV_FILE = Path(__file__).resolve().parent / "dataset" / "library_books.csv"
BATCH_SIZE = 1000

print("=" * 55)
print("MONGODB DATABASE IMPLEMENTATION")
print("=" * 55)

client = None

try:
    # Connect to MongoDB
    client = MongoClient(
        "mongodb://localhost:27017/",
        serverSelectionTimeoutMS=5000
    )

    client.admin.command("ping")

    print("\nMongoDB connection successful!")

    # Create database and collection
    db = client["library_pagination"]
    collection = db["books"]

    # Clear previous records for repeatable loading
    collection.delete_many({})

    # Create unique index on book_id
    collection.create_index(
        [("book_id", ASCENDING)],
        unique=True,
        name="book_id_unique_idx"
    )

    print("Database and collection prepared.")
    print("Unique book_id index created.")

    # Import CSV in batches
    start_time = time.perf_counter()

    batch = []
    total_inserted = 0

    with open(
        CSV_FILE,
        "r",
        encoding="utf-8",
        newline=""
    ) as file:

        reader = csv.DictReader(file)

        for row in reader:

            document = {
                "book_id": int(row["book_id"]),
                "title": row["title"],
                "author": row["author"],
                "isbn": row["isbn"],
                "category": row["category"],
                "publication_year": int(row["publication_year"]),
                "publisher": row["publisher"],
                "available_copies": int(row["available_copies"]),
                "shelf_location": row["shelf_location"]
            }

            batch.append(document)

            if len(batch) >= BATCH_SIZE:
                collection.insert_many(batch, ordered=True)

                total_inserted += len(batch)
                batch.clear()

                if total_inserted % 10000 == 0:
                    print(
                        f"Inserted {total_inserted:,} records..."
                    )

    # Insert remaining records
    if batch:
        collection.insert_many(batch, ordered=True)
        total_inserted += len(batch)

    end_time = time.perf_counter()

    # Verify records
    record_count = collection.count_documents({})

    # Verify index
    indexes = collection.index_information()

    book_id_index_exists = (
        "book_id_unique_idx" in indexes
        and indexes["book_id_unique_idx"].get("unique") is True
    )

    print("\n" + "=" * 55)
    print("MONGODB IMPORT COMPLETED")
    print("=" * 55)

    print(f"Total inserted: {total_inserted:,}")
    print(f"Verified records: {record_count:,}")
    print(f"Import time: {end_time - start_time:.4f} seconds")
    print(f"Unique book_id index exists: {book_id_index_exists}")

    if record_count != total_inserted:
        raise RuntimeError("Record count verification failed!")

    if not book_id_index_exists:
        raise RuntimeError("Unique index verification failed!")

    print("\nMongoDB database setup successful!")

except Exception as error:
    print("\nMongoDB setup failed:", error)

finally:
    if client:
        client.close()
