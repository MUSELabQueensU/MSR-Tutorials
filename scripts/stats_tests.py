"""Mann-Whitney U, Bonferroni, and Cliff's delta, the way the paper applies them.

The paper compares 23 metrics between the two ecosystems, corrects the
significance threshold for that many comparisons, and reports an effect size
beside every p-value. This module does those three things.

    python scripts/stats_tests.py
    python scripts/stats_tests.py --metrics numStars numCommits
"""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import mannwhitneyu

REPO_ROOT = Path(__file__).resolve().parent.parent
SAMPLE = REPO_ROOT / "data" / "sample"

# Thresholds as the paper states them, paper.txt:277-278.
NEGLIGIBLE, SMALL, MEDIUM = 0.147, 0.33, 0.474

# The 23 metrics of Table 3 are what the correction divides by.
N_COMPARISONS = 23
FAMILY_ALPHA = 0.05

DEFAULT_METRICS = [
    "numStars", "numSubscribers", "numForks",
    "numContributors", "numCoreContributors",
    "numCommits", "numOpenPullRequests", "numClosedPullRequests",
    "numMergedPullRequests", "numOpenIssues", "numClosedIssues",
]


def bonferroni_alpha(n_comparisons=N_COMPARISONS, family_alpha=FAMILY_ALPHA):
    """The corrected threshold. The paper rounds 0.002174 to 0.0022."""
    return family_alpha / n_comparisons


def cliffs_delta(a, b):
    """Cliff's delta: the net rate at which a value from `a` exceeds one from `b`.

    Counts every pair once. Returns a number in [-1, 1], where a positive value
    indicates that `a` tends to be larger. Computed by sorting rather than by a
    pairwise double loop, which keeps it tractable on the full sample.
    """
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    a = a[~np.isnan(a)]
    b = b[~np.isnan(b)]
    if len(a) == 0 or len(b) == 0:
        return np.nan
    b_sorted = np.sort(b)
    greater = np.searchsorted(b_sorted, a, side="left").sum()
    less_or_equal = np.searchsorted(b_sorted, a, side="right").sum()
    ties = less_or_equal - greater
    less = len(a) * len(b) - less_or_equal
    return (greater - less) / (len(a) * len(b))


def magnitude(delta):
    """Map a delta onto the paper's four-way magnitude label."""
    if np.isnan(delta):
        return "undefined"
    d = abs(delta)
    if d < NEGLIGIBLE:
        return "negligible"
    if d < SMALL:
        return "small"
    if d < MEDIUM:
        return "medium"
    return "large"


def compare(oss4sg, oss, metric):
    """One row of Table 3: test, p-value, effect size, and the ratio."""
    a = oss4sg[metric].dropna().values
    b = oss[metric].dropna().values
    stat, p = mannwhitneyu(a, b, alternative="two-sided")
    delta = cliffs_delta(a, b)
    med_a, med_b = float(np.median(a)), float(np.median(b))
    return {
        "metric": metric,
        "n_oss4sg": len(a),
        "n_oss": len(b),
        "median_oss4sg": med_a,
        "median_oss": med_b,
        "U": float(stat),
        "p": float(p),
        "significant": bool(p < bonferroni_alpha()),
        "cliffs_delta": float(delta),
        "effect": magnitude(delta),
        # The paper's Table 3 defines its last column as (OSS4SG/OSS - 1).
        "ratio_minus_1": (med_a / med_b - 1) if med_b else np.nan,
    }


def run(metrics=None, sample_dir=SAMPLE):
    """Compare every named metric between the two filtered project files."""
    oss4sg = pd.read_csv(sample_dir / "Filtered-OSS4SG-Project-Info.csv")
    oss = pd.read_csv(sample_dir / "Filtered-OSS-Project-Info.csv")
    metrics = metrics or DEFAULT_METRICS
    return pd.DataFrame([compare(oss4sg, oss, m) for m in metrics])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--metrics", nargs="*", default=None)
    p.add_argument("--out", default=str(REPO_ROOT / "data" / "derived" / "table3_reproduction.csv"))
    args = p.parse_args()

    alpha = bonferroni_alpha()
    print(f"Bonferroni threshold: {FAMILY_ALPHA} / {N_COMPARISONS} = {alpha:.6f}")
    print(f"paper states p < 0.0022\n")

    results = run(args.metrics)
    show = results[["metric", "median_oss4sg", "median_oss", "p", "significant",
                    "cliffs_delta", "effect", "ratio_minus_1"]]
    print(show.to_string(index=False, float_format=lambda v: f"{v:.4f}"))

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    results.to_csv(out, index=False)
    print(f"\nwrote {out}")
    print("\nThese are raw metrics. The paper normalises every metric by source-code")
    print("character count before testing, so the direction and significance are")
    print("comparable here but the ratio column is not.")


if __name__ == "__main__":
    main()
