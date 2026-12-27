
import mysql.connector
from pymongo import MongoClient, ASCENDING
from getpass import getpass


# Database connections
print("Connecting to databases...")

mysql_password = getpass("Enter MySQL root password: ")

mysql_conn = mysql.connector.connect(
    host="127.0.0.1",
    port=3306,
    user="root",
    password=mysql_password,
    database="library_pagination"
)

mongo_client = MongoClient("mongodb://localhost:27017/")

mongo_db = mongo_client["library_pagination"]
mongo_collection = mongo_db["books"]

print("Both databases connected successfully!")


# ==========================================
# MYSQL PAGINATION
# ==========================================

def mysql_offset_pagination(offset, page_size):
    cursor = mysql_conn.cursor()

    query = """
        SELECT book_id
        FROM books
        ORDER BY book_id ASC
        LIMIT %s OFFSET %s
    """

    cursor.execute(query, (page_size, offset))
    results = [row[0] for row in cursor.fetchall()]

    cursor.close()
    return results


def mysql_cursor_pagination(cursor_id, page_size):
    cursor = mysql_conn.cursor()

    query = """
        SELECT book_id
        FROM books
        WHERE book_id > %s
        ORDER BY book_id ASC
        LIMIT %s
    """

    cursor.execute(query, (cursor_id, page_size))
    results = [row[0] for row in cursor.fetchall()]

    cursor.close()
    return results


# ==========================================
# MONGODB PAGINATION
# ==========================================

def mongo_offset_pagination(offset, page_size):

    results = mongo_collection.find(
        {},
        {"_id": 0, "book_id": 1}
    ).sort(
        "book_id", ASCENDING
    ).skip(
        offset
    ).limit(
        page_size
    )

    return [doc["book_id"] for doc in results]


def mongo_cursor_pagination(cursor_id, page_size):

    results = mongo_collection.find(
        {"book_id": {"$gt": cursor_id}},
        {"_id": 0, "book_id": 1}
    ).sort(
        "book_id", ASCENDING
    ).limit(
        page_size
    )

    return [doc["book_id"] for doc in results]



# ==========================================
# CORRECTNESS TESTING
# ==========================================

print("\n" + "=" * 65)
print("PAGINATION CORRECTNESS TEST")
print("=" * 65)

PAGE_SIZE = 20

test_positions = [
    0,
    25000,
    50000,
    90000
]

all_passed = True

for offset in test_positions:

    expected = list(
        range(offset + 1, offset + PAGE_SIZE + 1)
    )

    mysql_offset = mysql_offset_pagination(
        offset, PAGE_SIZE
    )

    mysql_cursor = mysql_cursor_pagination(
        offset, PAGE_SIZE
    )

    mongo_offset = mongo_offset_pagination(
        offset, PAGE_SIZE
    )

    mongo_cursor = mongo_cursor_pagination(
        offset, PAGE_SIZE
    )

    # Independently validate all four methods
    checks = {
        "MySQL Offset": mysql_offset == expected,
        "MySQL Cursor": mysql_cursor == expected,
        "MongoDB Offset": mongo_offset == expected,
        "MongoDB Cursor": mongo_cursor == expected,
        "Cross-database Offset": mysql_offset == mongo_offset,
        "Cross-database Cursor": mysql_cursor == mongo_cursor
    }

    passed = all(checks.values())

    if not passed:
        all_passed = False

    print(f"\nRetrieval offset: {offset:,}")

    for name, result in checks.items():
        print(f"{name}: {'PASSED' if result else 'FAILED'}")

    print(
        "First book ID:",
        mysql_offset[0] if mysql_offset else None
    )

    print(
        "Last book ID:",
        mysql_offset[-1] if mysql_offset else None
    )

    print("Overall:", "PASSED" if passed else "FAILED")


print("\n" + "=" * 65)

if all_passed:
    print("ALL PAGINATION CORRECTNESS TESTS PASSED!")
else:
    print("SOME PAGINATION TESTS FAILED!")

print("=" * 65)