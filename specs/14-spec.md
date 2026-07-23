# Spec — `14-redo-rq1-and-rq2.ipynb`

## Job

The capstone. Every stage of the pipeline, run end to end, calling the module
scripts the learner has already built. It ends in one table: every number this
series produced, beside the number the paper published, with the gap named.

The learner leaves able to say "I reproduced the paper" and, more valuably,
able to say exactly which parts reproduced and which did not.

## Learning objectives

1. Run the full pipeline from raw catalogue to published claim without
   rewriting any analysis code.
2. Read a reproduction table and distinguish a match, a near-match with a
   known cause, and a genuine disagreement.
3. State what this study establishes and what it does not.

## Structure

One section per stage, each importing from `scripts/` rather than
re-implementing:

1. **Load** the 1,039-project catalogue from the four `Active`/`Inactive`
   files.
2. **Filter** with `scripts/filter_projects.py`, reproducing Table 1.
3. **Clean** contributors and flag core with `scripts/core_contributors.py`.
4. **Windows**: join and leave rates, retention ratio,
   `scripts/join_leave.py`.
5. **Quadrants**: the median split, sticky and magnetic.
6. **Statistics**: Mann-Whitney with Bonferroni, Cliff's delta,
   `scripts/stats_tests.py`.
7. **Ranking**: Scott-Knott over the six groups.
8. **Clustering**: Soft-DTW over the core development ratio series.

Each section is short. The teaching happened in notebooks 00 to 13; this one
is about seeing the parts connect.

## The final comparison table

This is the deliverable. Every row is a number this series computed beside the
published one, with a verdict. Verified values as of the build:

| Quantity | This series | Paper | Verdict |
|---|---|---|---|
| Initial catalogue | 1,039 (422 / 617) | 1,039 (422 / 617) | match |
| After filtering | 284 (194 / 90) | 289 (198 / 91) | near, cause X25 |
| Table 1 contributor removals | 514 | 517 | near, cause X25 |
| OSS4SG Stable | 59.7% | 60% | match |
| OSS Unstable | 71.2% | 74% | near, cause X19 |
| OSS4SG sticky | 63.2% | 63.4% | near, X19 |
| OSS magnetic | 74.0% | 75.4% | near, cause X19 |
| Early OSS4SG retention ratio | 8.48% median | 8% | match |
| Early OSS retention ratio | 2.94% median | 3% | match |
| Scott-Knott, early OSS4SG | cluster 4, highest | cluster 4, highest | match |
| Scott-Knott, all six groups | 4 / 3 / 2 / 2 / 1 / 1 | same | match |
| Bonferroni alpha | 0.05 / 23 = 0.002174 | 0.0022 | match |
| Late High Constant Core, OSS4SG | 55.0% | 55% | match |
| Late High Constant Core, OSS | 25.0% | 25% | match |
| Late Declining, OSS4SG | 0.0% | 0% | match |
| Late Declining, OSS | 50.0% | 50% | match |
| Clustering silhouette | computed live | 0.404 | **disagrees, X20** |
| OSS weekly core churn above 50% | 62% of weeks | "under 50% most of the year" | **disagrees, X21** |

Three verdict classes, and the notebook defines them before showing the table:
**match**, **near with a named cause**, and **disagrees**. A reproduction that
reports only matches is not a reproduction.

## The honest closing section

Not a recap. A short section titled with the question the learner can now
answer: what does this study establish?

It establishes that OSS4SG projects in this sample retain contributors better
in early stages, that their core contributors carry more of the work, and that
the two ecosystems separate cleanly on a six-group ranking. It does not
establish that a social mission causes any of it: each project is observed
once, with no intervention and no ordering between mission and outcome. The
paper does not say this itself, and X47 records that it uses causal verbs
instead. The notebook ends
by naming the two published claims that did not reproduce and pointing the
learner at `BUILD_LOG.md`.

## Prerequisites

All of 00 to 13.

## Cells

Target 48 cells, 22 code and 26 markdown. Code cells short, since the work is
in `scripts/`.

## Exercises, minimum three

1. Run the whole pipeline and assert the final comparison table has no empty
   verdict cell.
2. Change the core-contributor threshold from 80% to 70%, rerun, and assert
   the sticky percentage changes. Failure message asks whether the threshold
   was passed through or hardcoded.
3. Assert that the two disagreeing rows are still flagged as disagreeing.
   Failure message says that quietly turning a disagreement into a match is
   the failure mode this series exists to prevent.

## Predict-before-run, minimum two

1. "Before running: of the eighteen quantities in the comparison table, how
   many do you expect to match exactly?"
2. "You are about to lower the core threshold from 80% to 70%. Predict whether
   the sticky share goes up or down, and why."

## Definition of done

Runs clean from a fresh kernel, no token, under five minutes. Produces the
full comparison table. Every script in `scripts/` exercised at least once.
References cite the paper and the replication package DOI.
