# Spec — `11-mann-whitney-and-effect-sizes.ipynb`

## Job

Statistics from first principles, for someone who has never run a test. By the
end they can defend every statistical choice in the paper's Table 3, and they
know why a significant result can still be worthless.

## Learning objectives

1. Show that the paper's metrics are not normally distributed, and say what
   that rules out.
2. Compute a Mann-Whitney U statistic by hand on a tiny example, then with
   scipy, and get the same answer.
3. State what a p-value is and what it is not, without hedging.
4. Compute Cliff's delta by hand, classify it against the paper's thresholds,
   and explain why significance without it is not a finding.

## Paper numbers this notebook must reproduce

| Quantity | Value | Source |
|---|---|---|
| Metrics compared | 23 | `paper.txt:274`, Table 3 has exactly 23 rows |
| Bonferroni threshold | p < 0.0022 | `paper.txt:275` |
| Cliff's delta, negligible | \|d\| < 0.147 | `paper.txt:277` |
| Cliff's delta, small | 0.147 <= \|d\| < 0.33 | `paper.txt:277` |
| Cliff's delta, medium | 0.33 <= \|d\| < 0.474 | `paper.txt:278` |
| Cliff's delta, large | \|d\| >= 0.474 | `paper.txt:278` |
| Significant rows in Table 3 | 10 of 23 | `research/paper-tables-verbatim.md` |

0.05 / 23 = 0.002174, which the paper rounds to 0.0022. The notebook computes
that division rather than quoting it.

## Rows of Table 3 to reproduce

Three, computed live from the two `Filtered-*-Project-Info.csv` files:

| Metric | Column | Published p | Published effect | Published ratio |
|---|---|---|---|---|
| Star Count | `numStars` | 0.00 | L | -0.80 |
| Core Contributor Count | `numCoreContributors` | 0.00 | M | 1.80 |
| Commit Count | `numCommits` | 0.00 | M | 0.90 |

**X17 governs how this is presented.** The paper normalises every metric by
source-code character count before testing; the shipped files carry raw
counts. Raw medians give star counts of 217.0 against 5,393.5 and core
contributor counts of 4.0 against 3.0. The notebook reproduces the direction
and the significance of each row, states clearly that the ratio column cannot
be reproduced without the normaliser, and does not pretend otherwise.

**X16 gets its own exercise.** Table 3's caption defines its last column as
`(OSS4SG/OSS - 1)`. Under that definition the core-contributor entry of 1.80
means 2.8 times as many. The prose at `paper.txt:493` and the summary box at
`paper.txt:522` both read the same 1.80 as "1.8 times higher". The learner
computes both readings and decides which is consistent with the caption. There
is no right answer to hand them: the paper is internally inconsistent and
saying so is the exercise.

## Prerequisites

Notebooks 00, 08. No prior statistics.

## New concepts, maximum five

1. A distribution, and what skew looks like on a histogram.
2. Ranks, and the U statistic built from them.
3. The p-value, stated as what it is: the probability of data this extreme
   under the null, not the probability the null is true.
4. Multiple comparisons, and Bonferroni as the blunt correction.
5. Effect size, and Cliff's delta as a count of winning pairs.

## The by-hand worked example

Two groups of five numbers, chosen so every step is checkable on paper. The
learner ranks them by hand in a markdown table, computes U from the rank sums,
then runs `scipy.stats.mannwhitneyu` and matches. Same for Cliff's delta:
count the pairs where group A beats group B, subtract the reverse, divide by
the product of the sizes.

## Figures

1. Histogram plus QQ plot of star counts per group, showing the skew that
   rules out a t-test.
2. A dot diagram of the toy example with ranks annotated, so the U statistic
   is visible rather than asserted.
3. A bar chart of Cliff's delta for the three reproduced metrics, with the
   four threshold bands shaded behind it.

## Exercises, minimum three, all self-checking

1. Compute Bonferroni alpha for 23 metrics and assert it rounds to 0.0022.
   Failure message asks whether 0.05 or 0.01 was used as the family alpha.
2. Compute Cliff's delta by hand on the toy example and assert the value
   matches the library. Failure message names the sign convention.
3. Classify a supplied delta of 0.4 and assert the label is "medium". Failure
   message gives the four thresholds and asks which bracket 0.4 falls in.

## Predict-before-run, minimum two

1. "Star counts in these projects range from double digits to six figures.
   Sketch what the histogram looks like. Symmetric or skewed?"
2. "The paper tests 23 metrics at p < 0.05. If every metric were pure noise,
   how many would come out significant by chance? Compute it before reading
   about Bonferroni."

## Definition of done

Runs clean from a fresh kernel, no token, under 30 seconds. Three Table 3 rows
reproduced with p-value, effect-size label and direction beside the published
ones. The normalisation caveat stated before the first comparison, not after.
References cite the paper, Mann and Whitney's original, Cliff, Macbeth et al.
for the delta calculator the paper cites, and the scipy documentation.
