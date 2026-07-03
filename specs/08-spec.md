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

## The problem this notebook has to solve honestly

**The repository does not contain the pre-filter dataset.** What ships is the
post-filter output: 193 OSS4SG rows and 90 OSS rows, 283 together, against the
paper's 289. So the funnel cannot be run forwards on the real catalogue.

The notebook therefore does three things, in this order.

1. **Verifies Table 1 arithmetically** and draws the funnel from the published
   counts. The learner checks the paper's own sums and finds they close. That
   is a real skill and it takes four lines of code.
2. **Runs all five filters forwards on the 283 projects that did ship**, and
   shows that every one of them passes every filter, which is the expected
   result for an already-filtered file and confirms the filters were
   implemented correctly.
3. **States the 283-against-289 gap** and leaves it open, with the exact
   counts, rather than inventing six projects.

The fifth filter deserves its own attention: it removes zero projects at every
level. The notebook asks why a criterion that excludes nothing was reported at
all, and answers it: because reporting a filter that removed nothing is how a
reader knows it was applied.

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
2. Apply the `>= 10 contributors` filter to the shipped OSS4SG file and assert
   that 193 of 193 survive. Failure message points out that the file is
   already filtered so the expected removal is zero.
3. Compute the OSS4SG share before and after filtering, 422/1039 = 40.6%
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

Runs clean from a fresh kernel, no token, under 20 seconds. Funnel figure
saved to `figures/`. Filtered project list written to `data/derived/`. The
283-against-289 gap stated explicitly with both numbers. References cite the
paper, Pantiuchina et al. for the filtering approach, and Huang et al. for the
source catalogue.
