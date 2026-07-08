# Spec — `07-from-log-to-table.ipynb`

## Job

Turn a raw git log into the commit table the rest of the series analyses.
Parsing, bots, identities, churn. Ends in the one-click extractor.

## Learning objectives

1. Parse a git log into a DataFrame with one row per commit, robustly.
2. Identify and remove bot accounts, and say what each error costs.
3. Merge duplicate contributor identities with a deterministic rule.
4. Compute churn and name what it does and does not capture.

## New concepts, maximum five

1. A record separator, and parsing text that contains your delimiter.
2. Bot accounts, and the heuristics that catch them.
3. Identity resolution.
4. Churn as insertions plus deletions.
5. Merge commits, and why a mining study usually drops them.

## The verification against shipped data

The series ships `data/sample/commits_with_churn.csv`: 44,286 commits across
21 projects, with real `insertions`, `deletions`, `churn`, and the study's own
`is_core` flag. The learner parses a log themselves, then checks their columns
against that file's schema.

The honest caveat, stated once: that sample was drawn to fill all four cells
of ecosystem by stability and excludes projects whose core commit share is at
or below 0.05 or at or above 0.99. It over-represents projects with a healthy
core, and no population claim should rest on it.

## The identity-resolution result

The paper tested three methods and found no significant difference between
them, Kruskal-Wallis p = 0.94 (`paper.txt:314`), then chose the simplest. The
notebook makes the learner sit with what that p-value means: it is a failure
to detect a difference, not a demonstration that the three are equivalent. The
paper's own choice is defensible on other grounds (determinism and
interpretability), and it says so.

Duplicate reduction was 9 to 11% (`paper.txt:315`).

## The bot problem

The `[bot]` suffix is a convention, not a guarantee. The notebook builds a
filter, runs it over the 21-project sample's contributor list, and shows both
error directions: a human named something bot-like, and a bot that does not
announce itself. Precision and recall on a hand-labelled slice, computed live.

## The one-click extractor

`scripts/extract_commits.py`: takes a repo list, clones shallow, runs the log
with the safe separator, parses to a DataFrame, drops merges, flags bots,
normalises identities, computes churn, caches per repository, writes one
combined CSV. Demonstrated on two small repositories.

## Exercises, minimum three

1. Parse a supplied log containing a message with an embedded newline and
   assert the commit count. Failure message names the separator as the cause.
2. Write a bot filter and assert it catches a supplied list of bot names
   without catching a supplied list of human names. Failure message names the
   false positive or negative.
3. Normalise a supplied set of identities and assert the merged count.
   Failure message names which rule was missed.

## Predict-before-run, minimum two

1. "Predict what fraction of contributors in this sample are bots."
2. "Predict whether removing merge commits changes total churn a little or a
   lot."

## Definition of done

Runs clean from a fresh kernel, offline, under two minutes.
`scripts/extract_commits.py` importable and runnable. References cite Zhu and
Wei on identity resolution, Amreen et al. on ALFAA, the git documentation, and
the paper.
