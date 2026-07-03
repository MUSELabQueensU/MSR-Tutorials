# Spec — `13-time-series-and-softdtw.ipynb`

## Job

RQ2's engine. The learner turns a commit log into one curve per project, then
learns why comparing curves point by point is the wrong thing to do, then
groups projects by the shape of their curve rather than its timing.

This is the most mathematically demanding notebook in the series and the one
where the published result is least reproducible from the shipped data. Both
facts have to be handled openly.

## Learning objectives

1. Build a per-project time series of core development ratio from a commit
   table, and state what one point on that curve means.
2. Explain why Euclidean distance fails on two curves of the same shape offset
   in time, and what dynamic time warping does instead.
3. Choose k with an elbow curve and a silhouette score, and say what each one
   measures.
4. Run Soft-DTW k-means, read the four centroids, and name them.

## Paper numbers this notebook targets

| Quantity | Published | What the shipped data gives | Source |
|---|---|---|---|
| Clusters | K = 4 | 4, set explicitly | `paper.txt:721` |
| Silhouette | 0.404 | see X20 below | `paper.txt:721` |
| Late-stage High Constant Core | 55% OSS4SG, 25% OSS | 55.0% (11/20), 25.0% (3/12), exact | `cluster_distribution.csv` |
| Late-stage Declining | 0% OSS4SG, 50% OSS | 0.0% (0/20), 50.0% (6/12), exact | `cluster_distribution.csv` |
| OSS4SG weekly core churn | above 50% year-round | 48 of 53 weeks, mean 0.7062 | `weekly_core_ratio.csv` |
| OSS weekly core churn | below 50% most of the year | **above** 0.5 in 33 of 53 weeks, mean 0.5585 | `weekly_core_ratio.csv` |

**Two published claims do not reproduce, and the notebook says so plainly.**

**X20, the silhouette.** `elbow_scores.csv` gives 0.2637 at k = 4, not 0.404.
Its maximum is 0.4312, at k = 2. That file also carries an `inertia` column,
which Soft-DTW k-means does not produce, so the sweep it records is the plain
Euclidean path, not the Soft-DTW path the paper describes. The notebook runs
Soft-DTW itself and reports three numbers side by side: its own score, the
0.2637 in the shipped sweep, and the published 0.404. It asserts none of them
against 0.404.

**X21, Figure 5.** The paper says conventional OSS falls under 50% core churn
for most of the year. The data says conventional OSS is above 50% for 62% of
the year. The notebook plots the actual weekly series with a line at 0.5 drawn
across it and lets the learner count. The OSS4SG half of the claim holds and
the notebook says that too.

## Prerequisites

Notebooks 07, 09, 11. The learner needs a commit table, the core-contributor
definition, and enough statistics to know what a score between -1 and 1 means.

## New concepts, maximum five

1. Core development ratio as a per-period number between 0 and 1.
2. Resampling series of different lengths onto a common grid.
3. Dynamic time warping, and Soft-DTW as its differentiable relaxation.
4. Elbow and silhouette as two different answers to "how many groups".
5. A centroid as the average shape of a cluster.

## The alignment figure

Hand-built, not hotlinked. Two sine-like curves, one shifted by a fifth of a
period. Panel one draws the Euclidean pairing, index against index, and prints
the distance. Panel two draws the DTW warping path as connecting segments and
prints the smaller distance. The point is visual: identical shapes, very
different Euclidean distances, small DTW distance.

## Parameters, taken from the lab's own code

`metric="softdtw"`, `gamma=1.0`, `max_iter=50`, `random_state=42`, `n_init=4`
(`experiment_temporal_clustering.py:200-208`), series resampled to length 100
(`:124`), day-of-year index 1 to 365 (`:114`).

The notebook states each value, says where it came from, and flags two of
them: the script's own default is `--n-clusters 2` where the paper uses 4
(X09), and the day index drops 29 February where `daily_commit_frequency.csv`
keeps it (X23).

## Data plan

The shipped commit sample covers four projects, which is too few to cluster
into four groups honestly. So the notebook works in three stages:

1. **Build the machinery on the four real projects.** Series construction, the
   core ratio, resampling. Real data, small enough to print.
2. **Demonstrate the clustering on a synthetic set** of curves generated with
   a fixed seed to have the four published shapes. This is labelled clearly as
   synthetic and exists to show the algorithm working with enough series to
   mean something.
3. **Read the published clustering off `cluster_centroids.csv` and
   `cluster_distribution.csv`,** plot the four real centroids, and reproduce
   Table 4 exactly.

Stage 3 is where the paper's numbers get reproduced. Stages 1 and 2 are where
the method is learned. The notebook must never let a synthetic result be
mistaken for a published one.

## Cells

Target 56 cells, 26 code and 30 markdown. Code cells under 25 lines.

## Exercises, minimum three, all self-checking

1. Compute the Euclidean and DTW distances between two shifted copies of one
   curve, and assert DTW is the smaller. Failure message asks whether the
   learner shifted the copy at all.
2. Reproduce late-stage High Constant Core as 55% and 25% from
   `cluster_distribution.csv`. Failure message names the denominators, 20 and 12.
3. Count the weeks where conventional OSS core ratio exceeds 0.5 and assert 33.
   Failure message states this contradicts the paper's Figure 5 sentence and
   that the contradiction is the answer.

## Predict-before-run, minimum two

1. "Two identical curves, one shifted three days later. Will Euclidean
   distance call them similar or different? Will DTW?"
2. "The paper reports a silhouette of 0.404 at k = 4. The shipped elbow sweep
   records a score at k = 4 too. Write down whether you expect them to match."

## Definition of done

Runs clean from a fresh kernel, no token, under five minutes. Displays every
reproduced number beside its published value including the two that disagree.
Synthetic data labelled as synthetic at every appearance. References cite the
paper, Cuturi and Blondel on Soft-DTW, Sakoe and Chiba on DTW, and the tslearn
documentation.
