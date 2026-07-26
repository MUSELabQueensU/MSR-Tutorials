#%% md
# 13. Time series and Soft-DTW

RQ2 asks whether core contributors hold a steady share of a project's code churn, lose it, or
acquire it. Answering that requires reducing each commit log to one curve, then grouping curves
whose shapes agree even when the shapes occur at different times.

Three stages follow, separated by the provenance of their data. Stage one builds the curve
construction on 21 real projects from `commits_with_churn.csv`. Stage two demonstrates the
clustering on a synthetic set generated under a fixed seed and shaped to resemble the four
published patterns; 21 projects cannot credibly be divided into four groups, so stage two supports
no finding, and everything it names, draws or prints is marked SYNTHETIC. Stage three reads the
lab's published clustering from two shipped CSV files and reproduces Table 4. Not every claim
survives that stage, and those that do not are shown rather than smoothed.

Prerequisites are notebooks 07, 09 and 11.

#%% code
import sys

sys.path.insert(0, "..")

import time

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import tslearn
from tslearn.clustering import TimeSeriesKMeans, silhouette_score
from tslearn.metrics import dtw, dtw_path, soft_dtw
from tslearn.preprocessing import TimeSeriesResampler, TimeSeriesScalerMinMax

from tutorial.style import OSS4SG, OSS, CORE, MUTED, CLUSTER_COLORS, apply_style, finish, savefig
from tutorial.checks import check, close_to, compare_to_paper

apply_style()
print("tslearn", tslearn.__version__, "imported with no warnings")

#%% md
tslearn emits an import warning when `h5py` is absent. The package is installed here, so the cell
above printed a single line. A warning mentioning `h5py` indicates an incomplete environment, and
`pip install h5py` inside the `msr-tutorials` environment resolves it.

## The commit table

`commits_with_churn.csv` holds one row per commit, with core status resolved by the 80/20 rule of
notebook 09 and with `insertions` and `deletions` taken from the diff. `churn` is their sum, the
number of lines a commit touched in either direction.

Expect 44,286 rows and 14 columns.

#%% code
commits = pd.read_csv("../data/sample/commits_with_churn.csv", parse_dates=["commit_date"])

print(commits.shape)
print(commits.groupby("category")["project"].nunique().to_string())
print("core commits:", f"{commits['is_core'].mean():.1%}", "of", len(commits))

#%% md
Twenty-one projects, nine conventional and twelve social-good, and 75.4 percent of commits come
from contributors classified as core.

## What one point on the curve means

The core development ratio for a period is the share of that period's code churn written by core
contributors:

core development ratio = (churn from core commits) / (churn from all commits)

The ratio is bounded between 0 and 1 and records who did the work, not how much of it there was.

Project lifespans here run from 1,325 to 5,174 days, so a fixed calendar grid would yield series
of very different lengths. Twenty equal windows over each project's own lifespan give every
project twenty points covering its full history, point 0 early and point 19 late in that
project's own terms.

#%% code
def lifespan_windows(project_commits, n_windows=20):
    """Assign each commit to one of n_windows equal spans of the project's own lifespan."""
    edges = pd.date_range(project_commits["commit_date"].min(),
                          project_commits["commit_date"].max(), periods=n_windows + 1)
    return pd.cut(project_commits["commit_date"], bins=edges, labels=False,
                  include_lowest=True)


def core_ratio_series(project_commits, n_windows=20):
    """One curve per project, on the project's own timeline rather than the calendar."""
    window = lifespan_windows(project_commits, n_windows)
    total = project_commits.groupby(window)["churn"].sum().reindex(range(n_windows))
    core = (project_commits[project_commits["is_core"]]
            .groupby(window)["churn"].sum().reindex(range(n_windows)).fillna(0))
    return (core / total).values


def window_commit_counts(project_commits, n_windows=20):
    """Commits per window, which separates an empty window from one of zero-churn commits."""
    window = lifespan_windows(project_commits, n_windows)
    return window.value_counts().reindex(range(n_windows)).fillna(0).astype(int).values

#%% md
Consider one project first. `square_okhttp` is the largest conventional project in the sample by
commit count.

Expect twenty values, beginning near 1.00 and ending near 0.02.

#%% code
okhttp = commits[commits["project"] == "square_okhttp"]
okhttp_curve = core_ratio_series(okhttp)

print(f"{len(okhttp)} commits over {(okhttp['commit_date'].max() - okhttp['commit_date'].min()).days} days")
print(np.round(okhttp_curve, 2))

#%% md
The curve opens at 1.00, so every line that changed in the first window came from a core
contributor, and closes at 0.02. The core share on this project collapses over its lifetime.

A second hazard follows from the definition rather than from this project. The ratio comes out
`NaN` whenever the denominator carries no information, and two separate conditions produce that.
A window in which no commit landed forms no group, so `.reindex` inserts `NaN` for its total and
the division propagates the `NaN`. A window whose commits all touched zero lines does form a
group, its total is 0.0, and the division is then zero by zero, which is `NaN` as well. The second
condition is not exotic: a merge commit is recorded with `insertions` and `deletions` of 0, and
10,383 of the 44,286 rows in this file have a churn of 0.

The two conditions are indistinguishable in the ratio itself, so the cell below counts them
separately from the per-window commit counts.

Expect 21 curves of 20 points each, with 9 of the 420 cells missing.

#%% code
curves = {name: core_ratio_series(group) for name, group in commits.groupby("project")}
series_table = pd.DataFrame(curves).T
counts_table = pd.DataFrame({name: window_commit_counts(group)
                             for name, group in commits.groupby("project")}).T
categories = commits.groupby("project")["category"].first()

