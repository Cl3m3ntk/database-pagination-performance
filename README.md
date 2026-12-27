
# MySQL and MongoDB Pagination Performance Research

## 1. Project Overview

This research evaluates the performance of offset-based
and cursor-based pagination in MySQL and MongoDB.

The experiment investigates how pagination performance
changes under different dataset sizes, page sizes and
retrieval positions.

## 2. Research Objectives

- Compare offset-based and cursor-based pagination.
- Evaluate execution time and throughput.
- Investigate performance across different dataset sizes.
- Perform statistical significance testing.
- Identify the more efficient pagination method under
  the experimental conditions.

## 3. Technologies Used

- Python 3.14
- MySQL 8.4.13
- MongoDB 9.0.9
- MySQL Connector/Python
- PyMongo
- Pandas
- NumPy
- Matplotlib
- SciPy
- Faker

## 4. Project Structure

- dataset/: Generated library dataset.
- experiments/: Benchmarking and analysis scripts.
- evidence/: Screenshots of experimental execution.
- results/: Benchmark outputs and analysis.
- generate_dataset.py: Generates synthetic records.
- setup_mysql.py: Creates and populates MySQL.
- setup_mongodb.py: Creates and populates MongoDB.
- test_connection.py: Tests database connections.
- requirements.txt: Python dependencies.

## 5. Installation

Install Python dependencies:

    python -m pip install -r requirements.txt

Ensure MySQL Server and MongoDB Server are installed
and running locally.

## 6. Experimental Setup

Generate the dataset:

    python generate_dataset.py

Configure MySQL:

    python setup_mysql.py

Configure MongoDB:

    python setup_mongodb.py

Test database connections:

    python test_connection.py

The database setup scripts prepare the experimental
databases and load the generated dataset.

Note: The setup scripts clear existing test records
before loading the dataset. Do not run them against
databases containing important data.

## 7. Running Experiments

Run pagination correctness tests:

    python experiments/pagination_methods.py

Run performance benchmarks:

    python experiments/benchmark.py

Analyse benchmark results:

    python experiments/analyze_results.py

Perform statistical significance testing:

    python experiments/statistical_test.py

## 8. Experimental Configuration

Dataset sizes:
- 10,000 records
- 50,000 records
- 100,000 records

Page sizes:
- 20 records
- 50 records
- 100 records

Retrieval positions:
- 0%
- 25%
- 50%
- 90%

The benchmark performs 720 measured executions
with five repetitions per configuration.

## 9. Results

Benchmark results are saved in:

    results/benchmark_results.csv

Statistical analysis and generated graphs are saved
in:

    results/analysis/

## 10. Research Evidence

The evidence directory contains screenshots of
database configuration, dataset generation,
correctness testing, benchmarking and statistical
testing.

## 11. Author

Research project: MySQL and MongoDB Pagination
Performance Evaluation.
