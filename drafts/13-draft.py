#%% md
# 13. Time series and Soft-DTW

RQ2 asks whether core contributors carry a project's code changes steadily, or in a burst
that fades, or in a climb that builds. Answering it means turning each project's commit log
into one curve, then grouping projects whose curves have the same shape even when the shape
arrives at different times.

The page runs in three stages, and keeping them apart matters more here than anywhere else
in the series.

Stage one builds the machinery on 21 real projects out of `commits_with_churn.csv`: one
curve per project, from real commits with real churn. Stage two demonstrates the clustering
on a synthetic set with a fixed seed, shaped to look like the four published patterns.
Twenty-one projects cannot honestly be split into four groups, so nothing in stage two is a
finding about anything: every name it carries forward has `synthetic` in it, every figure it
draws is titled SYNTHETIC, and every table it prints sits under a SYNTHETIC line. Stage
three reads the lab's own published clustering off two CSV files and reproduces Table 4.

Not every published claim survives stage three, and the ones that do not get shown rather
than smoothed.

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
tslearn warns on import when `h5py` is missing. It is installed here, so the cell above
printed one line and nothing else. If you see a warning mentioning `h5py`, the environment
is incomplete and `pip install h5py` inside the `msr-tutorials` environment fixes it.

## The commit table

`commits_with_churn.csv` holds one row per commit, with the author's core status already
resolved by the 80/20 rule notebook 09 implements, and `insertions` and `deletions` from
the diff. `churn` is their sum: the number of lines a commit touched in either direction.

Expect 44,286 rows and 14 columns.

#%% code
commits = pd.read_csv("../data/sample/commits_with_churn.csv", parse_dates=["commit_date"])

print(commits.shape)
print(commits.groupby("category")["project"].nunique().to_string())
print("core commits:", f"{commits['is_core'].mean():.1%}", "of", len(commits))

#%% md
Twenty-one projects, nine conventional and twelve social-good, and 75.4 percent of commits
come from someone classified as core.

## What one point on the curve means

The core development ratio for a period is the share of that period's code churn written by
core contributors:

core development ratio = (churn from core commits) / (churn from all commits)

A value of 0.9 for one week means core contributors touched nine out of every ten lines
that changed that week. A value of 0.1 means casual contributors did almost all of it. It
is a share, so it lives between 0 and 1, and it says nothing about how much work happened,
only about who did it.

Projects here run from 1,325 to 5,174 days long, so a fixed calendar grid would give them
series of wildly different lengths. Splitting each project's own lifespan into twenty equal
windows instead gives every project twenty points covering its whole history, with point 0
meaning early and point 19 meaning late in that project's own terms.

#%% code
def core_ratio_series(project_commits, n_windows=20):
    """One curve per project, on the project's own timeline rather than the calendar."""
    edges = pd.date_range(project_commits["commit_date"].min(),
                          project_commits["commit_date"].max(), periods=n_windows + 1)
    window = pd.cut(project_commits["commit_date"], bins=edges, labels=False,
                    include_lowest=True)
    total = project_commits.groupby(window)["churn"].sum().reindex(range(n_windows))
    core = (project_commits[project_commits["is_core"]]
            .groupby(window)["churn"].sum().reindex(range(n_windows)).fillna(0))
    return (core / total).values

#%% md
Take one project first, small enough to read every number. `square_okhttp` is the largest
conventional project in the sample by commit count.

Expect twenty values, starting near 1.00 and ending near 0.02.

#%% code
okhttp = commits[commits["project"] == "square_okhttp"]
okhttp_curve = core_ratio_series(okhttp)

print(f"{len(okhttp)} commits over {(okhttp['commit_date'].max() - okhttp['commit_date'].min()).days} days")
print(np.round(okhttp_curve, 2))

#%% md
The curve opens at 1.00, meaning every line that changed in the first window came from a
core contributor, and closes at 0.02. On this project the core share collapses over its
lifetime.

