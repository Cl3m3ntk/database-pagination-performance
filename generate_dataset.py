
import csv
import random
import time
from pathlib import Path
from faker import Faker

# Configuration
TOTAL_RECORDS = 100000
RANDOM_SEED = 42

# Reproducibility
fake = Faker("en_US")
Faker.seed(RANDOM_SEED)
random.seed(RANDOM_SEED)

# Output directory
OUTPUT_DIR = Path(__file__).resolve().parent / "dataset"
OUTPUT_DIR.mkdir(exist_ok=True)

OUTPUT_FILE = OUTPUT_DIR / "library_books.csv"

# Book categories
categories = [
    "Computer Science",
    "Engineering",
    "Mathematics",
    "Business",
    "History",
    "Literature",
    "Physics",
    "Chemistry",
    "Biology",
    "Education"
]

publishers = [
    "Pearson",
    "Springer",
    "Elsevier",
    "Oxford University Press",
    "Cambridge University Press",
    "McGraw Hill",
    "Wiley",
    "Academic Press"
]

fields = [
    "book_id",
    "title",
    "author",
    "isbn",
    "category",
    "publication_year",
    "publisher",
    "available_copies",
    "shelf_location"
]

print("=" * 60)
print("SYNTHETIC LIBRARY DATASET GENERATION")
print("=" * 60)

print(f"Target records: {TOTAL_RECORDS:,}")
print(f"Random seed: {RANDOM_SEED}")

start_time = time.perf_counter()

with open(
    OUTPUT_FILE,
    "w",
    newline="",
    encoding="utf-8"
) as file:

    writer = csv.DictWriter(file, fieldnames=fields)
    writer.writeheader()

    for book_id in range(1, TOTAL_RECORDS + 1):

        record = {
            "book_id": book_id,
            "title": fake.sentence(
                nb_words=5
            ).rstrip(".").title(),
            "author": fake.name(),
            "isbn": fake.isbn13(separator=""),
            "category": random.choice(categories),
            "publication_year": random.randint(
                1980, 2026
            ),
            "publisher": random.choice(publishers),
            "available_copies": random.randint(0, 20),
            "shelf_location": (
                f"{random.choice('ABCDEFGHIJ')}-"
                f"{random.randint(1, 20):02d}-"
                f"{random.randint(1, 50):02d}"
            )
        }

        writer.writerow(record)

        if book_id % 10000 == 0:
            print(
                f"Generated {book_id:,} records..."
            )

end_time = time.perf_counter()
elapsed_time = end_time - start_time

file_size = OUTPUT_FILE.stat().st_size / (1024 ** 2)

print("\n" + "=" * 60)
print("DATASET GENERATION COMPLETED")
print("=" * 60)

print(f"Total records: {TOTAL_RECORDS:,}")
print(f"Generation time: {elapsed_time:.4f} seconds")
print(f"File size: {file_size:.2f} MB")
print(f"Output file: {OUTPUT_FILE}")
print("=" * 60)