missing = series_table.isna()
print("series table:", series_table.shape, " missing cells:", int(missing.sum().sum()))
print("  windows holding no commits at all: ", int((missing & (counts_table == 0)).sum().sum()))
print("  windows whose commits all have churn 0:", int((missing & (counts_table > 0)).sum().sum()),
      "holding", int(counts_table[missing & (counts_table > 0)].sum().sum()), "commits")
filled = series_table.interpolate(axis=1, limit_direction="both")
print("after interpolating across the gaps:", int(filled.isna().sum().sum()), "missing")

#%% md
Seven windows of 420, spread over four projects, contain no commits. The remaining two missing
cells are windows 14 and 19 of `openoakland_openbudgetoakland`, which hold 10 and 7 commits
respectively. Every one of those 17 is a merge commit by the same contributor, recorded with zero
insertions and zero deletions, so the window has a total churn of 0.0 and the ratio is zero
divided by zero. Those two periods were not silent; the work in them is invisible to a measure
built on churn.

Interpolation across a gap asserts that the core share during a silent window lay between the
shares on either side, which is an inference about a period in which nothing was measured.
Dropping the affected projects would cost four of twenty-one; filling with zero would assert that
casual contributors wrote all of nothing. The interpolation is defensible and remains a decision
that must be stated.

The zero-churn pair takes a weaker treatment still. Window 19 is the last window of that project's
lifespan, so it is carried forward from window 18 rather than interpolated between two
measurements. The default interpolation direction already does that; `limit_direction="both"`
alters only a gap at the start of a series, and no project here has one. Window 18 is itself 0.0,
so both filled cells land at 0.0 and no plotted value moves; the construction carries the weakness
whether or not this dataset exposes it.

The cell below draws all 21 curves, coloured by ecosystem.

#%% code
fig_real, ax_real = plt.subplots(figsize=(9, 5))
for project, row in filled.iterrows():
    ax_real.plot(range(20), row.values, color=OSS4SG if categories[project] == "OSS4SG" else OSS,
                 alpha=0.55, linewidth=1.4)
ax_real.plot([], [], color=OSS4SG, label="OSS4SG (12 projects)")
ax_real.plot([], [], color=OSS, label="Conventional OSS (9 projects)")
ax_real.set_xlim(0, 19)
ax_real.set_ylim(0, 1)
finish(ax_real, title="Core development ratio over each project's own lifespan (21 real projects)",
       xlabel="Lifespan window (0 = earliest 5 percent of the project's life, 19 = latest)",
       ylabel="Share of code churn written by core contributors", legend=True)
savefig(fig_real, "../figures/13-real-core-ratio-series.png")

#%% md
The twenty-one curves show no grouping by colour. Some fall, some rise, and several swing between
0 and 1 from one window to the next.

Measuring whether two falling curves fall in the same way calls for a distance between series. The
direct construction subtracts them point by point and sums the squares, which is Euclidean
distance.

## Predicted behaviour under a time shift

The next cell copies one curve and shifts the copy later by a fifth of its period, changing the
timing and not the shape. Predict two outcomes first: whether Euclidean distance, which compares
index against index, reports the curves as similar or as different, and whether a method permitted
to match index 3 of one curve against index 8 of the other reports the same.

#%% code
grid = np.linspace(0, 2 * np.pi, 60)
wave = np.sin(grid)
shifted = np.sin(grid - 2 * np.pi / 5)

euclidean = np.sqrt(((wave - shifted) ** 2).sum())
print(f"Euclidean distance between a curve and a shifted copy of itself: {euclidean:.4f}")
print(f"Euclidean distance between the curve and itself:                 {np.sqrt(((wave - wave) ** 2).sum()):.4f}")

#%% md
6.4554 between two curves of identical shape. Euclidean distance cannot express a delayed peak;
it compares index against index, so a shift in time registers as a difference in value at every
index.

Dynamic time warping searches over alignments instead. Sakoe and Chiba's 1978 dynamic programming
formulation [2] fills a cost matrix with the recurrence

D(i, j) = d(x_i, y_j) + min(D(i-1, j), D(i, j-1), D(i-1, j-1))

and reads the total from the far corner. The path obeys two constraints, both stated in tslearn's
user guide [4]. Boundary: it starts at (0, 0) and ends at (n-1, m-1), so both series are aligned
end to end. Monotonicity and continuity: each step advances each index by zero or one and never
moves backward, so the path can stretch a region but cannot skip one or rewind.

`dtw_path` returns both the alignment and its cost. Expect 2.8825 against the Euclidean 6.4554,
and an alignment of 72 pairs for two series of 60 points, because a warping path visits more cells
than the diagonal.

The second cell below draws both alignments, the left panel pairing index i with index i and the
right panel pairing what `dtw_path` returned.

#%% code
path, dtw_distance = dtw_path(wave, shifted)

print(f"DTW distance:      {dtw_distance:.4f}")
print(f"Euclidean distance: {euclidean:.4f}")
print(f"alignment length:   {len(path)} pairs for two series of 60 points each")

#%% code
fig_align, axes_align = plt.subplots(1, 2, figsize=(12, 4.5))
offset = 2.6
pairings = [(list(zip(range(60), range(60))), f"Euclidean pairing, distance {euclidean:.2f}"),
            (path, f"DTW warping path, distance {dtw_distance:.2f}")]

for ax, (pairs, title) in zip(axes_align, pairings):
    for i, j in pairs:
        ax.plot([i, j], [wave[i] + offset, shifted[j]], color=MUTED, linewidth=0.5, alpha=0.6)
    ax.plot(range(60), wave + offset, color=OSS4SG, linewidth=2.2)
    ax.plot(range(60), shifted, color=OSS, linewidth=2.2)
    ax.set_xlim(0, 59)
    finish(ax, title=title, xlabel="Index along the series",
           ylabel="Value (upper curve offset by 2.6)")
fig_align.tight_layout()
savefig(fig_align, "../figures/13-dtw-alignment.png")