One hazard is already visible in principle and not yet in this project: a window in which
no commit landed at all has zero total churn, and zero divided by zero is `NaN`. Building
all 21 curves at once shows how often that happens.

Expect 21 curves of 20 points each, with 9 of the 420 cells missing.

#%% code
curves = {name: core_ratio_series(group) for name, group in commits.groupby("project")}
series_table = pd.DataFrame(curves).T
categories = commits.groupby("project")["category"].first()

print("series table:", series_table.shape, " missing cells:", int(series_table.isna().sum().sum()))
filled = series_table.interpolate(axis=1, limit_direction="both")
print("after interpolating across the gaps:", int(filled.isna().sum().sum()), "missing")

#%% md
Nine windows out of 420, spread over four projects, had no commits in them.

Interpolating across a gap is a choice with consequences. It asserts that the core share
during a silent window was somewhere between the shares on either side, which is a guess
about a period in which nothing was measured. Dropping those projects instead would cost
four of twenty-one. Filling with zero would assert that casual contributors wrote all of
nothing, which is false in a different direction. The interpolation is defensible and it is
still a decision the reader deserves to see stated.

Now draw all 21, coloured by ecosystem.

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
Twenty-one curves and no obvious grouping by colour. Some fall, some rise, several swing
between 0 and 1 from one window to the next.

Look at any two curves that fall and ask how you would measure whether they fall the same
way. The obvious answer is to subtract them point by point and add up the squares, which is
Euclidean distance.

## Predict before you run

Take one curve and make an exact copy of it, then shift the copy later in time by a fifth
of its period. Nothing about the shape has changed. Only the timing has.

Predict two things. Will Euclidean distance, which compares index 0 against index 0 and
index 1 against index 1, call those two curves similar or different? Will a method allowed
to match index 3 of one curve against index 8 of the other?

Write both answers down, then read the number the next cell prints.

#%% code
grid = np.linspace(0, 2 * np.pi, 60)
wave = np.sin(grid)
shifted = np.sin(grid - 2 * np.pi / 5)

euclidean = np.sqrt(((wave - shifted) ** 2).sum())
print(f"Euclidean distance between a curve and a shifted copy of itself: {euclidean:.4f}")
print(f"Euclidean distance between the curve and itself:                 {np.sqrt(((wave - wave) ** 2).sum()):.4f}")

#%% md
6.4554 between two curves of identical shape. The obvious answer is wrong here. Euclidean
distance has no way to say "this peak happened, three steps later"; it can only compare
index against index, so a shift in time reads to it as a difference in value at every
single index.

Dynamic time warping searches instead over alignments. Sakoe and Chiba's 1978 dynamic
programming formulation [2] fills a cost matrix with the recurrence

D(i, j) = d(x_i, y_j) + min(D(i-1, j), D(i, j-1), D(i-1, j-1))

and reads the total off the far corner. The path through that matrix has to obey two
constraints, both stated in tslearn's own user guide [4]. Boundary: the path starts at
(0, 0) and ends at (n-1, m-1), so the full extent of both series is aligned end to end.
Monotonicity and continuity: each step advances each index by zero or one and never goes
backward, so the path can stretch a region but cannot skip one or rewind.

`dtw_path` returns both the alignment and its cost. Expect 2.8825 against the Euclidean
6.4554, and an alignment of 72 pairs for two series of 60 points, because a warping path
that stretches one series against the other visits more cells than the diagonal does.

The second cell draws both alignments. Its left panel connects index i to index i, which is
what Euclidean distance measures. Its right panel connects the pairs `dtw_path` returned.
The two curves are drawn offset vertically so the connecting segments are visible.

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
2.8825 against 6.4554. Same two curves, less than half the distance, because DTW is allowed
to match a point near the start of one curve to a point slightly further along the other.

On the left every segment is vertical and every segment is long, because index i of the
green curve sits at a different height from index i of the indigo one all the way across.
On the right the segments lean, bunching up where the warping path stretches one series
against the other, and they are short.

