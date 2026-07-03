# Spec — `09-people-cleaning-and-core.ipynb`

## Job

Two jobs that both come down to deciding who counts as a person and who counts
as important. Bot removal and identity resolution first, then the
core-contributor definition, which is the single most consequential definition
in the paper.

## Learning objectives

1. Identify and remove bot accounts from a contributor list, and say what you
   lose by getting it wrong in each direction.
2. Merge duplicate contributor identities by normalising usernames and emails.
3. Compute the core-contributor set as the smallest prefix reaching 80% of a
   project's commits, and draw the Lorenz curve that makes the cut visible.
4. Read a paper's stated definition against its code and act on the difference.

## Paper numbers this notebook must reproduce

| Quantity | Value | Source |
|---|---|---|
| Identity resolution methods compared | 3 | `paper.txt:304-312` |
| Kruskal-Wallis across the three methods | p = 0.94 | `paper.txt:314` |
| Duplicate reduction | 9 to 11% | `paper.txt:315` |
| Core cut | 80% of commits | `paper.txt:616-618` |

Computed live from `data/sample/RQ2_commits_with_core.csv`, whose
`core_contributor` column is the study's own output, so the notebook's
recomputation can be checked against it directly.

## X05, the contradiction this notebook is built around

The paper says (`paper.txt:616-618`, PDF p.7, verbatim):

> "Following the 80/20 rule commonly used in prior work [13], we classified the
> top 20% of a project's contributors who were responsible for 80% of its total
> commits as core contributors."

That sentence names two different rules and assumes they coincide.

The lab's own code implements only the second (`experiment_commit_analysis.py:267-276`):
sort contributors by commit count descending, walk down adding contributors
while the running total is below 80% of the project's commits, stop. There is
no 20% headcount cap anywhere in the file.

The two rules agree only when a project's contribution curve is exactly
Pareto. The notebook computes both on all four shipped projects and shows how
far apart they land. That difference is the fix-the-bug exercise, replacing the
`.head(2)` exercise the brief asked for, which does not exist (X13).

The boundary detail matters too and gets its own paragraph: the loop tests
`cumulative < threshold` *before* adding, so the contributor who crosses 80% is
included and the resulting set covers slightly more than 80%. Writing `<=`
instead, or testing after adding, changes the core set size on real data.

## Prerequisites

Notebooks 00, 07. The learner needs a commit table with an author column.

## New concepts, maximum five

1. A bot as an account, and the heuristics that catch one.
2. Identity resolution, and why one human appears as several contributors.
3. Cumulative share, and the Lorenz curve that draws it.
4. The 80% cut as a prefix, not a percentile.
5. Deterministic against probabilistic methods, and why a paper might choose
   the weaker-sounding one.

## Figure

A Lorenz curve per project: contributors on the x-axis ordered by commit count
descending, cumulative commit share on the y-axis, a horizontal line at 0.80,
a vertical line at the cut, and the two candidate cuts (80%-prefix and top-20%
headcount) marked separately so the gap between them is visible. Zero-based on
both axes.

## Verification against the shipped labels

The file already has a `core_contributor` column produced by the study. The
notebook recomputes the flag from scratch and compares, per project:

| Project | Commits | Flagged core in file |
|---|---|---|
| OpenRefine | 8,776 | 7,750 (88.3%) |
| free-programming-books | 9,523 | 5,312 (55.8%) |
| the-book-of-secret-knowledge | 1,069 | 932 (87.2%) |
| spinningup | 99 | 32 (32.3%) |

All four read from `data/sample/RQ2_commits_with_core.csv` this session. A
mismatch between the recomputation and the shipped flag is itself a finding
and the notebook reports it rather than hiding it.

## Exercises, minimum three, all self-checking

1. Compute the core set for `spinningup` under both definitions and assert
   the two sizes. Failure message names which comparison operator to check.
2. Assert that the recomputed core flag matches the shipped column on
   OpenRefine, or report the count that differs.
3. Write a bot filter and assert it catches a supplied list of known bot
   names without catching a supplied list of human names. Failure message
   names the false positive or false negative.

## Predict-before-run, minimum two

1. "A project has 100 contributors. How many do you expect are core? Write the
   number down before drawing the Lorenz curve."
2. "Three identity-resolution methods were compared and the paper reports
   p = 0.94. Before reading on: does that p-value argue for the complicated
   method or the simple one?"

## The supervisor's rule

This notebook carries the terminology rule: the study measures join rates,
leave rates and a retention ratio, so the word for what it measures is
retention, never turnover. Naming a construct you did not measure is how a
reviewer stops trusting a paper.

## Definition of done

Runs clean from a fresh kernel, no token, under 45 seconds. Lorenz figure
saved. Recomputed core flags written to `data/derived/`. Both core definitions
computed and compared. References cite the paper, Ferreira et al. for the
80/20 rule, Zhu and Wei for username and email normalisation, and Amreen et al.
for the machine-learning alternative.