#%% md
2.8825 against 6.4554. The same two curves at less than half the distance, because DTW may match
a point near the start of one curve to a point slightly further along the other.

In the left panel every segment is vertical and long, because index i of the green curve sits at a
different height from index i of the indigo curve throughout. In the right panel the segments lean
and shorten.

The flexibility carries a specific cost. From tslearn's DTW user guide [4]:

> "mathematically speaking, DTW is not a valid distance since it does not satisfy the
> triangular inequality"

A metric guarantees that d(a, c) never exceeds d(a, b) + d(b, c). DTW does not. Expect a small
number of violations among the 3,000 random triples below, neither zero nor a majority.

#%% code
generator = np.random.default_rng(0)
violations = 0
for _ in range(3000):
    x, y, z = (generator.normal(size=6) for _ in range(3))
    if dtw(x, z) > dtw(x, y) + dtw(y, z) + 1e-12:
        violations += 1

print(f"triangle inequality violated in {violations} of 3000 random triples of length 6")

#%% md
Four violations. Rare is not never: any algorithm whose correctness rests on the triangle
inequality, such as certain nearest-neighbour pruning schemes, cannot be applied to raw DTW
distances without checking that assumption.

## Soft-DTW

The DTW cost is a minimum over a set of alignment paths, and such a minimum is non-differentiable
wherever the winning path changes, which makes it a poor objective for the centroid computation
clustering requires.

Cuturi and Blondel replace the hard minimum with a soft one [3]:

min_gamma(a_1 ... a_n) = -gamma * log(sum_i exp(-a_i / gamma))

Their statement about the parameter: "The original DTW score is recovered by setting gamma to 0."
Above zero, the soft minimum sums over every alignment weighted by its cost rather than selecting
the cheapest, which makes the result differentiable everywhere and usable as a barycentre
objective.

The lab's clustering code passes `gamma=1.0`. The cell below evaluates that value and a small one
on a curve against itself and against its shifted copy.

#%% code
for gamma in (0.01, 1.0):
    same = soft_dtw(wave, wave, gamma=gamma)
    shifted_cost = soft_dtw(wave, shifted, gamma=gamma)
    print(f"gamma={gamma:<5} curve against itself {same:>9.3f}   against its shifted copy {shifted_cost:>9.3f}")

print(f"\nfor reference, the hard DTW cost squared: {dtw_distance ** 2:.3f}")

#%% md
Both values are negative at gamma = 1.0, and one of them is the distance from a curve to itself.
A distance is zero there and never negative, so soft-DTW at this gamma is not a distance but a
smoothed objective minimised near the right place; tslearn's `silhouette_score` normalises it for
that reason [7].

The soft minimum runs over every alignment path between two series of 60 points, so the
`log(sum(exp(...)))` term carries a large contribution from the path count alone, and at
gamma = 1.0 that contribution dominates the differences between the paths' costs. Reducing gamma
to 0.01 scales it down, from -98.363 to -0.590 on the curve-against-itself case; the shifted-copy
value lands at 7.798, near the squared hard DTW cost of 8.309, which is the limit soft-DTW
approaches as gamma approaches zero.

### Exercise 1

Shift the wave by a tenth of a period rather than a fifth, and confirm that DTW remains below
Euclidean.

#%% code
tenth_shift = np.sin(grid - 2 * np.pi / 10)

your_euclidean = np.sqrt(((wave - tenth_shift) ** 2).sum())
your_dtw = dtw(wave, tenth_shift)

print(f"Euclidean {your_euclidean:.4f}   DTW {your_dtw:.4f}")
check(
    your_dtw < your_euclidean,
    "DTW did not come out smaller. The usual cause is that the copy was never shifted at "
    "all: if tenth_shift equals wave exactly, both distances are 0.0 and 0.0 is not less "
    "than 0.0. Print tenth_shift[:3] beside wave[:3] and confirm they differ. The other "
    "cause is comparing dtw to the squared Euclidean sum rather than its square root.",
)

#%% md
<details><summary>Solution</summary>

```python
your_euclidean = np.sqrt(((wave - tenth_shift) ** 2).sum())
your_dtw = dtw(wave, tenth_shift)
```

3.4079 against 1.3162. Halving the shift approximately halves the Euclidean distance, from 6.4554
to 3.4079, and DTW remains well below it at both shifts, because DTW is charged only for the
difference in shape while Euclidean distance is charged for the timing as well.

</details>

## Stage two, on synthetic data

Every quantity to the end of this section is generated rather than measured. Twenty-one projects
divided four ways give five projects per cluster, too few for a centroid to carry meaning, so the
algorithm is demonstrated on curves whose true group is known in advance: forty curves of 60
points under seed 42, ten of each of the four shapes the paper names, flat and low, rising, flat
and high, and falling.

#%% code
SYNTHETIC_LENGTH, SYNTHETIC_PER_SHAPE = 60, 10
SYNTHETIC_SHAPES = {
    "Low Core Activity": lambda t: 0.10 + 0.00 * t,
    "Increasing Core Activity": lambda t: 0.15 + 0.70 * t,
    "High Constant Core": lambda t: 0.85 + 0.00 * t,
    "Declining Core Activity": lambda t: 0.85 - 0.70 * t,
}

def make_synthetic(seed=42):
    rng = np.random.default_rng(seed)
    t = np.linspace(0, 1, SYNTHETIC_LENGTH)
    curves, labels = [], []
    for name, shape in SYNTHETIC_SHAPES.items():
        for _ in range(SYNTHETIC_PER_SHAPE):
            noisy = shape(t) + rng.normal(0, 0.04, SYNTHETIC_LENGTH) + rng.normal(0, 0.03)
            curves.append(np.clip(noisy, 0, 1))
            labels.append(name)
    return np.array(curves)[:, :, None], np.array(labels)

