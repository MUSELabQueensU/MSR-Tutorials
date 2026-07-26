"""Flag core contributors, under both of the definitions the paper gives.

The paper defines core contributors as "the top 20% of a project's contributors
who were responsible for 80% of its total commits". That sentence names two
distinct rules and assumes they coincide. On real data they do not.

The study's own code implements only the second rule: sort contributors by
commit count descending and take the smallest prefix whose commits reach 80%
of the project total. This script implements both and reports the difference.

    python scripts/core_contributors.py
    python scripts/core_contributors.py --rule top20
    python scripts/core_contributors.py --threshold 0.7
"""

import argparse
from pathlib import Path

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parent.parent
SAMPLE = REPO_ROOT / "data" / "sample"

DEFAULT_THRESHOLD = 0.80
DEFAULT_HEADCOUNT = 0.20


def core_by_commit_share(counts, threshold=DEFAULT_THRESHOLD, include_crosser=False):
    """The prefix of contributors whose cumulative commits stay within `threshold`.

    The boundary test determines membership. Testing the running total *after*
    adding each contributor, `cumsum <= threshold`, excludes the contributor
    who crosses the line. Testing *before* adding includes them.

    On the 21-project sample, excluding the crosser reproduces the study's own
    `is_core` column on 99.87% of 44,286 commits; including them reproduces it
    on 93.57%. The study therefore excludes the crosser, which is the default
    here. Pass include_crosser=True for the other reading.
    """
    ordered = counts.sort_values(ascending=False)
    target = threshold * ordered.sum()
    if not include_crosser:
        return set(ordered.index[ordered.cumsum() <= target])

    cumulative = 0.0
    core = []
    for name, n in ordered.items():
        if cumulative < target:
            core.append(name)
            cumulative += n
        else:
            break
    return set(core)


def core_by_headcount(counts, fraction=DEFAULT_HEADCOUNT):
    """The top `fraction` of contributors by headcount, rounded up.

    This is the first rule in the paper's sentence. No code in the study
    implements it.
    """
    ordered = counts.sort_values(ascending=False)
    k = max(1, int(-(-len(ordered) * fraction // 1)))
    return set(ordered.index[:k])


def flag(commits, rule="commit_share", threshold=DEFAULT_THRESHOLD,
         project_col="project", author_col="contributor"):
    """Add an `is_core_recomputed` column to a commit table."""
    out = commits.copy()
    out["is_core_recomputed"] = False
    for project, group in out.groupby(project_col):
        counts = group[author_col].value_counts()
        if rule == "commit_share":
            core = core_by_commit_share(counts, threshold)
        elif rule == "top20":
            core = core_by_headcount(counts, DEFAULT_HEADCOUNT)
        else:
            raise ValueError(f"unknown rule: {rule}")
        mask = (out[project_col] == project) & (out[author_col].isin(core))
        out.loc[mask, "is_core_recomputed"] = True
    return out


def compare_rules(commits, project_col="project", author_col="contributor"):
    """Per-project divergence between the two definitions."""
    rows = []
    for project, group in commits.groupby(project_col):
        counts = group[author_col].value_counts()
        a = core_by_commit_share(counts)
        b = core_by_headcount(counts)
        rows.append({
            "project": project,
            "contributors": len(counts),
            "core_80pct_prefix": len(a),
            "core_top20pct": len(b),
            "difference": len(a) - len(b),
            "agree_on": len(a & b),
        })
    return pd.DataFrame(rows).sort_values("difference", key=abs, ascending=False)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--commits", default=str(SAMPLE / "commits_with_churn.csv"))
    p.add_argument("--rule", default="commit_share", choices=["commit_share", "top20"])
    p.add_argument("--threshold", type=float, default=DEFAULT_THRESHOLD)
    p.add_argument("--out", default=str(REPO_ROOT / "data" / "derived" / "commits_core_flagged.csv"))
    args = p.parse_args()

    commits = pd.read_csv(args.commits)
    print(f"{len(commits):,} commits over {commits.project.nunique()} projects")

    comparison = compare_rules(commits)
    print("\nhow far apart the two definitions land, worst first:")
    print(comparison.head(10).to_string(index=False))
    print(f"\nthe two rules pick a different number of core contributors in "
          f"{(comparison.difference != 0).sum()} of {len(comparison)} projects")

    flagged = flag(commits, rule=args.rule, threshold=args.threshold)
    if "is_core" in flagged.columns:
        agree = (flagged.is_core == flagged.is_core_recomputed).mean()
        print(f"\nrecomputed flag agrees with the shipped `is_core` column on "
              f"{agree*100:.1f}% of commits")

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    flagged.to_csv(out, index=False)
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
