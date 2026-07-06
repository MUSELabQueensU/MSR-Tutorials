# Spec — `12-scott-knott.ipynb`

## Job

The paper compares six groups at once, OSS and OSS4SG crossed with early, mid
and late life stages, and reports a ranking rather than fifteen pairwise
tests. This notebook explains how that ranking is produced and what a shared
rank does and does not mean.

## Learning objectives

1. Say why fifteen pairwise comparisons is the wrong tool for six groups.
2. Describe Scott-Knott as recursive splitting of mean-ordered groups, with a
   test at each candidate split.
3. Run the lab's own implementation on the real retention data and read the
   resulting ranks.
4. Explain what the ESD variant adds and check whether the implementation in
   hand actually does it.

## Paper numbers this notebook targets

| Quantity | Published | Source |
|---|---|---|
| Groups compared | 6 (OSS/OSS4SG by early/mid/late) | `paper.txt:389-391` |
| Early OSS4SG retention ratio | 8% | `paper.txt:558-559` |
| Early OSS retention ratio | 3% | `paper.txt:558-559` |
| Early OSS4SG cluster | 4, the highest | `paper.txt:555-557` |
| Early OSS cluster | 3 | `paper.txt:557-558` |
| Mid and late | clusters 1 and 2, patterns similar | `paper.txt:566-568` |
| Effect size on the early comparison | medium to large | `paper.txt:559-561` |

Computed from `data/sample/join_leave_early.csv` (217 rows),
`join_leave_mid.csv` (145), `join_leave_late.csv` (73), using the retention
ratio `(J - L) / (J + L)` exactly as `scott_knott.py:19` writes it.

## The implementation, and what is wrong with calling it ESD

The lab's `scott_knott.py` is 96 lines and self-contained. Its algorithm,
verified against the source this session:

1. Compute the mean retention ratio per group and sort the six groups by it.
2. For every contiguous split point in that ordering, pool the raw values on
   each side and run `scipy.stats.f_oneway`. Keep the split with the largest F.
3. If that split's p-value is below `alpha = 0.05`, recurse into both halves.
   Otherwise stop and return the block unsplit.
4. Number the resulting blocks in order.

**X29, new.** The paper calls this "the Scott-Knott-ESD test" and says it
"incorporates both statistical significance and effect size, separating groups
only when differences exhibit medium or large effect sizes"
(`paper.txt:394-397`). The implementation in hand computes no effect size
anywhere. It splits on an F-test p-value alone. The learner greps the file for
an effect-size calculation, finds none, and concludes that what ran is
Scott-Knott, not Scott-Knott ESD.

This is the notebook's central exercise. The learner then adds a Cliff's delta
gate to the split rule, using the thresholds from notebook 11, reruns, and
compares the two rankings. If the ranking is unchanged, that is a real and
reportable result about this dataset, not a failure.

**X07 also lives here.** `scott_knott.py:19` writes the retention ratio into a
column named `JoinRatio` and then labels the plot axis `Retention Ratio`. One
quantity, two names, in a 96-line file.

## Prerequisites

Notebooks 10 and 11. The learner needs the retention ratio and needs to know
what a p-value and an effect size are.

## New concepts, maximum four

1. The multiple-comparison problem restated for six groups.
2. Recursive binary splitting on an ordering.
3. A rank as a statement about groups of groups, not about pairs.
4. What "sharing a rank" licenses you to say, and what it does not.

## Figures

1. Box plots of retention ratio for all six groups, ordered by mean, coloured
   by assigned rank. This is the paper's Figure 2 rebuilt.
2. A split tree showing which groups separated at which step and with what
   p-value, so the recursion is visible rather than described.

## Exercises, minimum three, all self-checking

1. Compute the mean retention ratio for early-stage OSS4SG and early-stage OSS
   and assert both against the values found this session. Failure message
   points at whether the learner used `(J-L)/(J+L)` or `J/(J+L)`.
2. Implement one split step by hand on the six group means and assert the
   split index that maximises F. Failure message explains that only contiguous
   splits of the mean-ordered list are candidates.
3. Grep the implementation for an effect-size computation and assert the count
   is zero. Failure message states that the absence is the finding.

## Predict-before-run, minimum two

1. "Six groups. How many pairwise comparisons would you need, and at alpha
   0.05 how many would come out significant by chance alone? Compute both
   before reading on."
2. "The paper says early-stage OSS4SG ranks highest. Predict whether mid and
   late stages separate from each other at all."

## Definition of done

Runs clean from a fresh kernel, no token, under 40 seconds. Six-group ranking
reproduced and displayed beside the published cluster numbers. The ESD
question answered with evidence from the source file. References cite the
paper, Scott and Knott 1974, Tantithamthavorn et al. for the ESD variant, and
the scipy documentation for `f_oneway`.