synthetic_X, synthetic_planted = make_synthetic()
print("SYNTHETIC data, not measured:", synthetic_X.shape)

#%% md
The shape `(40, 60, 1)` follows tslearn's convention: forty series, sixty timesteps, one variable
per timestep.

Every series in a k-means run must have the same length, and real projects yield different numbers
of points. `TimeSeriesResampler` interpolates each series onto a common grid [6]; its documented
example stretches three points to five, `[[0, 3, 6]]` becoming `[0, 1.5, 3, 4.5, 6]`. The lab's
script resamples to length 100.

The second cell below draws the synthetic set, one colour per planted shape.

#%% code
print("resampler on the documented example:", TimeSeriesResampler(sz=5).fit_transform([[0, 3, 6]]).ravel())

real_resampled = TimeSeriesResampler(sz=100).fit_transform(filled.values[:, :, None])
print("the 21 real curves, 20 points each, resampled to 100:", real_resampled.shape)

#%% code
fig_syn, ax_syn = plt.subplots(figsize=(9, 5))
for curve, label in zip(synthetic_X[:, :, 0], synthetic_planted):
    ax_syn.plot(range(SYNTHETIC_LENGTH), curve, color=CLUSTER_COLORS[label], alpha=0.6, linewidth=1.2)
for label, colour in CLUSTER_COLORS.items():
    ax_syn.plot([], [], color=colour, label=label)
ax_syn.set_xlim(0, SYNTHETIC_LENGTH - 1)
ax_syn.set_ylim(0, 1)
finish(ax_syn, title="SYNTHETIC curves, 40 generated series with known groups, seed 42",
       xlabel="Timestep", ylabel="Core development ratio (synthetic)", legend=True)
savefig(fig_syn, "../figures/13-synthetic-curves.png")

#%% md
Four bands of ten curves each, separable by inspection. A clustering that cannot recover these
groups will not recover anything subtler.

The parameters below come from the lab's `experiment_temporal_clustering.py` as spec 13 records it:
`metric="softdtw"`, `gamma=1.0`, `max_iter=50`, `random_state=42`, `n_init=4`. Two merit comment.
The script's own default is `--n-clusters 2` while the paper reports four, so the published run
was not the script's default run. And `random_state` alone does not make a fit reproducible;
tslearn ties it to centroid initialisation only, so `n_init`, `max_iter` and `init` must be
reported alongside it [5].

### A hyphen in the metric name

```
ValueError: Incorrect metric: soft-dtw (should be one of 'dtw', 'softdtw', 'euclidean')
```

The paper and the wider literature write Soft-DTW with a hyphen; tslearn's parameter value is
`"softdtw"`.

### gamma passed to the constructor

```
TypeError: TimeSeriesKMeans.__init__() got an unexpected keyword argument 'gamma'
```

`gamma` belongs inside `metric_params`, the dict tslearn forwards to the chosen metric:
`metric_params={"gamma": 1.0}` [5].

This cell takes about four seconds.

#%% code
start = time.time()
synthetic_km = TimeSeriesKMeans(n_clusters=4, metric="softdtw", metric_params={"gamma": 1.0},
                                max_iter=50, random_state=42, n_init=4)
synthetic_labels = synthetic_km.fit_predict(synthetic_X)
print(f"SYNTHETIC fit in {time.time() - start:.1f}s")

print(pd.crosstab(pd.Series(synthetic_planted, name="planted shape (synthetic)"),
                  pd.Series(synthetic_labels, name="cluster")).to_string())

#%% md
Declining lands cleanly in one cluster. Increasing and Low Core Activity land in the *same*
cluster, all twenty of them. High Constant Core splits eight against two across two clusters.

Given four groups that separate by inspection, the algorithm merged two and split a third. The
cause is gamma: at gamma = 1.0 the soft minimum is dominated by the path-count term the previous
section measured, so the objective barely distinguishes one alignment from another.

The next cell repeats the fit with gamma = 0.01 and nothing else changed. It takes about fourteen
seconds, longer because a sharper objective requires more iterations to settle.

#%% code
start = time.time()
synthetic_sharp_km = TimeSeriesKMeans(n_clusters=4, metric="softdtw", metric_params={"gamma": 0.01},
                            max_iter=50, random_state=42, n_init=4)
synthetic_sharp_labels = synthetic_sharp_km.fit_predict(synthetic_X)
print(f"SYNTHETIC fit in {time.time() - start:.1f}s")

print(pd.crosstab(pd.Series(synthetic_planted, name="planted shape (synthetic)"),
                  pd.Series(synthetic_sharp_labels, name="cluster")).to_string())

#%% md
Ten, ten, ten, ten: one shape per cluster and no leakage, from the same data, the same seed and
the same number of clusters, with one parameter moved by two orders of magnitude.

Gamma is not a cosmetic setting. On data bounded in [0, 1], where the squared differences a path
accumulates are small, gamma = 1.0 is large relative to the quantity it smooths. Whether the lab's
published run suffered the same blurring cannot be determined here, because the series it ran on
are not in this repository. The value requires justification rather than inheritance.

tslearn's `TimeSeriesScalerMinMax` deserves the same scrutiny. It defaults to
`per_timeseries=True`, scaling each series by its own minimum and maximum [8], which is correct
when clusters are defined by shape. It is the wrong choice here, and two flat lines demonstrate
why.

#%% code
shape = (1, SYNTHETIC_LENGTH, 1)
synthetic_flat_low = np.full(shape, 0.05) + np.random.default_rng(1).normal(0, 0.01, shape)
synthetic_flat_high = np.full(shape, 0.85) + np.random.default_rng(2).normal(0, 0.01, shape)

synthetic_scaled = TimeSeriesScalerMinMax().fit_transform(
    np.vstack([synthetic_flat_low, synthetic_flat_high]))