That flexibility costs something specific. Quoted from tslearn's DTW user guide [4]:

> "mathematically speaking, DTW is not a valid distance since it does not satisfy the
> triangular inequality"

A true metric guarantees that d(a, c) is never more than d(a, b) + d(b, c). DTW does not,
and you can find the failure by looking rather than by argument: generate random triples of
short series and count how many break it.

Expect a small number of violations out of 3,000 triples, not zero and not most of them.

#%% code
generator = np.random.default_rng(0)
violations = 0
for _ in range(3000):
    x, y, z = (generator.normal(size=6) for _ in range(3))
    if dtw(x, z) > dtw(x, y) + dtw(y, z) + 1e-12:
        violations += 1

print(f"triangle inequality violated in {violations} of 3000 random triples of length 6")

#%% md
Four. Rare, and rare is not never: any algorithm whose correctness rests on the triangle
inequality, such as some nearest-neighbour pruning schemes, cannot be pointed at raw DTW
distances without checking what it assumes.

## Soft-DTW

DTW's cost is a minimum over a set of alignment paths, and a minimum over a finite set has
kinks in it wherever the winning path changes. That makes it awkward to optimise against,
which is what computing a cluster centroid under DTW geometry requires.

Cuturi and Blondel's answer is to replace the hard minimum with a soft one [3]:

min_gamma(a_1 ... a_n) = -gamma * log(sum_i exp(-a_i / gamma))

Their own sentence about the parameter: "The original DTW score is recovered by setting
gamma to 0." Above zero, the soft minimum sums over every alignment weighted by its cost
rather than picking the single cheapest, which makes the result differentiable everywhere
and therefore usable as a barycentre objective.

The lab's clustering code passes `gamma=1.0`. Run the same two curves through both a small
gamma and the lab's, on a curve against itself and against its shifted copy.

#%% code
for gamma in (0.01, 1.0):
    same = soft_dtw(wave, wave, gamma=gamma)
    shifted_cost = soft_dtw(wave, shifted, gamma=gamma)
    print(f"gamma={gamma:<5} curve against itself {same:>9.3f}   against its shifted copy {shifted_cost:>9.3f}")

print(f"\nfor reference, the hard DTW cost squared: {dtw_distance ** 2:.3f}")

#%% md
Both numbers are negative at gamma = 1.0, and one of them is the distance from a curve to
itself. A true distance is zero there and never negative, so soft-DTW at this gamma is not
a distance at all; it is a smoothed objective that happens to be minimised in roughly the
right place. tslearn knows this, which is why its `silhouette_score` normalises soft-DTW
before using it [7].

The size of the negative number explains itself. The soft minimum is taken over every
alignment path between two series of 60 points, and there are astronomically many of them;
the `log(sum(exp(...)))` term therefore carries a large contribution from the sheer count of
paths, which at gamma = 1.0 swamps the differences between the paths' costs. Shrinking
gamma to 0.01 scales that contribution down with it, from -98.363 to -0.590 on the
curve-against-itself case, and the shifted-copy value lands at 7.798, near the squared hard
DTW cost of 8.309, which is what soft-DTW converges to as gamma approaches zero.

### Exercise 1

Shift the wave by a different amount, a tenth of a period this time, and confirm DTW still
comes out below Euclidean.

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

3.4079 against 1.3162. Halving the shift roughly halves the Euclidean distance, from 6.4554
to 3.4079, and DTW stays well below it at both shifts, because DTW pays only for the shape
difference and Euclidean pays for the timing too.

</details>

## Stage two, on synthetic data

Everything from here to the end of this section is generated, not measured. Twenty-one
projects split four ways gives five projects per cluster, which is not enough for a
centroid to mean anything, so the algorithm gets demonstrated on curves whose true group is
known in advance.

Forty curves, ten of each of the four shapes the paper names, 60 points each, seed 42. The
shapes are flat and low, rising, flat and high, and falling.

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
The shape `(40, 60, 1)` is tslearn's convention: forty series, sixty timesteps, one variable
per timestep. A series of temperature and pressure together would have a 2 in the last
position.

