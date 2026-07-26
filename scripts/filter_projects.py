"""Apply the paper's five inclusion criteria to a project catalogue.

Script form of notebook 08. It takes the 1,039-project catalogue and returns
the projects that survive all five filters, together with the per-step removal
counts required to build Table 1.

    python scripts/filter_projects.py
    python scripts/filter_projects.py --contributor-column numContributors
    python scripts/filter_projects.py --cutoff 2024-10-31

Thresholds come from `narrowDownRepos()` in the study's `repoScraping.py`:
at least 10 contributors, 500 commits, 50 closed pull requests, a lifespan of
365 days, and a last contribution inside the year ending at the cutoff.

The cutoff moves the activity window; it does not reconstruct the catalogue as
it stood on an earlier date. See `is_active` for why.
"""

import argparse
from pathlib import Path

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parent.parent
SAMPLE = REPO_ROOT / "data" / "sample"

MIN_CONTRIBUTORS = 10
MIN_COMMITS = 500
MIN_CLOSED_PRS = 50
MIN_LIFESPAN_DAYS = 365

# The study's own code reads the system clock at this point. A filter that
# calls datetime.now() returns a different answer on every day it runs, so the
# cutoff is fixed explicitly here and overridable from the command line.
DEFAULT_CUTOFF = "2024-10-31"

STEPS = ["contributors", "commits", "closed_prs", "inactive", "lifespan"]


def load_catalogue(sample_dir=SAMPLE):
    """Load all 1,039 projects, tagging each with its ecosystem.

    The catalogue is distributed as four files, split by ecosystem and by
    activity, which are concatenated here into one table.
    """
    frames = []
    for category in ("OSS4SG", "OSS"):
        for state in ("Active", "Inactive"):
            path = sample_dir / f"{state}-{category}-Project-Info.csv"
            df = pd.read_csv(path)
            df["category"] = category
            df["shipped_active"] = state == "Active"
            frames.append(df)
    return pd.concat(frames, ignore_index=True)


def is_active(df, cutoff):
    """True where the last contribution falls on or after one year before the cutoff.

    The window is open at the top: only `last >= cutoff - 365 days` is tested.
    That reproduces the study, which evaluated activity against the clock at
    scrape time, when no contribution could postdate the test.

    One consequence has to be stated, because this repository once drew a false
    conclusion from it. With no upper bound the survivor count is a monotone
    step function of the cutoff, falling from 295 at 2024-06-01 to 256 at
    2025-06-01 on the shipped catalogue. Some cutoff therefore reaches most
    totals in that range, and a cutoff that reproduces a published total
    identifies nothing about the date the study used.

    Closing the window at the top would remove the monotonicity, and would not
    make the cutoff a way of reading the catalogue as it stood on an earlier
    date. `lastContribution` is one value frozen when the catalogue was
    scraped, not a commit history, so a project active in 2015 that went on
    committing until 2024 carries the 2024 date alone. Retroactive activity
    filtering is not recoverable from this column under either rule.
    """
    last = pd.to_datetime(df["lastContribution"], format="mixed", utc=True)
    return last >= (pd.Timestamp(cutoff, tz="UTC") - pd.Timedelta(days=365))


def apply_filters(df, contributor_column="numAuthenticatedContributors",
                  cutoff=DEFAULT_CUTOFF, order=None, use_shipped_active=False):
    """Run the five criteria in sequence, counting what each one removes.

    Returns (survivors, removals) where removals is a DataFrame with one row
    per step and one column per ecosystem.

    `order` changes which step is credited with a removal. It does not change
    the surviving set.

    `use_shipped_active` replaces the inactive step with the Active/Inactive
    split frozen in the shipped files. `cutoff` is not read on that path.
    """
    order = order or STEPS
    remaining = df.copy()
    rows = []

    for step in order:
        if step == "contributors":
            keep = remaining[contributor_column] >= MIN_CONTRIBUTORS
        elif step == "commits":
            keep = remaining["numCommits"] >= MIN_COMMITS
        elif step == "closed_prs":
            keep = remaining["numClosedPullRequests"] >= MIN_CLOSED_PRS
        elif step == "inactive":
            keep = remaining["shipped_active"] if use_shipped_active else is_active(remaining, cutoff)
        elif step == "lifespan":
            keep = remaining["lifespan"] >= MIN_LIFESPAN_DAYS
        else:
            raise ValueError(f"unknown filter step: {step}")

        removed = remaining[~keep]
        rows.append({
            "step": step,
            "removed_total": len(removed),
            "removed_OSS4SG": int((removed["category"] == "OSS4SG").sum()),
            "removed_OSS": int((removed["category"] == "OSS").sum()),
        })
        remaining = remaining[keep]

    return remaining, pd.DataFrame(rows)


def summarise(survivors, removals, start_total, cutoff=None,
              use_shipped_active=False):
    """Print the funnel in the shape of the paper's Table 1.

    `cutoff` and `use_shipped_active` are recorded under the table so that the
    counts carry the settings that produced them. At the default cutoff the two
    modes disagree on one project in the shipped catalogue, so a funnel printed
    without that line cannot be attributed to either mode.
    """
    print(f"{'step':<14}{'total':>8}{'OSS4SG':>9}{'OSS':>7}")
    print(f"{'initial':<14}{start_total:>8}{'':>9}{'':>7}")
    for _, r in removals.iterrows():
        print(f"{r['step']:<14}{r.removed_total:>8}{r.removed_OSS4SG:>9}{r.removed_OSS:>7}")
    n4 = int((survivors["category"] == "OSS4SG").sum())
    no = int((survivors["category"] == "OSS").sum())
    print(f"{'remaining':<14}{len(survivors):>8}{n4:>9}{no:>7}")
    if use_shipped_active:
        source = "shipped Active/Inactive split (cutoff not used)"
    else:
        source = f"activity window ending {cutoff}"
    print(f"\ninactive step: {source}")
    print("paper's Table 1 remaining: 289 (198 OSS4SG, 91 OSS)")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--contributor-column", default="numAuthenticatedContributors",
                   choices=["numAuthenticatedContributors", "numContributors"])
    p.add_argument("--cutoff", default=None,
                   help=f"end of the one-year activity window (default {DEFAULT_CUTOFF}); "
                        "read only when --use-shipped-active is absent")
    p.add_argument("--use-shipped-active", action="store_true",
                   help="use the Active/Inactive split frozen in the shipped files "
                        "instead of recomputing activity from the cutoff date; "
                        "this discards --cutoff")
    p.add_argument("--out", default=str(REPO_ROOT / "data" / "derived" / "filtered_projects.csv"))
    args = p.parse_args()

    if args.use_shipped_active and args.cutoff is not None:
        print(f"warning: --cutoff {args.cutoff} is discarded, because "
              "--use-shipped-active reads the Active/Inactive split frozen in "
              "the shipped files and never evaluates the date. Pass one flag "
              "or the other.")
    cutoff = args.cutoff if args.cutoff is not None else DEFAULT_CUTOFF

    catalogue = load_catalogue()
    survivors, removals = apply_filters(
        catalogue,
        contributor_column=args.contributor_column,
        cutoff=cutoff,
        use_shipped_active=args.use_shipped_active,
    )
    summarise(survivors, removals, len(catalogue), cutoff=cutoff,
              use_shipped_active=args.use_shipped_active)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    survivors.to_csv(out, index=False)
    print(f"\nwrote {len(survivors)} surviving projects to {out}")


if __name__ == "__main__":
    main()