print(f"before scaling: means {synthetic_flat_low.mean():.2f} and {synthetic_flat_high.mean():.2f}")
print(f"after scaling:  means {synthetic_scaled[0].mean():.2f} and {synthetic_scaled[1].mean():.2f}, "
      f"ranges {np.ptp(synthetic_scaled[0]):.2f} and {np.ptp(synthetic_scaled[1]):.2f}")

#%% md
A project flat at 0.05 and a project flat at 0.85 emerge from per-series min-max scaling as two
indistinguishable bands of noise stretched across the full range. Low Core Activity and High
Constant Core are that pair, so the library's default would erase the distinction the clustering
exists to find. A ratio already bounded in [0, 1] needs no rescaling, and rescaling destroys the
level information that separates two of the four published patterns.

## How many clusters

k-means takes k as an input and does not discover it. Two aids exist, measuring different
quantities.

Inertia is "the sum of squared distances of samples to their closest cluster center" [11]. It
falls as k grows and reaches zero when k equals the number of points, so it cannot be minimised;
the elbow method plots it and selects the bend by inspection. Schubert's 2022 note states that the
elbow method "severely lacks theoretic support" and recommends abandoning it as a decision
criterion [10].

The silhouette score compares, for each point, its mean distance to its own cluster against its
mean distance to the nearest other cluster, and averages over all points [9]. It ranges from -1
to 1.

### Predicted agreement with the paper

The paper reports a silhouette of 0.404 at k = 4 [1], and the shipped `elbow_scores.csv` records a
silhouette at k = 4 as well. Predict whether the two numbers agree before the file is opened. Two
sweeps on the synthetic data run first, to establish a comparison.

#%% code
synthetic_euclidean_sweep = []
for k in range(2, 11):
    model = TimeSeriesKMeans(n_clusters=k, metric="euclidean", max_iter=50,
                             random_state=42, n_init=4)
    labels = model.fit_predict(synthetic_X)
    synthetic_euclidean_sweep.append((k, model.inertia_, silhouette_score(synthetic_X, labels,
                                                                metric="euclidean")))

synthetic_euclidean_sweep = pd.DataFrame(synthetic_euclidean_sweep, columns=["k", "inertia", "silhouette"])
print("SYNTHETIC, Euclidean metric")
print(synthetic_euclidean_sweep.round(4).to_string(index=False))

#%% md
The Euclidean sweep behaves as expected on data with four planted groups. Inertia falls 2.57,
1.32, 0.13 and then flattens, placing the bend at k = 4. The silhouette peaks at 0.8335, also at
k = 4.

The next cell repeats the sweep under the metric the paper used and takes about thirty seconds. It
stops at 7 rather than 10, and its final two lines fit k = 8 separately to show the reason. Expect
an inertia of `inf` there.

#%% code
synthetic_softdtw_sweep = []
for k in range(2, 8):
    model = TimeSeriesKMeans(n_clusters=k, metric="softdtw", metric_params={"gamma": 1.0},
                             max_iter=50, random_state=42, n_init=4)
    labels = model.fit_predict(synthetic_X)
    synthetic_softdtw_sweep.append((k, model.inertia_, silhouette_score(synthetic_X, labels,
                                                              metric="softdtw",
                                                              metric_params={"gamma": 1.0})))

synthetic_softdtw_sweep = pd.DataFrame(synthetic_softdtw_sweep, columns=["k", "inertia", "silhouette"])
print("SYNTHETIC, Soft-DTW metric, gamma 1.0")
print(synthetic_softdtw_sweep.round(4).to_string(index=False))

synthetic_overflow = TimeSeriesKMeans(n_clusters=8, metric="softdtw", metric_params={"gamma": 1.0},
                                      max_iter=50, random_state=42, n_init=4).fit(synthetic_X)
print(f"\nSYNTHETIC, k = 8 inertia: {synthetic_overflow.inertia_}")

#%% code
fig_k, axes_k = plt.subplots(1, 2, figsize=(11, 4))
axes_k[0].plot(synthetic_euclidean_sweep["k"], synthetic_euclidean_sweep["inertia"], marker="o", color=OSS)
finish(axes_k[0], title="SYNTHETIC, Euclidean inertia (an elbow at k = 4)",
       xlabel="Number of clusters k", ylabel="Inertia")
axes_k[1].plot(synthetic_euclidean_sweep["k"], synthetic_euclidean_sweep["silhouette"], marker="o",
               color=OSS, label="Euclidean")
axes_k[1].plot(synthetic_softdtw_sweep["k"], synthetic_softdtw_sweep["silhouette"], marker="s",
               color=CORE, label="Soft-DTW, gamma 1.0")
finish(axes_k[1], title="SYNTHETIC, silhouette by metric", xlabel="Number of clusters k",
       ylabel="Mean silhouette score", legend=True)
for ax in axes_k:
    ax.set_ylim(0, None)
fig_k.tight_layout()
savefig(fig_k, "../figures/13-synthetic-k-selection.png")

#%% md
The soft-DTW inertia rises with k: 9441.49 at k = 2 against 10222.97 at k = 6. It decreases
exactly once, from 10222.9665 at k = 6 to 10222.5939 at k = 7, and a drop of 0.3726 on a value
above ten thousand is not a bend. The column is a sum of soft-DTW values rather than of squared
distances, and soft-DTW values can be negative and are not distances, so an elbow plot of it has
no bend to locate and no interpretation if one were located. At k = 8 the fit returns `inf`, which
is where the sweep ends. The Euclidean inertia in the left panel has the shape an elbow plot is
expected to have.