Real projects arrive with different numbers of points, and every series in a k-means run
has to be the same length. `TimeSeriesResampler` interpolates each series onto a common
grid [6]. Its documented example stretches three points to five: `[[0, 3, 6]]` becomes
`[0, 1.5, 3, 4.5, 6]`. The lab's script resamples to length 100.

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
Four bands, ten curves each, visibly separable by eye. If the clustering cannot recover
these it will not recover anything subtler.

The parameters below come from the lab's `experiment_temporal_clustering.py` as spec 13
records it: `metric="softdtw"`, `gamma=1.0`, `max_iter=50`, `random_state=42`, `n_init=4`.
Two of them are worth flagging as you type them. The script's own default is
`--n-clusters 2` while the paper reports four, so the published run was not the script's
default run. And `random_state` alone does not make a fit reproducible; tslearn ties it to
centroid initialisation only, so `n_init`, `max_iter` and `init` have to be reported
alongside it [5].

### If you see this

```
ValueError: Incorrect metric: soft-dtw (should be one of 'dtw', 'softdtw', 'euclidean')
```

the metric name has no hyphen in it. The paper and the literature write Soft-DTW with one;
tslearn's parameter is `"softdtw"`.

### Or this

```
TypeError: TimeSeriesKMeans.__init__() got an unexpected keyword argument 'gamma'
```

`gamma` is not a constructor argument. It belongs inside `metric_params`, which is the dict
tslearn forwards to whichever metric was chosen: `metric_params={"gamma": 1.0}` [5].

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
Read the table rather than the fact that it ran. Declining lands cleanly in one cluster.
Increasing and Low Core Activity land in the *same* cluster, all twenty of them. High
Constant Core splits eight against two across two clusters.

The algorithm was handed four groups that a human separates at a glance, and it merged two
of them while splitting a third. The reason is gamma. At gamma = 1.0 the soft minimum is
dominated by the path-count term the previous section measured, so the objective barely
distinguishes one alignment from another and the geometry goes soft in the literal sense.

Run it again with gamma = 0.01, changing nothing else. This cell takes about fourteen
seconds, longer than the last one because a smaller gamma makes the objective sharper and
the fit takes more iterations to settle.

#%% code
start = time.time()
synthetic_sharp_km = TimeSeriesKMeans(n_clusters=4, metric="softdtw", metric_params={"gamma": 0.01},
                            max_iter=50, random_state=42, n_init=4)
synthetic_sharp_labels = synthetic_sharp_km.fit_predict(synthetic_X)
print(f"SYNTHETIC fit in {time.time() - start:.1f}s")

print(pd.crosstab(pd.Series(synthetic_planted, name="planted shape (synthetic)"),
                  pd.Series(synthetic_sharp_labels, name="cluster")).to_string())

#%% md
Ten, ten, ten, ten, one shape per cluster, no leakage. The same data, the same seed, the
same number of clusters, and one parameter moved by two orders of magnitude.

Gamma is not a cosmetic knob. On data bounded in [0, 1], where the squared differences a
path accumulates are small numbers, gamma = 1.0 is large relative to the quantity it is
smoothing. Whether the lab's published run suffered the same blurring cannot be checked
from here, because the series it was run on are not in this repository. What can be said is
that the value is worth justifying rather than inheriting.

One more parameter choice deserves the same scrutiny. tslearn's `TimeSeriesScalerMinMax`
defaults to `per_timeseries=True`, scaling each series by its own minimum and maximum [8].
That is the right default when clusters should be defined by shape. It is the wrong choice
here, and two flat lines show why.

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
A project sitting flat at 0.05 and a project sitting flat at 0.85 come out of per-series
min-max scaling as two indistinguishable bands of noise stretched across the full range.
Low Core Activity and High Constant Core are exactly that pair, so applying the library's
default here would erase the distinction the clustering exists to find. A ratio already
bounded in [0, 1] does not need rescaling, and rescaling it destroys the level information
that makes two of the four published patterns different from each other.

