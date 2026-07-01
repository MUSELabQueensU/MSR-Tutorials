# Spec — `00-hello-jupyter.ipynb`

## Job

The learner has never opened a terminal. This notebook exists so that within
thirty minutes they have run code, loaded real research data, produced a real
figure, and seen one number from a published paper appear on their own screen.
Nothing here teaches method. The whole notebook is a success experience.

If the learner finishes 00 and feels capable, the series works. If they finish
it confused, nothing downstream matters.

## Learning objectives

1. Run a Jupyter cell, and read what the execution counter and the kernel
   indicator are telling you.
2. Load a CSV into a pandas DataFrame and inspect its shape, columns, and first
   rows.
3. Compute one summary statistic on a real column and read the answer.
4. Draw one labelled bar chart and save it to `figures/`.

## Paper numbers this notebook must reproduce

Only one, and it is qualitative-plus-one-statistic by design.

- **Claim.** "conventional OSS projects are significantly more popular than
  OSS4SG projects across all popularity metrics with a large effect size"
  (`paper.txt:471-474`).
- **Reproduced as.** Median star count per group, computed live from
  `data/sample/Filtered-OSS4SG-Project-Info.csv` and
  `Filtered-OSS-Project-Info.csv`, displayed beside the paper's claim.
- **Honesty requirement.** The notebook must state that the paper's Table 3
  ratios are computed on metrics normalised by source-code character count,
  so a raw median reproduces the *direction* of the finding, not the ratio.
  Do not imply the raw median reproduces Table 3.

## Prerequisites

None. Assume the learner has run `setup.sh` and nothing else. Assume they do
not know what a kernel is, what a DataFrame is, or that code cells run in the
order you press them, not the order they appear.

## New concepts, maximum five

1. Cell, kernel, execution order.
2. DataFrame, and the three questions you ask a new one (`shape`, `columns`, `head`).
3. A column as a series of values you can take a median of.
4. A figure as an object you build and then save.
5. `assert` as the way this series checks your work.

## Cells

Target 34 cells, 16 code and 18 markdown. Every code cell under 15 lines.

## Exercises, minimum three, all self-checking

1. Read the shape of the OSS table and assert the row count. The failure
   message must mention that 90 is the number on disk and 91 is the number in
   the paper, and point at notebook 08.
2. Compute the median fork count for OSS4SG and assert it against the value on
   disk.
3. Change the bar chart to plot subscribers instead of stars, and assert the
   figure file exists on disk afterwards.

## Predict-before-run, minimum two

1. Before loading: "the OSS4SG table has 27 columns. Write down three you
   expect to find." Then show the real list.
2. Before the median: "conventional OSS or OSS4SG, which has more stars, and by
   roughly what factor?" Then show 5,393.5 against 217.

## Error-recovery boxes

- `ModuleNotFoundError: No module named 'pandas'` -> wrong kernel selected.
- `FileNotFoundError` on the CSV -> notebook started from the wrong folder,
  with the `Path` fix shown.
- `NameError: name 'df' is not defined` -> cells run out of order, restart and
  run all.

## The paper-specific detail no generic tutorial could have

The OSS4SG file has 193 rows but 186 unique project names: seven names appear
twice. The notebook shows this with `duplicated().sum()` and leaves it as an
open question for notebook 08 rather than explaining it away.

## Definition of done

Runs clean from a fresh kernel with no token present, in under 30 seconds.
Reproduces the popularity direction beside the paper's claim. References
section present. No banner comments, no em-dashes, no banned vocabulary.
