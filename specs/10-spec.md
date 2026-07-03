# Spec — `10-join-leave-and-quadrants.ipynb`

## Job

This notebook builds RQ1's engine. The learner arrives knowing what a commit
is and how to get one into a DataFrame. They leave able to say, from data,
which of two ecosystems keeps its people and which one replaces them.

It is also the notebook where the series stops trusting the paper. Three of
the discrepancies in `BUILD_LOG.md` land here, and the learner resolves them
against the data rather than being told an answer.

## Learning objectives

1. Turn a per-contributor activity record into join and leave rates over
   rolling three-month windows, and say what the denominator is.
2. Compute the retention ratio and read its sign and magnitude.
3. Classify projects into the four stability profiles with a median split, and
   derive sticky and magnetic from those four.
4. Judge a published method description against the data and report the
   disagreement instead of tuning until the numbers match.

## Paper numbers this notebook must reproduce

Read from `data/sample/join_leave_all_stages.csv` (217 rows: 144 OSS4SG,
73 OSS), verified this session.

| Quantity | This notebook produces | Paper publishes | Source of published value |
|---|---|---|---|
| OSS4SG Stable | 59.7% (86/144) | 60% | `paper.txt:573` |
| OSS Unstable | 71.2% (52/73) | 74% | `paper.txt:574` |
| OSS4SG sticky | 63.2% (91/144) | 63.4% | `paper.txt:575-576` |
| OSS magnetic | 74.0% (54/73) | 75.4% | `paper.txt:577` |

Global median thresholds: join 0.181235, leave 0.168802, `>` on both axes.

**The notebook must not close this gap by adjusting anything.** It displays
both columns and explains the cause: the published percentages are computed
over 198 OSS4SG and 91 OSS projects, the shipped file holds 144 and 73, and no
integer count out of 144 equals 63.4% (91/144 = 63.19%, 92/144 = 63.89%). The
published figure provably comes from a project set that is not in this
repository.

## Prerequisites

Notebooks 00, 07, 09. The learner must already have a commits table and know
what a core contributor is. No statistics beyond a median.

## New concepts, maximum five

1. A rolling window over time, and why three months rather than one.
2. Join rate and leave rate, both divided by contributors active in the window.
3. The five-month silence rule that turns a break into a departure.
4. Retention ratio as a signed, bounded summary of the two rates.
5. A median split as a way to make four groups out of two continuous axes.

## The three discrepancies this notebook teaches

**X18, the one it is built around.** `paper.txt:364-365` says the thresholds
are "the median join and leave rates as thresholds per category". Per-category
medians give 50.7% sticky for OSS4SG and 49.3% magnetic for OSS, which matches
nothing published. One global median pair across all 217 projects reproduces
all four published figures to within 2.8 points. The learner computes both,
sees which one lands, and concludes that the paper's method sentence does not
describe what the paper's numbers came from. Predict-before-run goes here.

**The two-formula warning.** `scott_knott.py:19` computes
`(Join - Leave) / (Join + Leave)` into a column it names `JoinRatio`, then
plots it with the y-axis label `Retention Ratio`. The brief also reports a
sibling script using `J / (J + L)`. The two differ: `J/(J+L)` is bounded
[0, 1] and centred at 0.5, while `(J-L)/(J+L)` is bounded [-1, 1] and centred
at 0. The notebook computes both on the same data, plots them side by side,
and shows that the paper's stated range of -1 to +1 (`paper.txt:387-388`)
identifies which one is meant.

**X06.** `BUFFER_MONTHS = 5` is applied as `timedelta(days=5 * 30)`, which is
150 days, not five calendar months. The notebook states the constant, states
what the code does with it, and leaves the learner to notice they differ.

## Figures

1. Join rate against leave rate, one panel per ecosystem, with the two median
   lines drawn and the four quadrants shaded and named. This is the paper's
   Figure 3 rebuilt. KDE shading over the scatter.
2. A grouped bar chart of the four profiles by ecosystem.
3. A two-panel comparison of the two retention-ratio formulas on identical
   data, to make the difference visible rather than described.

## Cells

Target 52 cells, 24 code and 28 markdown. Every code cell under 20 lines.

## Exercises, minimum three, all self-checking

1. Compute the global median join rate and assert it to six decimals. Failure
   message points at whether the learner filtered to one ecosystem first.
2. Classify one named project by hand from its two rates, and assert the
   profile string. Failure message names the two thresholds to compare against.
3. Recompute sticky share using per-category medians and assert it is 50.7%,
   proving to the learner that the paper's stated method gives the wrong
   answer. Failure message says the point of the exercise is the mismatch.

## Predict-before-run, minimum two

1. Before the median split: "The paper says thresholds are medians per
   category. Write down what percentage of OSS4SG projects you expect to be
   sticky under that rule, given the published answer is 63.4%."
2. Before the quadrant counts: "Which quadrant will hold the most conventional
   OSS projects, and roughly what share?"

## Error-recovery boxes

- `KeyError: 'Average Join Rate'` from the column names carrying spaces.
- `ValueError: cannot reindex on an axis with duplicate labels` when the
  learner sets a non-unique project name as index.
- Empty quadrant counts when a comparison is written against the wrong
  DataFrame after filtering.

## Definition of done

Runs clean from a fresh kernel with no token, under 60 seconds. Displays all
four reproduced percentages beside the published ones in a single comparison
table. References section cites the paper, Ferreira et al.'s quadrant model,
and Bock et al. for the three-month window. No banner comments, no em-dashes.