## How many clusters

k-means takes k as an input and does not discover it. Two aids exist for choosing it, and
they measure different things.

Inertia is "the sum of squared distances of samples to their closest cluster center" [11].
It falls as k grows and reaches zero when k equals the number of points, so it cannot be
minimised; the elbow method plots it and picks the bend by eye. Schubert's 2022 note is
blunt about that: the elbow method "severely lacks theoretic support" and the paper's
recommendation is to stop using it as a decision criterion [10].

The silhouette score compares, for each point, its mean distance to its own cluster against
its mean distance to the nearest other cluster, and averages the result over all points
[9]. It runs from -1 to 1.

### Predict before you run

The paper reports a silhouette of 0.404 at k = 4 [1]. The shipped `elbow_scores.csv`
records a silhouette at k = 4 as well. Predict, before opening the file, whether the two
numbers match.

Write your answer down. Two sweeps run first, on the synthetic data, so you have something
to compare the shipped file against.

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
The Euclidean sweep is a textbook picture on data with four planted groups. Inertia falls
2.57, 1.32, 0.13 and then flattens, so the bend is at k = 4. The silhouette peaks at 0.8335,
also at k = 4. Both aids agree with the truth, which is what a sanity check is for.

Now the same sweep under the metric the paper actually used. This cell takes about thirty
seconds. The sweep stops at 7 rather than 10, and the last two lines fit k = 8 on its own to
show why instead of asking you to take it on trust. Expect an inertia of `inf` there.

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
The soft-DTW inertia climbs with k: 9441.49 at k = 2 against 10222.97 at k = 6. It does not
fall the way a Euclidean inertia does. It moves down exactly once, from 10222.9665 at k = 6
to 10222.5939 at k = 7, and a drop of 0.3726 on a value above ten thousand is not a bend.
The reason is that it is not a sum of squared distances. It is a sum of soft-DTW values, and
soft-DTW values can be negative and are not distances, so an elbow plot of that column has
no bend to find and no meaning if you found one. Then it stops being a number at all: k = 8
returns `inf`, which is why the sweep ends where it does. The Euclidean inertia in the left
panel is the shape an elbow plot is supposed to have.

The soft-DTW silhouette peaks at k = 6, 0.7737 against 0.5514 at the k = 4 the data was
built with. Research pack 13 documents a silhouette failure mode, and it runs the other way:
adding clusters shrinks each point's distance to its nearest neighbouring cluster, which
pulls the average down and drags the maximum toward a coarse partition such as k = 2 [12].
Three cells from now `elbow_scores.csv` shows that documented direction on the lab's own
sweep, with its own maximum sitting at k = 2. What happened here is the opposite excursion
from the same underlying looseness, and the lesson survives either way: a silhouette maximum
is not an answer to how many clusters there are.

Remember both shapes, because the next cell opens the lab's own sweep.

## Stage three, the published clustering

Stage two is over. Everything below reads the shipped files; the one synthetic value that
reappears is labelled where it appears.

`elbow_scores.csv` ships in `colab_derived/` and holds the sweep behind Figure 6 of the
paper. Expect nine rows, k from 2 to 10, with `inertia` and `silhouette` columns.

#%% code
elbow = pd.read_csv("../data/sample/colab_derived/elbow_scores.csv")

print(elbow.to_string(index=False))
print(f"\nmaximum silhouette {elbow['silhouette'].max()} at k = {int(elbow.loc[elbow['silhouette'].idxmax(), 'k'])}")

#%% md
The silhouette at k = 4 is 0.2637. The paper states 0.404 [1]. Those are not the same
number and no rounding connects them.

The maximum in this file is 0.4312, at k = 2, which is close enough to 0.404 to invite a
guess and different enough to refute it. The file's own maximum sits at the k the paper did
not choose.