The soft-DTW silhouette peaks at k = 6, at 0.7737 against 0.5514 at the k = 4 the data was built
with. Research pack 13 documents a silhouette failure mode running in the opposite direction:
adding clusters shrinks each point's distance to its nearest neighbouring cluster, which lowers
the average and moves the maximum toward a coarse partition such as k = 2 [12]. `elbow_scores.csv`
exhibits that documented direction, with its own maximum at k = 2. Both excursions come from the
same underlying looseness, and the conclusion holds either way: a silhouette maximum does not
determine the number of clusters.

## Stage three, the published clustering

Every quantity below is read from the shipped files; the single synthetic value that reappears is
labelled at the point of use.

`elbow_scores.csv` ships in `colab_derived/` and holds the sweep behind Figure 6 of the paper.
Expect nine rows, k from 2 to 10, with `inertia` and `silhouette` columns.

#%% code
elbow = pd.read_csv("../data/sample/colab_derived/elbow_scores.csv")

print(elbow.to_string(index=False))
print(f"\nmaximum silhouette {elbow['silhouette'].max()} at k = {int(elbow.loc[elbow['silhouette'].idxmax(), 'k'])}")

#%% md
The silhouette at k = 4 is 0.2637. The paper states 0.404 [1]. No rounding connects them.

The maximum in this file is 0.4312, at k = 2, near enough to 0.404 to invite the identification
and far enough to refute it. The file's own maximum falls at the k the paper did not choose.

A second indication becomes readable given the synthetic sweeps. This file's inertia falls
monotonically from 1933.88 to 1275.89, where the Soft-DTW sweep produced a column that rose with k
and the Euclidean sweep produced one that fell and flattened. `elbow_scores.csv` has the Euclidean
shape, which points at the k selection having been made under plain Euclidean k-means rather than
under the Soft-DTW clustering the paper describes. That is an inference from the shape of one
column rather than a proof, and it is the strongest statement the file supports.

The next cell prints three silhouettes side by side. None is asserted against 0.404, because the
series the published sweep ran on are not in this repository. The cell after that opens
`cluster_centroids.csv`, the average shape of each published cluster. Expect 340 rows, four
clusters of 85 time points each.

#%% code
compare_to_paper("silhouette at k = 4", float(elbow.loc[elbow["k"] == 4, "silhouette"].iloc[0]),
                 0.404, tol=0.01)
print(f"shipped file's own maximum:      {elbow['silhouette'].max()} at k = "
      f"{int(elbow.loc[elbow['silhouette'].idxmax(), 'k'])}")
stage_two_k4 = synthetic_softdtw_sweep.loc[synthetic_softdtw_sweep["k"] == 4, "silhouette"]
print(f"this notebook's Soft-DTW k = 4:  {stage_two_k4.iloc[0]:.4f} (SYNTHETIC data)")
print("inertia monotonically decreasing?", bool((elbow['inertia'].diff().dropna() < 0).all()))

#%% code
centroids = pd.read_csv("../data/sample/colab_derived/cluster_centroids.csv")
centroid_grid = centroids.pivot(index="time_index", columns="cluster", values="centroid_value")

print(centroids.shape, " clusters:", sorted(centroids["cluster"].unique()),
      " points per cluster:", len(centroid_grid))

#%% md
Eighty-five points, not the 100 the lab's resampling step produces. Whichever procedure wrote this
file did not pass through the resample-to-100 path spec 13 records from the script. The
discrepancy is recorded and not resolved here.

A cluster ID is an arbitrary integer assigned in whatever order k-means initialisation happens to
land, so the names in Table 4 must be derived from the shapes. The cell below computes the
first-third mean, the last-third mean and the slope of each centroid.

#%% code
shape_stats = pd.DataFrame({
    "level": centroid_grid.mean(),
    "first third": centroid_grid.iloc[:28].mean(),
    "last third": centroid_grid.iloc[-28:].mean(),
    "slope": [np.polyfit(centroid_grid.index, centroid_grid[c], 1)[0] for c in centroid_grid],
}).round(4)

print(shape_stats.to_string())

#%% md
Cluster 2 sits flat at a level of 0.048, which is Low Core Activity. Cluster 3 sits flat at 0.812,
which is High Constant Core. Cluster 1 climbs from 0.339 to 0.795, which is Increasing. Cluster 0
falls from 0.744 to 0.416, which is Declining.

`cluster_distribution.csv` disagrees with those assignments. Under the mapping that makes that
file reproduce Table 4, cluster 0 is Low Core Activity, cluster 2 is High Constant Core and
cluster 3 is Declining, which is also how the paper's prose names them: "High Constant Core
(Cluster 2)" at `paper.txt:723-724` and "Declining Core Activity pattern (Cluster 3)" at
`paper.txt:731-732`.

Only cluster 1, Increasing, carries the same meaning in both files. Two shipped artefacts of one
clustering run use different numbering, and a join on the ID column would produce three wrong rows
of four. The next cell names clusters by their shapes instead.

## Table 4

The cell after the figure opens `cluster_distribution.csv`, which holds project counts rather than
percentages, disaggregated by stage. Twelve rows: three stages by four clusters, with an OSS
column and an OSS4SG column.

The late stage covers 12 conventional projects and 20 social-good ones, which is why the late
column moves in steps of 8.3 and 5.0 percentage points.

#%% code
shape_names = {2: "Low Core Activity", 1: "Increasing Core Activity",
               3: "High Constant Core", 0: "Declining Core Activity"}

fig_c, ax_c = plt.subplots(figsize=(9, 5))
for cluster_id, name in shape_names.items():
    ax_c.plot(centroid_grid.index, centroid_grid[cluster_id], color=CLUSTER_COLORS[name],
              label=f"{name} (centroids file ID {cluster_id})")
ax_c.set_xlim(0, 84)
ax_c.set_ylim(0, 1)
finish(ax_c, title="The four published centroids, named by their shape",
       xlabel="Resampled time index (0 = project start, 84 = project end)",
       ylabel="Core development ratio")
