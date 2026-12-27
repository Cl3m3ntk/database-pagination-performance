
import csv
import random
import time
from pathlib import Path
from getpass import getpass

import mysql.connector
from pymongo import MongoClient, ASCENDING


# ==========================================
# EXPERIMENT CONFIGURATION
# ==========================================

DATASET_SIZES = [10000, 50000, 100000]
PAGE_SIZES = [20, 50, 100]
POSITIONS = [0, 25, 50, 90]
REPETITIONS = 5

RANDOM_SEED = 42

BASE_DIR = Path(__file__).resolve().parent.parent
RESULTS_DIR = BASE_DIR / "results"
RESULTS_DIR.mkdir(exist_ok=True)

OUTPUT_FILE = RESULTS_DIR / "benchmark_results.csv"

random.seed(RANDOM_SEED)


# ==========================================
# DATABASE CONNECTIONS
# ==========================================

print("=" * 65)
print("DATABASE PAGINATION PERFORMANCE BENCHMARK")
print("=" * 65)

password = getpass("Enter MySQL root password: ")

mysql_conn = mysql.connector.connect(
    host="127.0.0.1",
    port=3306,
    user="root",
    password=password,
    database="library_pagination"
)

mysql_cursor = mysql_conn.cursor()

mongo_client = MongoClient(
    "mongodb://localhost:27017/",
    serverSelectionTimeoutMS=5000
)

mongo_client.admin.command("ping")

mongo_collection = (
    mongo_client["library_pagination"]["books"]
)

print("\nBoth database connections successful!")


# ==========================================
# PAGINATION FUNCTIONS
# ==========================================

def mysql_offset(size, offset, page_size):

    mysql_cursor.execute(
        """
        SELECT book_id
        FROM books
        WHERE book_id <= %s
        ORDER BY book_id ASC
        LIMIT %s OFFSET %s
        """,
        (size, page_size, offset)
    )

    return [row[0] for row in mysql_cursor.fetchall()]


def mysql_cursor_page(size, cursor_id, page_size):

    mysql_cursor.execute(
        """
        SELECT book_id
        FROM books
        WHERE book_id > %s AND book_id <= %s
        ORDER BY book_id ASC
        LIMIT %s
        """,
        (cursor_id, size, page_size)
    )

    return [row[0] for row in mysql_cursor.fetchall()]


def mongo_offset(size, offset, page_size):

    results = mongo_collection.find(
        {"book_id": {"$lte": size}},
        {"_id": 0, "book_id": 1}
    ).sort(
        "book_id", ASCENDING
    ).skip(
        offset
    ).limit(
        page_size
    )

    return [doc["book_id"] for doc in results]


def mongo_cursor_page(size, cursor_id, page_size):

    results = mongo_collection.find(
        {
            "book_id": {
                "$gt": cursor_id,
                "$lte": size
            }
        },
        {"_id": 0, "book_id": 1}
    ).sort(
        "book_id", ASCENDING
    ).limit(
        page_size
    )

    return [doc["book_id"] for doc in results]


# ==========================================
# BENCHMARK WRAPPER
# ==========================================

METHODS = {
    "MySQL_Offset": mysql_offset,
    "MySQL_Cursor": mysql_cursor_page,
    "MongoDB_Offset": mongo_offset,
    "MongoDB_Cursor": mongo_cursor_page
}


def execute_and_measure(
    method,
    size,
    offset,
    page_size
):

    start = time.perf_counter()

    if method.endswith("Offset"):
        records = METHODS[method](
            size, offset, page_size
        )
    else:
        # Cursor ID is the last record before
        # the requested page.
        cursor_id = offset

        records = METHODS[method](
            size, cursor_id, page_size
        )

    end = time.perf_counter()

    elapsed_ms = (end - start) * 1000

    expected = list(
        range(offset + 1, offset + page_size + 1)
    )

    if records != expected:
        raise RuntimeError(
            f"Incorrect results from {method}: "
            f"size={size}, offset={offset}, "
            f"page_size={page_size}"
        )

    return elapsed_ms, len(records)


# ==========================================
# RUN BENCHMARK
# ==========================================

results = []

total_tests = (
    len(DATASET_SIZES)
    * len(PAGE_SIZES)
    * len(POSITIONS)
    * len(METHODS)
    * REPETITIONS
)

completed = 0

print("\nStarting benchmark...")
print(f"Total measured executions: {total_tests:,}")
print(f"Repetitions per configuration: {REPETITIONS}")

try:

    for size in DATASET_SIZES:

        for page_size in PAGE_SIZES:

            for position in POSITIONS:

                offset = int(size * position / 100)

                if offset + page_size > size:
                    raise ValueError(
                        "Invalid retrieval position."
                    )

                print(
                    f"\nDataset: {size:,} | "
                    f"Page size: {page_size} | "
                    f"Position: {position}%"
                )

                # Warm-up all four methods.
                for method in METHODS:

                    execute_and_measure(
                        method,
                        size,
                        offset,
                        page_size
                    )

                # Randomize execution order
                # within each repetition.
                for repetition in range(1, REPETITIONS + 1):

                    execution_order = list(METHODS.keys())
                    random.shuffle(execution_order)

                    for method in execution_order:

                        elapsed_ms, records_returned = (
                            execute_and_measure(
                                method,
                                size,
                                offset,
                                page_size
                            )
                        )

                        results.append({
                            "database": method.split("_")[0],
                            "pagination_method": method.split("_")[1],
                            "dataset_size": size,
                            "page_size": page_size,
                            "position_percent": position,
                            "offset": offset,
                            "repetition": repetition,
                            "execution_time_ms": elapsed_ms,
                            "records_returned": records_returned
                        })

                        completed += 1

                print(
                    f"Completed: {completed:,} / "
                    f"{total_tests:,}"
                )

    # ======================================
    # SAVE RESULTS
    # ======================================

    fieldnames = [
        "database",
        "pagination_method",
        "dataset_size",
        "page_size",
        "position_percent",
        "offset",
        "repetition",
        "execution_time_ms",
        "records_returned"
    ]

    with open(
        OUTPUT_FILE,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()
        writer.writerows(results)

    print("\n" + "=" * 65)
    print("BENCHMARK COMPLETED SUCCESSFULLY")
    print("=" * 65)

    print(f"Total measured executions: {completed:,}")
    print(f"Results saved: {OUTPUT_FILE}")

    print("\nAll benchmark queries passed correctness checks.")

except Exception as error:

    print("\nBENCHMARK FAILED:", error)

    raise

finally:

    mysql_cursor.close()
    mysql_conn.close()
    mongo_client.close()