There is a second tell, and the synthetic sweeps above are what make it readable. This file
has an `inertia` column, and its inertia falls monotonically from 1933.88 to 1275.89. The
Soft-DTW sweep on synthetic data produced a column that rose with k. The Euclidean sweep
produced one that fell and flattened. `elbow_scores.csv` has the Euclidean shape, which
points at the k selection having been made under plain Euclidean k-means rather than under
the Soft-DTW clustering the paper describes. That is an inference from the shape of one
column, not a proof, and it is the strongest statement the file supports.

The next cell prints three silhouettes side by side. None of them equals any other, and the
notebook asserts none of them against 0.404, because there is nothing here to assert it
against: the series the published sweep ran on are not in this repository.

The cell after that opens `cluster_centroids.csv`, which holds the average shape of each
published cluster. Expect 340 rows, four clusters of 85 time points each.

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
Eighty-five points, not the 100 the lab's resampling step produces. Whatever produced this
file did not come through the resample-to-100 path spec 13 records from the script, which
is worth noting and not worth resolving here.

A cluster ID is an arbitrary integer that k-means hands out in whatever order its
initialisation happened to land. The names in Table 4 have to come from the shapes. Compute
the first-third mean, the last-third mean and the slope of each centroid and read the names
off those.

#%% code
shape_stats = pd.DataFrame({
    "level": centroid_grid.mean(),
    "first third": centroid_grid.iloc[:28].mean(),
    "last third": centroid_grid.iloc[-28:].mean(),
    "slope": [np.polyfit(centroid_grid.index, centroid_grid[c], 1)[0] for c in centroid_grid],
}).round(4)

print(shape_stats.to_string())

#%% md
Cluster 2 sits flat at a level of 0.048, which is Low Core Activity. Cluster 3 sits flat at
0.812, which is High Constant Core. Cluster 1 climbs from 0.339 to 0.795, which is
Increasing. Cluster 0 falls from 0.744 to 0.416, which is Declining.

Hold those four assignments, because `cluster_distribution.csv` disagrees with them. Under
the mapping that makes that file reproduce Table 4, cluster 0 is Low Core Activity, cluster
2 is High Constant Core and cluster 3 is Declining, which is also how the paper's own prose
names them: "High Constant Core (Cluster 2)" at `paper.txt:723-724` and "Declining Core
Activity pattern (Cluster 3)" at `paper.txt:731-732`.

Only cluster 1, Increasing, carries the same meaning in both files. The other three IDs are
permuted between them. Two shipped artefacts of one clustering run use different numbering,
and a reader who joined them on the ID column would get three of four rows wrong. Name
clusters by their shapes and the problem disappears, which is what the next cell does.

## Table 4

The cell after the figure opens `cluster_distribution.csv`, which holds project counts, not
percentages, disaggregated by stage. Twelve rows: three stages by four clusters, with an OSS
column and an OSS4SG column.

The denominators matter and the file makes them explicit. Late stage covers 12 conventional
projects and 20 social-good ones, which is why the late column moves in steps of 8.3 and
5.0 percentage points.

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
Compare the late columns against Table 4 as printed: High Constant Core 25 percent for OSS
and 55 percent for OSS4SG, Declining 50 percent and 0 percent. All four are exact.

Those four cells carry the paper's headline RQ2 claim, and they reproduce from the shipped
counts without adjustment.

The rest of the table is close and not exact. The cell below rounds every cell to a whole
percent and counts how many differ from the printed table.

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
Four of twenty-four, every one of them off by a single point.

Two of the four are worth naming, because the paper's own prose sides with the data against
the paper's own table. The prose at `paper.txt:736-737` says "27% of OSS projects instead
remain in Low Core Activity (Cluster 0), double the 11% in OSS4SG". The counts give 14 of
52, which is 26.9 percent, and 10 of 94, which is 10.6 percent, rounding to exactly the 27
and 11 the prose states. Table 4 prints 26 and 10.

Every one of the table's six columns sums to 100, and two of the four one-point differences
are what makes that true. Rounded honestly, the early OSS4SG column sums to 101.

