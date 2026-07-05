# Spec — `08-the-filtering-funnel.ipynb`

## Job

Turn a catalogue of 1,039 repositories into the 289 the paper studies, one
filter at a time, and reconcile against Table 1 at every step. This is the
notebook that teaches that a dataset is a decision, not a given.

## Learning objectives

1. Apply five inclusion criteria in sequence and count what each one removes.
2. Explain why filter order changes the per-step counts but not the final set.
3. Draw a funnel figure that a reader can audit against the paper's Table 1.
4. Notice when the data you hold cannot reach the number you were promised,
   and report the gap rather than closing it.

## Paper numbers this notebook must reproduce

Table 1, transcribed from the PDF and reconciled in
`research/paper-tables-verbatim.md`:

| Filtering step | # Projects | # OSS4SG | # OSS |
|---|---|---|---|
| Initial dataset | 1,039 | 422 | 617 |
| Removed: < 10 contributors | 517 | 122 | 395 |
| Removed: < 500 commits | 131 | 37 | 94 |
| Removed: < 50 closed PRs | 21 | 9 | 12 |
| Removed: inactive > 1 year | 81 | 56 | 25 |
| Removed: lifespan < 1 year | 0 | 0 | 0 |
| Remaining | 289 | 198 | 91 |

All three columns close: 1,039 - 517 - 131 - 21 - 81 - 0 = 289,
422 - 122 - 37 - 9 - 56 - 0 = 198, 617 - 395 - 94 - 12 - 25 - 0 = 91.

## The data, and what it makes possible

The pre-filter catalogue ships. It is split by activity rather than stored as
one file:

| File | Rows |
|---|---|
| `data/sample/Active-OSS4SG-Project-Info.csv` | 235 |
| `data/sample/Inactive-OSS4SG-Project-Info.csv` | 187 |
| `data/sample/Active-OSS-Project-Info.csv` | 170 |
| `data/sample/Inactive-OSS-Project-Info.csv` | 447 |

235 + 187 = 422 OSS4SG, 170 + 447 = 617 OSS, 1,039 together. **The learner
runs the whole funnel forwards on the real catalogue**, from 1,039 down.

Thresholds recovered from `narrowDownRepos()` in `repoScraping.py:1308-1415`:
`minContributors = 10`, `minCommits = 500`, `minClosedPRs = 50`,
`minLifespan = 365` days.

## What the funnel actually produces, run this session

| Contributor column | contrib | commits | PRs | inactive | lifespan | Remaining |
|---|---|---|---|---|---|---|
| `numAuthenticatedContributors` | 514 | 133 | 22 | 86 | 0 | 284 (194/90) |
| `numContributors` | 453 | 172 | 31 | 94 | 0 | 289 (199/90) |
| *published Table 1* | *517* | *131* | *21* | *81* | *0* | *289 (198/91)* |

Neither column reproduces Table 1 exactly, and the notebook is built on
explaining why rather than on hiding it.

**X24, which column.** The code tests `numAuthContributors < minContributors`
at `repoScraping.py:1352`, having assigned `numContributors` on the line above
and then never used it. The authenticated column reproduces the published
per-step removals to within five projects; the plain column is off by 64 on
the first step alone. Table 1's row label says only "< 10 Contributors". The
learner runs both and decides which the paper used.

**X25, the reason it cannot close.** `isRepoActive()` computes
`datetime.now() - timedelta(days=365)` at `repoScraping.py:751-761`. The
filter reads the clock, so its answer depends on the day it runs. The shipped
Active/Inactive split was frozen in February 2025 and the paper's table came
from an earlier run. That is the entire residual gap: 86 removed against 81
published, 284 remaining against 289.

This is the most valuable lesson in the notebook. A criterion phrased as
"active in the last year" is not reproducible; the same criterion phrased as
"last contribution after 2024-10-31" is. The learner rewrites the filter to
take an explicit cutoff date and watches it become deterministic.

**X26, order.** Both filter orders reach the same remaining count, while the
per-step removals differ by an order of magnitude: the activity step removes
634 projects when applied first and 86 when applied fourth. Table 1's ordering
is a presentation choice, not the execution order in the code. The learner
runs both orders and sees the final set is identical.

The fifth filter deserves its own attention: it removes zero projects at every
level. The notebook asks why a criterion that excludes nothing was reported at
all, and answers it: reporting a filter that removed nothing is how a reader
knows it was applied.

## Prerequisites

Notebooks 00, 04, 07. The learner needs DataFrames, the repository metadata
fields, and a commit table.

## New concepts, maximum four

1. An inclusion criterion, and the difference between a criterion and a
   preference.
2. A funnel as a sequence of set differences, and why order matters for
   attribution but not for the result.
3. Reconciliation: checking that the parts sum to the whole.
4. Survivorship: what a filtered file can and cannot tell you.

## Figure

A horizontal funnel, one bar per step, each bar split into OSS4SG and OSS with
the palette colours, every bar labelled with its count, and the removed count
annotated between consecutive bars. Zero-based axis.

## Exercises, minimum three, all self-checking

1. Reconcile Table 1's project column and assert the residual is 0. Failure
   message says to check whether the initial row was included in the sum.
2. Load the four pre-filter files and assert the totals are 422, 617 and
   1,039. Failure message names which of the four files is the likely culprit.
3. Run the contributor filter under both candidate columns and assert the two
   removal counts, 514 and 453. Failure message states that the two columns
   disagree by 61 projects and asks which one Table 1's label refers to.
4. Rewrite the activity filter to take an explicit cutoff date of 2024-10-31
   instead of `datetime.now()`, and assert the result is stable across two
   calls. Failure message explains that a filter reading the clock returns a
   different answer tomorrow.
5. Compute the OSS4SG share before and after filtering, 422/1039 = 40.6%
   against 198/289 = 68.5%, and assert both. Failure message explains that
   filtering changed the composition of the dataset, which is the point.

## Predict-before-run, minimum two

1. "Of the 1,039 projects, how many survive all five filters? Write your guess
   down before you look at Table 1."
2. "Which of the five criteria do you think removes the most projects? Rank
   them, then check."

## The paper-specific detail no generic tutorial could have

The fifth criterion, lifespan under one year, removes exactly zero projects
from all 1,039. It is reported anyway. That is the correct thing to do and the
notebook explains why.

## Definition of done

Runs clean from a fresh kernel, no token, under 30 seconds. Funnel figure
saved to `figures/`. Filtered project list written to `data/derived/`. The
284-against-289 gap stated explicitly with its cause (X25). References cite the
paper, Pantiuchina et al. for the filtering approach, and Huang et al. for the
source catalogue.
