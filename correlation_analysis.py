import pandas as pd
from scipy.stats import pearsonr, spearmanr
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent / "data"

matches = pd.read_csv(
    DATA_DIR / "match_statistics_2025_2026.csv"
)

STAT_COLUMNS = [
    "Shots",
    "ShotsOnTarget",
    "ShotAccuracy",
    "Corners",
    "Fouls",
    "YellowCards"
]

results = []

for column in STAT_COLUMNS:
    pearson_corr, pearson_p = pearsonr(
        matches[column],
        matches["Points"]
    )

    spearman_corr, spearman_p = spearmanr(
        matches[column],
        matches["Points"]
    )

    results.append({
        "Statistic": column,
        "Pearson": round(pearson_corr, 4),
        "Spearman": round(spearman_corr, 4),
        "PearsonPValue": round(pearson_p, 4),
        "SpearmanPValue": round(spearman_p, 4)
    })

correlations = pd.DataFrame(results)

correlations = correlations.sort_values(
    by="Spearman",
    key=lambda values: values.abs(),
    ascending=False
).reset_index(drop=True)

print("=== CORRELATION ANALYSIS 2025/2026 ===")
print("\nCorrelations with match points:")
print(correlations.to_string(index=False))

output_path = DATA_DIR / "correlations_2025_2026.csv"

correlations.to_csv(output_path, index=False)

print(f"\nSaved file: {output_path}")