### Exercise 2

Recover the two late-stage High Constant Core percentages from the counts.

#%% code
late = distribution[(distribution["stage"] == "late") & (distribution["cluster"] == 2)]
late_all = distribution[distribution["stage"] == "late"]

oss_share = 100 * late["OSS"].sum() / late_all["OSS"].sum()
oss4sg_share = 100 * late["OSS4SG"].sum() / late_all["OSS4SG"].sum()

print(f"High Constant Core, late stage: OSS {oss_share:.1f}%   OSS4SG {oss4sg_share:.1f}%")
close_to(
    oss_share + oss4sg_share, 80.0, 0.05,
    "The two shares should be 25.0 and 55.0, summing to 80.0. The denominators are the "
    "column totals for the late stage only, 12 conventional projects and 20 social-good "
    "ones, not the totals across all three stages, which are 96 and 166. If you got 3.1 "
    "and 6.6 you divided by the all-stage totals.",
)

#%% md
<details><summary>Solution</summary>

```python
oss_share = 100 * late["OSS"].sum() / late_all["OSS"].sum()
oss4sg_share = 100 * late["OSS4SG"].sum() / late_all["OSS4SG"].sum()
```

3 of 12 and 11 of 20. Twelve and twenty are small denominators: one project moving between
clusters shifts the conventional figure by 8.3 points and the social-good figure by 5.0.
The paper's late-stage comparison rests on 32 projects in total, and that is worth saying
out loud beside a claim about how ecosystems mature.

</details>

## Figure 5 and the weekly series

`weekly_core_ratio.csv` is the data behind Figure 5, whose caption reads "Annual pattern of
core developer contribution ratio (code churn)". Fifty-three weeks per ecosystem, 106 rows,
with core churn, total churn and their ratio.

The paper's sentence about it, at `paper.txt:710-713`: "OSS4SG projects consistently
maintain a core code churn above 50% compared to conventional OSS, falling under 50% code
churn most of the year around."

Count the weeks and see.

#%% code
weekly = pd.read_csv("../data/sample/colab_derived/weekly_core_ratio.csv")

for ecosystem in ("OSS", "OSS4SG"):
    rows = weekly[weekly["category"] == ecosystem]
    above = int((rows["core_ratio"] > 0.5).sum())
    print(f"{ecosystem:<7} {above} of {len(rows)} weeks above 0.5 ({above / len(rows):.1%}), "
          f"mean ratio {rows['core_ratio'].mean():.4f}")

#%% md
The OSS4SG half of the claim holds: 48 of 53 weeks above 0.5, mean 0.7062.

The conventional half does not. Conventional OSS is above 0.5 in 33 of 53 weeks, which is
62 percent of the year, with a mean of 0.5585. The paper says it falls under 50 percent
most of the year. In this file it is above 50 percent most of the year.

The next cell draws both series with the 0.5 line across them so you can count for
yourself. The indigo line crosses the dashed line repeatedly and spends more of the year
above it than below. Eight of its weeks sit below 0.35, the five deepest being weeks 44,
11, 12, 14 and 50, and troughs that deep are enough to make the curve look like it lives
down there if you read the shape and not the count.

### Exercise 3

After the figure, count the conventional OSS weeks above 0.5 yourself and assert the number.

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

Two possibilities fit. The figure may have been drawn from a different aggregation than
this file records, in which case the file shipped in the replication package is not the one
behind Figure 5. Or the sentence describes the shape of the curve's troughs rather than its
central tendency. Neither can be settled from here, and both are worth writing down rather
than choosing between.

</details>

## Where this goes

Three numbers reproduced exactly and two did not. The late-stage Table 4 cells came back
without adjustment, and they are the cells the RQ2 summary box rests on. The silhouette and
the Figure 5 sentence did not, and the notebook printed both gaps beside the published
values rather than hiding either.

Notebook 14 assembles the whole replication into one script and one report, which is where
the four disagreements this series has accumulated get listed in one place.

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
