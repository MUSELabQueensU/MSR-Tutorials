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

# Table 3 as the paper reports it, transcribed in
# research/paper-tables-verbatim.md:42-56. `p` is the paper's rounded p-value,
# `significant` is the green shading of that row, and `ratio` is the paper's
# last column, (OSS4SG/OSS - 1). Held here so that a run on this repository's
# subsample can be compared against the published result row by row.
PAPER_TABLE3 = {
    "numStars":              {"p": 0.00, "significant": True,  "ratio": -0.80},
    "numSubscribers":        {"p": 0.00, "significant": True,  "ratio": -0.70},
    "numForks":              {"p": 0.00, "significant": True,  "ratio": -0.76},
    "numContributors":       {"p": 0.58, "significant": False, "ratio": -0.45},
    "numCoreContributors":   {"p": 0.00, "significant": True,  "ratio": 1.80},
    "numCommits":            {"p": 0.00, "significant": True,  "ratio": 0.90},
    "numOpenPullRequests":   {"p": 0.15, "significant": False, "ratio": -0.20},
    "numClosedPullRequests": {"p": 0.00, "significant": True,  "ratio": 2.80},
    "numMergedPullRequests": {"p": 0.15, "significant": False, "ratio": 0.15},
    "numOpenIssues":         {"p": 0.11, "significant": False, "ratio": 0.10},
    "numClosedIssues":       {"p": 0.00, "significant": True,  "ratio": 2.00},
}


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


def compare_to_paper(results):
    """Row-by-row agreement between a `run` result and Table 3 of the paper.

    Two things are compared per metric: whether this run and the paper reach the
    same significance verdict, and whether the ratio (OSS4SG/OSS - 1) carries the
    same sign. Metrics absent from `PAPER_TABLE3` are skipped.
    """
    rows = []
    for r in results.itertuples():
        paper = PAPER_TABLE3.get(r.metric)
        if paper is None:
            continue
        rows.append({
            "metric": r.metric,
            "p": float(r.p),
            "significant": bool(r.significant),
            "ratio_minus_1": float(r.ratio_minus_1),
            "paper_p": paper["p"],
            "paper_significant": paper["significant"],
            "paper_ratio": paper["ratio"],
            "significance_agrees": bool(r.significant) == paper["significant"],
            "sign_agrees": bool(np.sign(r.ratio_minus_1) == np.sign(paper["ratio"])),
        })
    return pd.DataFrame(rows)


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

    agreement = compare_to_paper(results)
    if len(agreement):
        n = len(agreement)
        sign_ok = int(agreement["sign_agrees"].sum())
        sig_ok = int(agreement["significance_agrees"].sum())
        n_a, n_b = int(results["n_oss4sg"].max()), int(results["n_oss"].max())
        print(f"\nThese are raw metrics, tested untransformed on at most {n_a} OSS4SG")
        print(f"and {n_b} OSS projects. Against Table 3 of the paper, the sign of the")
        print(f"ratio column agrees on {sign_ok} of {n} metrics and the significance")
        print(f"verdict agrees on {sig_ok} of {n}.")
        differences = []
        for row in agreement[~agreement["significance_agrees"]].itertuples():
            verdict = "significant here" if row.significant else "not significant here"
            differences.append(f"  {row.metric}: p={row.p:.4f} ({verdict}), "
                               f"paper p={row.paper_p:.2f}")
        for row in agreement[~agreement["sign_agrees"]].itertuples():
            differences.append(f"  {row.metric}: ratio={row.ratio_minus_1:+.4f}, "
                               f"paper ratio={row.paper_ratio:+.2f}")
        if differences:
            print("The rows that differ:")
            for line in differences:
                print(line)
        else:
            print("Every compared row agrees with the published result.")
        print("The shipped files hold 193 OSS4SG and 90 OSS projects against the")
        print("paper's 198 and 91, so sample size does not account for a disagreement.")
        print("The cause of each differing row is open, and BUILD_LOG.md records what")
        print("is known about it.")
        dup = agreement[agreement["metric"].isin(
            ["numOpenPullRequests", "numMergedPullRequests"])]
        if len(dup) == 2 and dup["p"].nunique() == 1:
            print("numOpenPullRequests and numMergedPullRequests yield identical rows")
            print("because both columns hold identical values in the sample files.")


if __name__ == "__main__":
    main()
