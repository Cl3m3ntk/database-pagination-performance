
import mysql.connector
from pymongo import MongoClient
from getpass import getpass
import sys


print("=" * 50)
print("DATABASE CONNECTION TEST")
print("=" * 50)

print("Python Version:", sys.version.split()[0])

# MySQL Connection
print("\n[1] Testing MySQL Connection...")

try:
    mysql_conn = mysql.connector.connect(
        host="127.0.0.1",
        port=3306,
        user="root",
        password=getpass("Enter MySQL password: ")
    )

    cursor = mysql_conn.cursor()
    cursor.execute("SELECT VERSION()")
    version = cursor.fetchone()

    print("MySQL connection successful!")
    print("MySQL Version:", version[0])

    cursor.close()
    mysql_conn.close()

except Exception as e:
    print("MySQL connection failed:", e)


# MongoDB Connection
print("\n[2] Testing MongoDB Connection...")

try:
    mongo_client = MongoClient(
        "mongodb://localhost:27017/",
        serverSelectionTimeoutMS=5000
    )

    mongo_client.admin.command("ping")

    print("MongoDB connection successful!")
    print("MongoDB Version:",
          mongo_client.server_info()["version"])

    mongo_client.close()

except Exception as e:
    print("MongoDB connection failed:", e)

print("\n" + "=" * 50)
print("Connection testing completed.")
print("=" * 50)