ax_c.legend(loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=2)  # four traces fill the panel
savefig(fig_c, "../figures/13-published-centroids.png")

#%% code
distribution = pd.read_csv("../data/sample/colab_derived/cluster_distribution.csv")
table4_names = {0: "Low Core Activity", 1: "Increasing Core Activity",
                2: "High Constant Core", 3: "Declining Core Activity"}

percentages = distribution.copy()
for column in ("OSS", "OSS4SG"):
    percentages[column] = (100 * distribution.groupby("stage")[column]
                           .transform(lambda counts: counts / counts.sum()))
percentages["cluster"] = percentages["cluster"].map(table4_names)

table4 = percentages.pivot(index="cluster", columns="stage", values=["OSS", "OSS4SG"])
print(table4.reindex(list(table4_names.values()))[[("OSS", "early"), ("OSS4SG", "early"),
      ("OSS", "middle"), ("OSS4SG", "middle"),
      ("OSS", "late"), ("OSS4SG", "late")]].round(1).to_string())

#%% md
Compare the late columns against Table 4 as printed: High Constant Core 25 percent for OSS and 55
percent for OSS4SG, Declining 50 percent and 0 percent. All four are exact, and they carry the
paper's headline RQ2 claim.

The remainder of the table is close rather than exact. The cell below rounds every cell to a whole
percent and counts those that differ from the printed table.

#%% code
printed = {("early", "OSS"): [26, 18, 33, 23], ("early", "OSS4SG"): [10, 18, 45, 27],
           ("middle", "OSS"): [34, 6, 41, 19], ("middle", "OSS4SG"): [27, 11, 37, 25],
           ("late", "OSS"): [17, 8, 25, 50], ("late", "OSS4SG"): [20, 25, 55, 0]}

differences = []
for (stage, group), published_column in printed.items():
    rows = percentages[percentages["stage"] == stage].sort_values("cluster", key=lambda s: s.map(
        {v: k for k, v in table4_names.items()}))
    for name, computed, paper_value in zip(rows["cluster"], rows[group], published_column):
        if round(computed) != paper_value:
            differences.append((stage, group, name, round(computed, 1), paper_value))

print(f"{len(differences)} of 24 cells differ from the printed table:")
for row in differences:
    print("  ", row)

#%% md
Four of twenty-four, each off by a single point.

Two of the four merit naming, because the paper's own prose agrees with the data against the
paper's own table. The prose at `paper.txt:736-737` states "27% of OSS projects instead remain in
Low Core Activity (Cluster 0), double the 11% in OSS4SG". The counts give 14 of 52 and 10 of 94,
which are 26.9 and 10.6 percent, rounding to the 27 and 11 the prose states. Table 4 prints 26
and 10.

Each of the table's six columns sums to 100, and two of the four one-point differences are what
produces that total. Rounded from the counts, the early OSS4SG column sums to 101.

### Exercise 2

Recover the two late-stage High Constant Core percentages from the counts. Each share is asserted
on its own, so reading the two ecosystem columns the wrong way round fails the check rather than
passing on a total that happens to match.

#%% code
late = distribution[(distribution["stage"] == "late") & (distribution["cluster"] == 2)]
late_all = distribution[distribution["stage"] == "late"]

oss_share = 100 * late["OSS"].sum() / late_all["OSS"].sum()
oss4sg_share = 100 * late["OSS4SG"].sum() / late_all["OSS4SG"].sum()

print(f"High Constant Core, late stage: OSS {oss_share:.1f}%   OSS4SG {oss4sg_share:.1f}%")
close_to(
    oss_share, 25.0, 0.05,
    "The conventional share should be 25.0, from 3 of the 12 conventional projects in the "
    "late stage. The denominator is the late-stage column total, not the total across all "
    "three stages, which is 96 and gives 3.1. A value of 55.0 here means the two columns "
    "were read the wrong way round.",
)
close_to(
    oss4sg_share, 55.0, 0.05,
    "The social-good share should be 55.0, from 11 of the 20 social-good projects in the "
    "late stage. The denominator is the late-stage column total, not the total across all "
    "three stages, which is 166 and gives 6.6. A value of 25.0 here means the two columns "
    "were read the wrong way round.",
)

#%% md
<details><summary>Solution</summary>

```python
oss_share = 100 * late["OSS"].sum() / late_all["OSS"].sum()
oss4sg_share = 100 * late["OSS4SG"].sum() / late_all["OSS4SG"].sum()
```

3 of 12 and 11 of 20. The denominators are small: one project moving between clusters shifts the
conventional figure by 8.3 points and the social-good figure by 5.0. The paper's late-stage
comparison rests on 32 projects in total.

</details>

## Figure 5 and the weekly series

`weekly_core_ratio.csv` holds the data behind Figure 5, captioned "Annual pattern of core
developer contribution ratio (code churn)". Fifty-three weeks per ecosystem, 106 rows, with core
churn, total churn and their ratio.

The paper's sentence about the figure, at `paper.txt:710-713`: "OSS4SG projects consistently
maintain a core code churn above 50% compared to conventional OSS, falling under 50% code churn
most of the year around."

The cell below counts the weeks.

#%% code
weekly = pd.read_csv("../data/sample/colab_derived/weekly_core_ratio.csv")

for ecosystem in ("OSS", "OSS4SG"):
    rows = weekly[weekly["category"] == ecosystem]
    above = int((rows["core_ratio"] > 0.5).sum())
    print(f"{ecosystem:<7} {above} of {len(rows)} weeks above 0.5 ({above / len(rows):.1%}), "
          f"mean ratio {rows['core_ratio'].mean():.4f}")

#%% md
The OSS4SG half of the claim holds: 48 of 53 weeks above 0.5, with a mean of 0.7062.

