
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# ==========================================
# FILE CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "results" / "benchmark_results.csv"
OUTPUT_DIR = BASE_DIR / "results" / "analysis"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(INPUT_FILE)

print("=" * 60)
print("PAGINATION EXPERIMENTAL RESULTS ANALYSIS")
print("=" * 60)

# ==========================================
# 1. DATA VALIDATION
# ==========================================

print("\n[1] DATA VALIDATION")

print("Total measurements:", len(df))
print("Missing values:", df.isnull().sum().sum())

assert len(df) == 720
assert df.isnull().sum().sum() == 0

# ==========================================
# 2. EXECUTION TIME STATISTICS
# ==========================================

print("\n[2] EXECUTION TIME STATISTICS")

summary = (
    df.groupby(["database", "pagination_method"])
    ["execution_time_ms"]
    .agg(["mean", "median", "std", "min", "max"])
    .reset_index()
)

summary.columns = [
    "database",
    "pagination_method",
    "mean_ms",
    "median_ms",
    "std_dev_ms",
    "min_ms",
    "max_ms"
]

summary.to_csv(
    OUTPUT_DIR / "execution_time_summary.csv",
    index=False
)

print(summary.round(4).to_string(index=False))

# ==========================================
# 3. THROUGHPUT CALCULATION
# ==========================================

print("\n[3] THROUGHPUT ANALYSIS")

# Records retrieved per second
df["throughput_rps"] = (
    df["records_returned"] /
    (df["execution_time_ms"] / 1000)
)

throughput = (
    df.groupby([
        "database",
        "pagination_method",
        "page_size"
    ])["throughput_rps"]
    .agg(["mean", "median", "std"])
    .reset_index()
)

throughput.columns = [
    "database",
    "pagination_method",
    "page_size",
    "mean_records_per_second",
    "median_records_per_second",
    "std_dev"
]

throughput.to_csv(
    OUTPUT_DIR / "throughput_summary.csv",
    index=False
)

print(throughput.round(2).to_string(index=False))

# ==========================================
# 4. PERFORMANCE IMPROVEMENT
# ==========================================

print("\n[4] CURSOR PAGINATION IMPROVEMENT")

configuration = (
    df.groupby([
        "database",
        "dataset_size",
        "page_size",
        "position_percent",
        "pagination_method"
    ])["execution_time_ms"]
    .mean()
    .unstack("pagination_method")
    .reset_index()
)

configuration["improvement_percent"] = (
    (configuration["Offset"] -
     configuration["Cursor"]) /
    configuration["Offset"] * 100
)

configuration.to_csv(
    OUTPUT_DIR / "configuration_comparison.csv",
    index=False
)

improvement = (
    configuration.groupby("database")
    ["improvement_percent"]
    .agg(["mean", "median", "min", "max"])
    .reset_index()
)

print(improvement.round(2).to_string(index=False))

improvement.to_csv(
    OUTPUT_DIR / "improvement_summary.csv",
    index=False
)

# ==========================================
# 5. RESULTS BY RETRIEVAL POSITION
# ==========================================

print("\n[5] RETRIEVAL POSITION ANALYSIS")

position_summary = (
    df.groupby([
        "database",
        "pagination_method",
        "position_percent"
    ])["execution_time_ms"]
    .mean()
    .reset_index()
)

position_summary.to_csv(
    OUTPUT_DIR / "position_summary.csv",
    index=False
)

print(
    position_summary.pivot_table(
        index=["database", "position_percent"],
        columns="pagination_method",
        values="execution_time_ms"
    ).round(4)
)

# ==========================================
# 6. GRAPH: EXECUTION TIME BY POSITION
# ==========================================

for database in ["MySQL", "MongoDB"]:

    data = position_summary[
        position_summary["database"] == database
    ]

    pivot = data.pivot(
        index="position_percent",
        columns="pagination_method",
        values="execution_time_ms"
    )

    ax = pivot.plot(
        marker="o",
        figsize=(8, 5)
    )

    ax.set_title(
        f"{database}: Execution Time by Retrieval Position"
    )

    ax.set_xlabel("Retrieval Position (%)")
    ax.set_ylabel("Average Execution Time (ms)")
    ax.grid(True, alpha=0.3)

    plt.tight_layout()

    plt.savefig(
        OUTPUT_DIR /
        f"{database.lower()}_position_analysis.png",
        dpi=180
    )

    plt.close()

# ==========================================
# 7. GRAPH: THROUGHPUT BY PAGE SIZE
# ==========================================

for database in ["MySQL", "MongoDB"]:

    data = throughput[
        throughput["database"] == database
    ]

    pivot = data.pivot(
        index="page_size",
        columns="pagination_method",
        values="mean_records_per_second"
    )

    ax = pivot.plot(
        marker="o",
        figsize=(8, 5)
    )

    ax.set_title(
        f"{database}: Throughput by Page Size"
    )

    ax.set_xlabel("Page Size (records)")
    ax.set_ylabel("Throughput (records/second)")
    ax.grid(True, alpha=0.3)

    plt.tight_layout()

    plt.savefig(
        OUTPUT_DIR /
        f"{database.lower()}_throughput.png",
        dpi=180
    )

    plt.close()

# ==========================================
# 8. COMPLETION
# ==========================================

print("\n" + "=" * 60)
print("ANALYSIS COMPLETED SUCCESSFULLY")
print("=" * 60)

print("Input measurements:", len(df))
print("Output directory:", OUTPUT_DIR)

print("\nGenerated files:")

for file in sorted(OUTPUT_DIR.iterdir()):
    print("-", file.name)
