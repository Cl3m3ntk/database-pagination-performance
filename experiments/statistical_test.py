
import pandas as pd
import numpy as np
from pathlib import Path
from scipy.stats import wilcoxon, rankdata

# ==========================================
# CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "results" / "benchmark_results.csv"
OUTPUT_DIR = BASE_DIR / "results" / "analysis"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

ALPHA = 0.05

df = pd.read_csv(INPUT_FILE)

print("=" * 65)
print("STATISTICAL SIGNIFICANCE TESTING")
print("=" * 65)

# ==========================================
# VALIDATE DATA
# ==========================================

assert len(df) == 720
assert df["execution_time_ms"].notna().all()

# Match measurements using the same experimental
# configuration and repetition number.

pairing_columns = [
    "dataset_size",
    "page_size",
    "position_percent",
    "repetition"
]

results = []

# ==========================================
# WILCOXON SIGNED-RANK TEST
# ==========================================

for database in ["MySQL", "MongoDB"]:

    print(f"\nDATABASE: {database}")
    print("-" * 50)

    subset = df[df["database"] == database]

    paired = subset.pivot(
        index=pairing_columns,
        columns="pagination_method",
        values="execution_time_ms"
    )

    paired = paired.dropna()

    offset_times = paired["Offset"]
    cursor_times = paired["Cursor"]

    # Positive difference means cursor is faster.
    differences = offset_times - cursor_times

    # Two-sided Wilcoxon signed-rank test.
    statistic, p_value = wilcoxon(
        offset_times,
        cursor_times,
        alternative="two-sided"
    )

    # Calculate rank-biserial effect size.
    ranks = rankdata(np.abs(differences))

    positive_rank_sum = ranks[
        differences.values > 0
    ].sum()

    negative_rank_sum = ranks[
        differences.values < 0
    ].sum()

    rank_biserial = (
        (positive_rank_sum - negative_rank_sum)
        / (positive_rank_sum + negative_rank_sum)
    )

    cursor_wins = int((differences > 0).sum())
    offset_wins = int((differences < 0).sum())
    ties = int((differences == 0).sum())

    print("Matched pairs:", len(paired))
    print("Cursor faster:", cursor_wins)
    print("Offset faster:", offset_wins)
    print("Ties:", ties)

    print(
        "Median offset time:",
        round(offset_times.median(), 4), "ms"
    )

    print(
        "Median cursor time:",
        round(cursor_times.median(), 4), "ms"
    )

    print("Wilcoxon statistic:", statistic)
    print("P-value:", f"{p_value:.10e}")

    print(
        "Rank-biserial effect size:",
        round(rank_biserial, 4)
    )

    results.append({
        "database": database,
        "matched_pairs": len(paired),
        "cursor_faster": cursor_wins,
        "offset_faster": offset_wins,
        "ties": ties,
        "median_offset_ms": offset_times.median(),
        "median_cursor_ms": cursor_times.median(),
        "wilcoxon_statistic": statistic,
        "p_value": p_value,
        "rank_biserial_effect": rank_biserial
    })


# ==========================================
# HOLM MULTIPLE-TEST CORRECTION
# ==========================================

results_df = pd.DataFrame(results)

# Holm adjustment for the two database comparisons.
order = results_df["p_value"].sort_values().index.tolist()

adjusted = pd.Series(
    index=results_df.index,
    dtype=float
)

running_max = 0.0
number_of_tests = len(results_df)

for rank, index in enumerate(order):
    adjusted_value = (
        number_of_tests - rank
    ) * results_df.loc[index, "p_value"]

    running_max = max(running_max, adjusted_value)

    adjusted.loc[index] = min(running_max, 1.0)

results_df["holm_adjusted_p_value"] = adjusted

results_df["decision"] = np.where(
    results_df["holm_adjusted_p_value"] < ALPHA,
    "Reject H0",
    "Fail to reject H0"
)

# ==========================================
# FINAL RESULTS
# ==========================================

print("\n" + "=" * 65)
print("FINAL STATISTICAL TEST RESULTS")
print("=" * 65)

print(
    results_df[
        [
            "database",
            "matched_pairs",
            "p_value",
            "holm_adjusted_p_value",
            "rank_biserial_effect",
            "decision"
        ]
    ].to_string(index=False)
)

output_file = OUTPUT_DIR / "statistical_test_results.csv"

results_df.to_csv(output_file, index=False)

print("\nResults saved to:")
print(output_file)

print("\nStatistical testing completed successfully.")