The conventional half does not. Conventional OSS is above 0.5 in 33 of 53 weeks, 62 percent of the
year, with a mean of 0.5585. The paper states that it falls under 50 percent for most of the year;
in this file it is above 50 percent for most of the year.

The next cell draws both series with the 0.5 line across them. The indigo line spends more of the
year above that line than below. Eight of its weeks sit below 0.35, the five deepest being weeks
44, 11, 12, 14 and 50, and troughs of that depth dominate a visual reading of the curve.

### Exercise 3

After the figure, count the conventional OSS weeks above 0.5 and assert the number.

#%% code
fig_w, ax_w = plt.subplots(figsize=(10, 4.5))
for ecosystem, colour in (("OSS4SG", OSS4SG), ("OSS", OSS)):
    rows = weekly[weekly["category"] == ecosystem].sort_values("week_of_year")
    ax_w.plot(rows["week_of_year"], rows["core_ratio"], color=colour, marker="o",
              markersize=3, label=ecosystem)
ax_w.axhline(0.5, color=MUTED, linestyle="--", linewidth=1.5)
ax_w.annotate("0.5", xy=(53.4, 0.5), color=MUTED, va="center", fontsize=9)
ax_w.set_xlim(0, 54)
ax_w.set_ylim(0, 1)
finish(ax_w, title="Weekly core share of code churn, with the 50 percent line",
       xlabel="Week of year", ylabel="Core share of code churn", legend=True)
savefig(fig_w, "../figures/13-weekly-core-ratio.png")

#%% code
conventional = weekly[weekly["category"] == "OSS"]
weeks_above = int((conventional["core_ratio"] > 0.5).sum())

check(
    weeks_above == 33,
    "The count should be 33 of 53. If you got 20 you counted the weeks below 0.5, which is "
    "the count the paper's sentence would predict. If you got 48 you filtered for OSS4SG. "
    "If you got 106 you did not filter by category at all. And when you do get 33: that "
    "number contradicts the sentence at paper.txt:710-713, and the contradiction is the "
    "answer to this exercise, not a bug in your filter.",
)

#%% md
<details><summary>Solution</summary>

```python
conventional = weekly[weekly["category"] == "OSS"]
weeks_above = int((conventional["core_ratio"] > 0.5).sum())
```

33 of 53. The published sentence describes the opposite of what its own data file contains.

Two explanations fit. The figure may have been drawn from a different aggregation than this file
records, in which case the shipped file is not the one behind Figure 5. Alternatively, the
sentence may describe the depth of the curve's troughs rather than its central tendency. Neither
can be settled from the shipped files, and both are recorded rather than adjudicated.

</details>

## Where this goes

Three numbers reproduced exactly and two did not. The late-stage Table 4 cells reproduced without
adjustment, and they are the cells the RQ2 summary box rests on. The silhouette and the Figure 5
sentence did not, and both gaps were printed beside the published values.

Notebook 14 assembles the replication into one script and one report, listing the four
disagreements this series has accumulated in one place.

## References

[1] M. Ouf, S. Noei, Z. Van Iterson, M. Guizani, and Y. Zou, "An Empirical Analysis of
Community and Coding Patterns in OSS4SG vs. Conventional OSS," 2026. ACM, New York, NY,
USA, 13 pages. Replication package: https://doi.org/10.5281/zenodo.16337983

[2] H. Sakoe and S. Chiba, "Dynamic Programming Algorithm Optimization for Spoken Word
Recognition," *IEEE Transactions on Acoustics, Speech, and Signal Processing*, vol. 26,
no. 1, pp. 43-49, 1978. https://doi.org/10.1109/TASSP.1978.1163055

[3] M. Cuturi and M. Blondel, "Soft-DTW: a Differentiable Loss Function for Time-Series,"
*Proceedings of the 34th International Conference on Machine Learning*, PMLR 70, 2017.
https://arxiv.org/abs/1703.01541

[4] tslearn developers, "Dynamic Time Warping," tslearn user guide. [Online]. Available:
https://tslearn.readthedocs.io/en/stable/user_guide/dtw.html

[5] tslearn developers, "tslearn.clustering.TimeSeriesKMeans." [Online]. Available:
https://tslearn.readthedocs.io/en/stable/gen_modules/clustering/tslearn.clustering.TimeSeriesKMeans.html

[6] tslearn developers, "tslearn.preprocessing.TimeSeriesResampler." [Online]. Available:
https://tslearn.readthedocs.io/en/stable/gen_modules/preprocessing/tslearn.preprocessing.TimeSeriesResampler.html

[7] tslearn developers, "tslearn.clustering.silhouette_score." [Online]. Available:
https://tslearn.readthedocs.io/en/stable/gen_modules/clustering/tslearn.clustering.silhouette_score.html

[8] tslearn developers, "tslearn.preprocessing.TimeSeriesScalerMinMax." [Online]. Available:
https://tslearn.readthedocs.io/en/stable/gen_modules/preprocessing/tslearn.preprocessing.TimeSeriesScalerMinMax.html

[9] P. J. Rousseeuw, "Silhouettes: a Graphical Aid to the Interpretation and Validation of
Cluster Analysis," *Journal of Computational and Applied Mathematics*, vol. 20, pp. 53-65,
1987. https://doi.org/10.1016/0377-0427(87)90125-7

[10] E. Schubert, "Stop using the elbow criterion for k-means and how to choose the number
of clusters instead," arXiv:2212.12189, 2022. https://arxiv.org/abs/2212.12189

[11] scikit-learn developers, "sklearn.cluster.KMeans." [Online]. Available:
https://scikit-learn.org/stable/modules/generated/sklearn.cluster.KMeans.html

[12] MSR Tutorials series, "Research Pack 13: Time-Series Clustering and Soft-DTW,"
`research/13-research.md`, sections 4, 5 and 6, 2026.
