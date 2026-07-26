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

`--threshold` governs the commit-share rule wherever it appears in a run: the
per-project comparison table and the recomputed flag are both computed at the
requested value, and both printed blocks state which value produced them.
"""

import argparse
import sys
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

    The exclusion has a degenerate case. Commit counts are positive, so the
    cumulative sum is strictly increasing and the selected set is always a
    prefix of the descending order. When the largest contributor alone holds
    more than `threshold` of the project's commits, every cumulative total
    exceeds the target and the prefix is empty: the project's dominant
    maintainer is classified as non-core. That outcome contradicts every
    reading of the paper's sentence, and the include_crosser=True branch below
    cannot reach it because it always admits the first contributor. This
    function therefore retains the largest contributor in that case and reports
    the contributor and the share held on stderr. On the shipped
    21-project sample the case does not arise at the default threshold of 0.80,
    where the largest share is 0.7356 (greenrobot_EventBus); it arises at
    `--threshold 0.7` for RoaringBitmap_RoaringBitmap (1,699 of 2,416 commits,
    0.703) and greenrobot_EventBus (395 of 537, 0.736).
    """
    ordered = counts.sort_values(ascending=False)
    if len(ordered) == 0:
        return set()
    total = ordered.sum()
    target = threshold * total
    if not include_crosser:
        core = set(ordered.index[ordered.cumsum() <= target])
        if not core:
            top = ordered.index[0]
            share = ordered.iloc[0] / total
            # Reported through stderr rather than `warnings.warn`, whose
            # formatter prefixes the absolute path of this file and writes it
            # into every notebook that stores the output.
            print(
                f"warning: contributor {top!r} holds {ordered.iloc[0]:,} of "
                f"{total:,} commits ({share:.1%}), above the {threshold:.0%} "
                f"threshold, so the prefix that excludes the crossing "
                f"contributor is empty; retaining {top!r} as the sole core "
                f"contributor",
                file=sys.stderr,
            )
            return {top}
        return core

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


def compare_rules(commits, threshold=DEFAULT_THRESHOLD,
                  project_col="project", author_col="contributor"):
    """Per-project divergence between the two definitions, at `threshold`.

    The commit-share column is computed at the `threshold` given here, so a
    caller that varies the threshold sees the table move with it. The headcount
    column is fixed at DEFAULT_HEADCOUNT, which is the paper's 20%.

    The table reports no overlap count, because the overlap carries no
    information. Both rules select a prefix of the same descending order of the
    same `value_counts()` Series, so one core set is always contained in the
    other and their intersection is always the smaller of the two. A column
    holding len(a & b) would restate min of the two count columns beside it on
    every project, and it is a restatement, not a measurement: the two
    definitions can never name different individuals, only cut the same ranked
    list at different depths. That depth is what `difference` reports.

    `top20pct_commit_share` states the fraction of the project's commits held by
    the headcount rule's set, which is the assumption the paper's sentence makes
    and the quantity the two count columns do not expose.
    """
    rows = []
    for project, group in commits.groupby(project_col):
        counts = group[author_col].value_counts()
        a = core_by_commit_share(counts, threshold)
        b = core_by_headcount(counts)
        rows.append({
            "project": project,
            "contributors": len(counts),
            "core_share_prefix": len(a),
            "core_top20pct": len(b),
            "difference": len(a) - len(b),
            "top20pct_commit_share": counts[list(b)].sum() / counts.sum(),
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

    comparison = compare_rules(commits, threshold=args.threshold)
    print(f"\nhow far apart the two definitions land at commit share "
          f"{args.threshold:.2f} against headcount {DEFAULT_HEADCOUNT:.2f}, "
          f"worst first:")
    print(comparison.head(10).to_string(index=False))
    print(f"\nthe two rules pick a different number of core contributors in "
          f"{(comparison.difference != 0).sum()} of {len(comparison)} projects")

    flagged = flag(commits, rule=args.rule, threshold=args.threshold)
    if "is_core" in flagged.columns:
        agree = (flagged.is_core == flagged.is_core_recomputed).mean()
        label = (f"commit share {args.threshold:.2f}" if args.rule == "commit_share"
                 else f"headcount {DEFAULT_HEADCOUNT:.2f}")
        print(f"\nrecomputed flag under the {label} rule agrees with the shipped "
              f"`is_core` column on {agree*100:.1f}% of commits")

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    flagged.to_csv(out, index=False)
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
