"""Join rates, leave rates, retention ratio, and the four stability profiles.

Script form of notebook 10. Reads the per-project average join and leave rates
the study computed over rolling three-month windows, and derives from them the
retention ratio and the quadrant classification.

    python scripts/join_leave.py
    python scripts/join_leave.py --thresholds per-category
    python scripts/join_leave.py --stage early

The comparison against the paper's four published quadrant shares is printed
only under `--stage all`, because those shares were computed over every project
rather than within a life stage.

Window constants from the study's `join_leave_from_contributors.py`:
three-month windows, a contributor counted as left after five months of
silence, cutoff 2024-10-31. Note the study applies the five months as
`timedelta(days=5 * 30)`, which is 150 days rather than five calendar months.
"""

import argparse
from pathlib import Path

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parent.parent
SAMPLE = REPO_ROOT / "data" / "sample"

JOIN = "Average Join Rate"
LEAVE = "Average Leave Rate"

WINDOW_MONTHS = 3
BUFFER_MONTHS = 5
CUTOFF_DATE = "2024-10-31"

STAGE_FILES = {
    "all": "join_leave_all_stages.csv",
    "early": "join_leave_early.csv",
    "mid": "join_leave_mid.csv",
    "late": "join_leave_late.csv",
}


def load(stage="all", sample_dir=SAMPLE):
    """Load one stage's per-project join and leave rates."""
    df = pd.read_csv(sample_dir / STAGE_FILES[stage])
    df["ecosystem"] = df["SG"].map({1: "OSS4SG", 0: "OSS"})
    return df


def retention_ratio(df):
    """(J - L) / (J + L), bounded [-1, 1], zero when joins balance leaves.

    The study's `scott_knott.py` writes this into a column it calls
    `JoinRatio` and then plots it labelled `Retention Ratio`. A sibling script
    uses J / (J + L) instead, which is bounded [0, 1] and centred at 0.5. The
    paper states a range of -1 to +1, which identifies this one.
    """
    return (df[JOIN] - df[LEAVE]) / (df[JOIN] + df[LEAVE])


def retention_ratio_alternative(df):
    """J / (J + L), the other formula found in the lab's scripts.

    Retained so that the two definitions can be compared directly.
    """
    return df[JOIN] / (df[JOIN] + df[LEAVE])


def classify(df, thresholds="global"):
    """Assign each project one of the four stability profiles.

    `thresholds="global"` splits at the median across every project.
    `thresholds="per-category"` splits within each ecosystem, which is what
    the paper's text says and which reproduces none of its numbers.
    """
    out = df.copy()
    if thresholds == "global":
        out["_hi_join"] = out[JOIN] > out[JOIN].median()
        out["_hi_leave"] = out[LEAVE] > out[LEAVE].median()
    elif thresholds == "per-category":
        for eco, group in out.groupby("ecosystem"):
            out.loc[group.index, "_hi_join"] = group[JOIN] > group[JOIN].median()
            out.loc[group.index, "_hi_leave"] = group[LEAVE] > group[LEAVE].median()
    else:
        raise ValueError(f"unknown thresholds: {thresholds}")

    def profile(row):
        if not row["_hi_join"] and not row["_hi_leave"]:
            return "Stable"
        if row["_hi_join"] and row["_hi_leave"]:
            return "Unstable"
        if row["_hi_join"] and not row["_hi_leave"]:
            return "Attractive"
        return "Unattractive"

    out["profile"] = out.apply(profile, axis=1)
    # sticky = low leave, magnetic = high join. Both derived, not measured.
    out["sticky"] = out["profile"].isin(["Stable", "Attractive"])
    out["magnetic"] = out["profile"].isin(["Unstable", "Attractive"])
    return out.drop(columns=["_hi_join", "_hi_leave"])


def summarise(classified):
    """Per-ecosystem shares of each profile, plus sticky and magnetic."""
    rows = []
    for eco, g in classified.groupby("ecosystem"):
        n = len(g)
        row = {"ecosystem": eco, "n": n}
        for p in ["Stable", "Unstable", "Attractive", "Unattractive"]:
            row[p] = round((g["profile"] == p).sum() / n * 100, 1)
        row["sticky"] = round(g["sticky"].sum() / n * 100, 1)
        row["magnetic"] = round(g["magnetic"].sum() / n * 100, 1)
        rows.append(row)
    return pd.DataFrame(rows)


# The paper's four headline quadrant shares. They were computed over every
# project at once, which is the `all` stage here; the paper reports no
# per-stage quadrant shares, so these constants are comparable to a run of
# this script only when --stage all is in effect.
PUBLISHED_STAGE = "all"

PUBLISHED = {
    ("OSS4SG", "Stable"): 60.0,
    ("OSS", "Unstable"): 74.0,
    ("OSS4SG", "sticky"): 63.4,
    ("OSS", "magnetic"): 75.4,
}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stage", default="all", choices=list(STAGE_FILES))
    p.add_argument("--thresholds", default="global", choices=["global", "per-category"])
    p.add_argument("--out", default=str(REPO_ROOT / "data" / "derived" / "quadrants.csv"))
    args = p.parse_args()

    df = load(args.stage)
    df["retention_ratio"] = retention_ratio(df)
    classified = classify(df, args.thresholds)
    summary = summarise(classified)

    print(f"stage={args.stage}  thresholds={args.thresholds}  n={len(df)}")
    print(f"median join {df[JOIN].median():.6f}  median leave {df[LEAVE].median():.6f}\n")
    print(summary.to_string(index=False))

    if args.stage == PUBLISHED_STAGE:
        print("\nagainst the published figures:")
        for (eco, key), published in PUBLISHED.items():
            got = summary.loc[summary.ecosystem == eco, key]
            if len(got):
                got = float(got.iloc[0])
                print(f"  {eco:7s} {key:<9s} you: {got:>5.1f}%   paper: {published:>5.1f}%   gap {abs(got-published):.1f} pt")
    else:
        print(
            f"\nno comparison against the published figures at stage={args.stage}."
            f"\n  The paper reports no per-stage quadrant shares, and its four published"
            f"\n  shares come from a project set that is not in this repository, which"
            f"\n  BUILD_LOG.md records as X19. This run covers {len(df)} projects in the"
            f" {args.stage} window."
            f"\n  A gap printed here would measure two different populations against each"
            f"\n  other rather than a failure to reproduce."
            f"\n  Rerun with --stage {PUBLISHED_STAGE} for the comparison this repository"
            f" can make."
        )

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    classified.to_csv(out, index=False)
    print(f"\nwrote {out}")


if __name__ == "__main__":
    main()
