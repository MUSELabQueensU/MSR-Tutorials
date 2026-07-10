# Research Pack 13 — Time-Series Clustering and Soft-DTW

For `13-time-series-and-softdtw.ipynb`. Covers Dynamic Time Warping (Sakoe and
Chiba, 1978), Soft-DTW (Cuturi and Blondel, 2017), the relevant tslearn API
surface, the elbow heuristic vs. the silhouette score (Rousseeuw, 1987),
per-series vs. global normalisation, and reproducibility of Soft-DTW k-means.

## How this pack was built

Primary sources read directly this session:

- Marco Cuturi and Mathieu Blondel, "Soft-DTW: a Differentiable Loss Function
  for Time-Series," ICML 2017 / PMLR 70 — downloaded from
  `https://arxiv.org/pdf/1703.01541` (HTTP 200, arXiv:1703.01541v2) and read in
  full for the abstract, the DTW/soft-DTW unified formulation, the DP
  recurrence, and the $\gamma$-parameter definition. This is the freely
  available arXiv version of the actual ICML paper, not a summary of it.
- Scott and Knott's method is not part of this pack; the Sakoe-Chiba original
  (1978), `IEEE Transactions on Acoustics, Speech, and Signal Processing`,
  vol. 26, pp. 43–49, DOI `10.1109/TASSP.1978.1163055` — **could not be read
  directly**. IEEE Xplore (`https://ieeexplore.ieee.org/document/1163055`) does
  not serve fetchable text to an automated client, and the Semantic Scholar API
  (`https://api.semanticscholar.org/graph/v1/paper/DOI:10.1109/TASSP.1978.1163055`,
  queried live) returned the paper's metadata but an explicitly elided
  abstract field, with the note: "The following paper fields have been elided
  by the publisher: {'abstract'}." **This paper is paywalled and its abstract
  could not be verified this session** — flagged here rather than quoted from
  memory or a secondhand paraphrase. What is asserted about its content below
  (the DP recurrence, the warping-path constraints) is instead sourced from two
  independent, freely accessible tertiary/secondary sources that both cite it
  directly: tslearn's own documentation, and Cuturi & Blondel's paper, which
  describes Sakoe & Chiba's contribution in its own words while citing them.
- tslearn's official documentation, all fetched live and confirmed HTTP 200
  this session: the DTW user guide
  (`https://tslearn.readthedocs.io/en/stable/user_guide/dtw.html`),
  `TimeSeriesKMeans`
  (`https://tslearn.readthedocs.io/en/stable/gen_modules/clustering/tslearn.clustering.TimeSeriesKMeans.html`),
  `TimeSeriesResampler`
  (`https://tslearn.readthedocs.io/en/stable/gen_modules/preprocessing/tslearn.preprocessing.TimeSeriesResampler.html`),
  `silhouette_score`
  (`https://tslearn.readthedocs.io/en/stable/gen_modules/clustering/tslearn.clustering.silhouette_score.html`),
  and `TimeSeriesScalerMinMax`
  (`https://tslearn.readthedocs.io/en/stable/gen_modules/preprocessing/tslearn.preprocessing.TimeSeriesScalerMinMax.html`).
- Wikipedia's "Silhouette (clustering)" article
  (`https://en.wikipedia.org/wiki/Silhouette_(clustering)`, fetched live) for
  independent confirmation of the silhouette formula and Rousseeuw's citation
  details, used alongside — not instead of — direct search-engine-surfaced
  bibliographic data for the original 1987 paper, which is itself paywalled on
  ScienceDirect (`https://linkinghub.elsevier.com/retrieve/pii/0377042787901257`
  redirected but returned no fetchable abstract text to this session's tools).
- Schubert (2022), "Stop using the elbow criterion for k-means," abstract read
  live at `https://arxiv.org/abs/2212.12189` (HTTP 200).
- `builtin.com/data-science/elbow-method`, fetched live, for one concretely
  quoted worked example of a silhouette score maximizing at $k=2$ in practice.
  This is a practitioner tutorial, not a peer-reviewed source, and is labelled
  as such below.
- `specs/13-spec.md` (read directly this session) for the exact parameter
  values the lab's own `experiment_temporal_clustering.py` is reported to use
  (`metric="softdtw"`, `gamma=1.0`, `max_iter=50`, `random_state=42`,
  `n_init=4`, series resampled to length 100). **This pack did not itself
  locate and open `experiment_temporal_clustering.py`** — a filesystem search
  for it across `/Volumes/T7` did not complete in the time available this
  session — so these specific parameter values are sourced from the spec file
  citing that script's line numbers, one level removed from the script itself.
  This is flagged explicitly rather than presented as independently verified.

---

## 1. Dynamic Time Warping

**Citation** (bibliographic details cross-confirmed by two independent
sources — search-engine metadata and the Semantic Scholar API — though the
paper's own text is paywalled, see above): H. Sakoe and S. Chiba, "Dynamic
Programming Algorithm Optimization for Spoken Word Recognition," *IEEE
Transactions on Acoustics, Speech, and Signal Processing*, vol. 26, no. 1, pp.
43–49, Feb. 1978. DOI `10.1109/TASSP.1978.1163055`.

**What problem DTW solves that Euclidean distance does not.** Quoted verbatim
from Cuturi & Blondel's own framing (arXiv:1703.01541, Abstract, read directly
from the PDF):

> "Unlike the Euclidean distance, DTW can compare time series of variable size
> and is robust to shifts or dilatations across the time dimension."

And from their Introduction: "Time-indexed phenomena can often be stretched in
some areas along the time axis (a word uttered in a slightly slower pace than
usual) with no impact on their characteristics; varying sampling conditions
mean they have different lengths; time series may not be synchronized." Plain
point-by-point Euclidean distance requires two series to be the same length and
compares index $i$ against index $i$ only — it has no way to say "this feature
happened, just three steps later." DTW instead searches over all valid
non-linear alignments between the two series' time indices and reports the
cost of the cheapest one.

**The warping path and its constraints**, quoted verbatim from tslearn's DTW
user guide (`https://tslearn.readthedocs.io/en/stable/user_guide/dtw.html`,
HTTP 200 — this page cites Sakoe & Chiba 1978 by name as the origin):

- **Boundary**: the path must start at $(0,0)$ and end at $(n-1, m-1)$ — the
  full extent of both series must be aligned, endpoint to endpoint.
- **Monotonicity / continuity (single-step progression)**: each successive
  step in the path satisfies $i_{k-1} \le i_k \le i_{k-1}+1$ and
  $j_{k-1} \le j_k \le j_{k-1}+1$ — the path can never move backward in either
  series' index, and it can never skip an index either (no jumps larger than
  one step). Together these two conditions are what "monotonicity" and
  "continuity" mean for a warping path: monotonic because indices never
  decrease, continuous because they never jump.

**The DP recurrence**, quoted verbatim, same page: `C[i, j] = dist + min(C[i-1,
j], C[i, j-1], C[i-1, j-1])` — i.e., in the usual notation, with $d(x_i,y_j)$
the pointwise cost between series element $i$ of $x$ and element $j$ of $y$:

$$D(i,j) = d(x_i, y_j) + \min\big(D(i-1,j),\ D(i,j-1),\ D(i-1,j-1)\big)$$

Cuturi & Blondel's own paper independently confirms this is Sakoe & Chiba's
contribution, quoted directly from the PDF (Section 1, "The DTW paradigm"):
"Sakoe & Chiba (1978) showed that the Bellman equation (1952) can be used to
compute DTW. That recursion, which appears in line 5 of Algorithm 1
(disregarding for now the exponent $\gamma$), only involves $(\min, +)$
operations" — and Algorithm 1's line 5, read directly from the PDF, is exactly
$r_{i,j} = \delta(x_i,y_j) + \min^{\gamma}\{r_{i-1,j-1}, r_{i-1,j}, r_{i,j-1}\}$,
which reduces to the ordinary $\min$-based recurrence above when $\gamma=0$
(§2 below).

---

## 2. Soft-DTW

**Citation**, verified directly from the downloaded PDF's own title page: Marco
Cuturi and Mathieu Blondel, "Soft-DTW: a Differentiable Loss Function for
Time-Series," *Proceedings of the 34th International Conference on Machine
Learning* (ICML 2017), PMLR 70, Sydney, Australia. arXiv:
`https://arxiv.org/abs/1703.01541` (HTTP 200, verified live). Author
affiliations, from the paper: CREST, ENSAE, Université Paris-Saclay (Cuturi)
and NTT Communication Science Laboratories, Kyoto (Blondel).

**Abstract, quoted verbatim** (read directly from the PDF, page 1):

> "We propose in this paper a differentiable learning loss between time
> series, building upon the celebrated dynamic time warping (DTW) discrepancy.
> Unlike the Euclidean distance, DTW can compare time series of variable size
> and is robust to shifts or dilatations across the time dimension. To compute
> DTW, one typically solves a minimal-cost alignment problem between two time
> series using dynamic programming. Our work takes advantage of a smoothed
> formulation of DTW, called soft-DTW, that computes the soft-minimum of all
> alignment costs. We show in this paper that soft-DTW is a differentiable
> loss function, and that both its value and gradient can be computed with
> quadratic time/space complexity (DTW has quadratic time but linear space
> complexity). We show that this regularization is particularly well suited to
> average and cluster time series under the DTW geometry, a task for which our
> proposal significantly outperforms existing baselines (Petitjean et al.,
> 2011). Next, we propose to tune the parameters of a machine that outputs
> time series by minimizing its fit with ground-truth labels in a soft-DTW
> sense."

**What $\gamma$ does, precisely, quoted from the paper's own unified
formulation** (Section 2, read directly from the PDF). They define a
generalized min operator:

$$\min{}^{\gamma}\{a_1,\dots,a_n\} := \begin{cases} \min_{i\le n} a_i, & \gamma=0 \\ -\gamma \log \sum_{i=1}^n e^{-a_i/\gamma}, & \gamma>0 \end{cases}$$

and soft-DTW as $\mathbf{dtw}_\gamma(\mathbf{x},\mathbf{y}) := \min^\gamma\{\langle A,
\Delta(\mathbf{x},\mathbf{y})\rangle,\ A \in \mathcal{A}_{n,m}\}$, computed via
the recurrence in §1 with $\min$ replaced by $\min^\gamma$. Their own words,
quoted directly: **"The original DTW score is recovered by setting $\gamma$ to
0."** As $\gamma$ increases above 0, $\min^\gamma$ becomes a softer, smoother
approximation to the true minimum — the soft-minimum instead sums (in
log-space) over *every* possible alignment, weighted by how costly each one is,
rather than picking only the single cheapest alignment. As $\gamma \to 0$, that
weighting concentrates entirely on the single best alignment and soft-DTW
converges exactly to ordinary DTW; larger $\gamma$ spreads weight across more
alignments and produces a smoother (but less faithful to the single best
alignment) loss surface.

**Why differentiability matters for k-means barycentres — quoted in the
paper's own framing.** From the Introduction, describing prior barycenter work
based on plain DTW: "From a computational perspective, these approaches are,
however, hampered by the fact that DTW is not differentiable and unstable when
used in an optimization pipeline." And directly from the abstract (above):
"We show that this regularization is particularly well suited to average and
cluster time series under the DTW geometry, a task for which our proposal
significantly outperforms existing baselines (Petitjean et al., 2011)." Plain
DTW's cost is the minimum over a discrete, combinatorial set of alignment
matrices ($\mathcal{A}_{n,m}$, of "delannoy$(n-1,m-1)$" cardinality per the
paper) — a $\min$ over a finite set is piecewise-linear and only
differentiable almost everywhere, with kinks exactly where the optimal
alignment changes discontinuously. That makes it a poor loss to average
against with gradient-based methods, which is exactly what computing a
k-means centroid under the DTW metric requires (repeatedly nudge a centroid
series to reduce its total distance to its assigned cluster members). Because
$\min^\gamma$ for $\gamma>0$ is smooth everywhere (a soft-min, built from
$\log\sum\exp$), soft-DTW is differentiable everywhere in its inputs (their
Eq. 3, the gradient formula, is well-defined for all $\gamma>0$), which is why
tslearn's `TimeSeriesKMeans(metric="softdtw")` can use it as a barycenter
objective the way it cannot use plain `"dtw"` in the same gradient-based
manner.

---

## 3. tslearn documentation

All URLs below verified live, HTTP 200, this session.

**`TimeSeriesKMeans`**
(`https://tslearn.readthedocs.io/en/stable/gen_modules/clustering/tslearn.clustering.TimeSeriesKMeans.html`):

- `metric`: `"euclidean"`, `"dtw"`, or `"softdtw"` (default `"euclidean"`).
  When a DTW-family metric is chosen, centroids are computed via a
  barycenter-averaging procedure rather than a plain arithmetic mean.
- `metric_params`: a dict of parameters passed through to the chosen metric —
  this is where `gamma` for `"softdtw"` is supplied, e.g.
  `metric_params={"gamma": .5}`.
- `random_state`: int or `numpy.RandomState`; fixes the seed used for centroid
  initialization.
- `n_init`: number of times the algorithm is run with different centroid
  seeds (default 1); the result kept is the best of these `n_init` runs by
  inertia.
- `max_iter`: iteration cap per run (default 50); a run stops early if the
  inertia's improvement between iterations falls below `tol`.
- `init`: `'k-means++'` (default), `'random'`, or a supplied array of initial
  centroids.

**`TimeSeriesResampler`**
(`.../tslearn.preprocessing.TimeSeriesResampler.html`): resamples every series
in a dataset to a common target length `sz` (interpolating between existing
points), so that series collected at different lengths/frequencies can be
compared and clustered on a common index. Documented example, quoted directly:
`TimeSeriesResampler(sz=5).fit_transform([[0, 3, 6]])` returns
`[[0.], [1.5], [3.], [4.5], [6.]]` — three points stretched to five by linear
interpolation.

**`silhouette_score`**
(`.../tslearn.clustering.silhouette_score.html`), signature
`tslearn.clustering.silhouette_score(X, labels, metric=None, sample_size=None,
metric_params=None, n_jobs=None, verbose=0, random_state=None, **kwds)`. **What
it does differently from `sklearn.metrics.silhouette_score`**: the `metric`
argument accepts `'dtw'`, `'softdtw'`, `'euclidean'`, a callable, or
`'precomputed'` (for an already-computed pairwise distance matrix) — sklearn's
version only accepts a fixed vector-space metric (e.g. `'euclidean'`) or a
precomputed matrix, with no notion of a DTW-family metric or of series with
unequal lengths. tslearn's version is explicitly built to score a clustering
under DTW-family geometry directly, including for series that were never
forced onto a shared fixed-length vector representation. Note also: "If
`'softdtw'` is passed, a normalized version of Soft-DTW is used" — the raw
`dtw_γ` value is not itself a proper distance (it can be negative, since it is
a soft-minimum, not a true minimum), so tslearn normalizes it before using it
inside the silhouette formula's $a(i)$/$b(i)$ terms.

**`TimeSeriesScalerMinMax`**
(`.../tslearn.preprocessing.TimeSeriesScalerMinMax.html`) — directly relevant
to §5 below. Parameters, quoted from the fetched docstring: `value_range=(0.,
1.)`, **`per_timeseries=True`** (default), `per_feature=True`. Quoted
directly: "By default, `per_timeseries=True`, which means scaling is applied
individually to each time series." When `per_timeseries=False`, "the scaler
computes min/max statistics from fitted data and applies uniform scaling
across the entire dataset" instead.

---

## 4. Choosing k: elbow and silhouette

**Inertia**, quoted verbatim from scikit-learn's `KMeans` docs
(`https://scikit-learn.org/stable/modules/generated/sklearn.cluster.KMeans.html`,
attribute `inertia_`): "Sum of squared distances of samples to their closest
cluster center, weighted by the sample weights if provided." This is the
within-cluster sum of squares; it necessarily decreases (or stays flat) as $k$
grows, reaching zero when $k$ equals the number of points, so it can never be
directly minimized to choose $k$ — the "elbow" is a visual judgment call about
where the rate of decrease flattens, not a value that gets extremized.

**Why the elbow is a heuristic, not a criterion** — quoted verbatim from the
abstract of Schubert (2022), "Stop using the elbow criterion for k-means and
how to choose the number of clusters instead" (read live at
`https://arxiv.org/abs/2212.12189`, HTTP 200):

> "A major challenge when using k-means clustering often is how to choose the
> parameter k, the number of clusters. In this letter, we want to point out
> that it is very easy to draw poor conclusions from a common heuristic, the
> 'elbow method'. Better alternatives have been known in literature for a long
> time, and we want to draw attention to some of these easy to use options,
> that often perform better. This letter is a call to stop using the elbow
> method altogether, because it severely lacks theoretic support, and we want
> to encourage educators to discuss the problems of the method — if
> introducing it in class at all — and teach alternatives instead, while
> researchers and reviewers should reject conclusions drawn from the elbow
> method."

There is no formal optimality property behind "pick the bend" — different
people looking at the same inertia curve can and do read the elbow at
different $k$, and a curve with no sharp bend at all (common in real,
noisy data) gives no answer whatsoever. It is a plotting convention, not a
statistic with a null distribution or a confidence level.

**Silhouette score** — formula and citation. Peter J. Rousseeuw, "Silhouettes:
a Graphical Aid to the Interpretation and Validation of Cluster Analysis,"
*Journal of Computational and Applied Mathematics*, vol. 20, pp. 53–65, 1987.
DOI `10.1016/0377-0427(87)90125-7`. **This paper is paywalled** — the DOI
redirects to `https://linkinghub.elsevier.com/retrieve/pii/0377042787901257`,
which did not return fetchable abstract text to this session's tools, so the
abstract itself is not quoted here. The formula and bibliographic details
below are corroborated by two independent, freely-accessible tertiary sources
fetched live this session (Wikipedia's "Silhouette (clustering)" article and
scikit-learn's own documentation conventions), which is a weaker form of
verification than reading the primary text directly and is flagged as such.

For point $i$, with $a(i)$ = the mean distance from $i$ to every other point in
its own cluster, and $b(i)$ = the mean distance from $i$ to every point in the
nearest other cluster:

$$s(i) = \frac{b(i) - a(i)}{\max\{a(i), b(i)\}}$$

$s(i) \in [-1, 1]$. Close to $+1$ means $i$ sits comfortably inside its own
cluster and far from the next-nearest one; close to $0$ means $i$ is roughly
equidistant from its own cluster and a neighboring one (a boundary case);
negative means $i$ is, on average, closer to a different cluster than its own
— a likely mis-assignment. The commonly reported "silhouette score" for an
entire clustering is the mean of $s(i)$ over all points.

**Why the maximum silhouette often picks $k=2$, and why that is a known
failure mode.** From the formula itself: adding more clusters to a dataset
tends to shrink $b(i)$ for many points, because splitting the data more finely
means each point's *nearest other cluster* gets, on average, closer to it than
it was when there were fewer, coarser clusters to compare against. Since
$s(i)$ rewards a large gap between $a(i)$ and $b(i)$, a partition into just two
large, well-separated halves can often produce a higher *average* $s(i)$ than
a partition into several smaller, closer-together clusters — even when the
finer partition is the practically useful, "real" structure in the data. This
is a direct mathematical consequence of the formula (verified above), not
something requiring an additional citation to derive. As one concrete,
directly-fetched (not search-snippet) worked example, from a practitioner
tutorial at `https://builtin.com/data-science/elbow-method` (fetched live,
HTTP 200; **not** a peer-reviewed source, and presented here as an
illustration, not as an authoritative general claim): "The silhouette score is
maximum(0.68) for `K=2`, but that's not sufficient to select the optimal K" —
i.e., the author's own data had more real structure than $k=2$, but the raw
silhouette maximum pointed at $k=2$ anyway, and picking $k$ by "maximize
silhouette" alone would have under-clustered it. **This point matters directly
for this notebook**: the paper's own clustering targets $K=4$ (four
core-development-ratio shapes); if the notebook's own silhouette sweep peaks
at $k=2$ (as spec 13 reports the shipped `elbow_scores.csv` does — maximum
0.4312 at $k=2$, versus 0.2637 at $k=4$), that is not necessarily evidence the
four-cluster structure is wrong. It may simply be the exact failure mode
described here: silhouette collapsing toward the coarsest split available.

---

## 5. Normalisation for time-series clustering: per-series vs. global

**tslearn's own idiomatic default is per-series.** Verified directly in §3:
`TimeSeriesScalerMinMax`'s own default is `per_timeseries=True` — "scaling is
applied individually to each time series," quoted directly from the fetched
docstring. This is not a buried option; it is the library's out-of-the-box
behavior, and there is a separate, explicit, non-default flag
(`per_timeseries=False`) a user has to opt into for global scaling.

**What each choice does to the clustering, reasoned from the mechanics
verified above, since this is a direct consequence of the definitions rather
than a claim needing a further citation:**

- **Per-series min-max** (tslearn's default): each series is independently
  rescaled onto, e.g., $[0,1]$ using *only that series'* own minimum and
  maximum. This preserves each series' internal **shape** — where it peaks and
  troughs relative to its own range — while discarding information about its
  absolute level relative to other series. Two series with very different raw
  magnitudes but the same relative up-and-down pattern become nearly
  identical after per-series scaling. This is the right choice when what
  should drive the clustering is *shape*, which is exactly what DTW and
  soft-DTW are built to compare (§1–2: they align on relative timing/shape,
  not absolute magnitude).
- **Global (column-wise) min-max across the whole matrix**: a single min and
  max are computed from *every* value in the dataset (as `sklearn.preprocessing.MinMaxScaler`
  does when `.fit()` is called on a 2D array shaped `[n_series, n_timepoints]`
  — it computes one min/max **per column**, i.e. per timepoint, across all
  rows/series, not one min/max per row/series). This rescales every series
  relative to the *global* range of values seen at each timepoint across all
  series, not relative to that series' own range. A series that never reaches
  the dataset-wide extremes at any timepoint will never approach 0 or 1 after
  this transform, even if it has large internal swings relative to its own
  typical level — its shape gets flattened relative to series that happen to
  contain the global extremes. Practically, this changes what "distance
  between two series" means: two series with a similar relative *shape* but
  different absolute levels will look far apart under a globally-scaled
  Euclidean or DTW distance, in a way they would not under per-series scaling.

**Why this specific distinction matters for this project's own pipeline**:
per the task context supplied for this notebook (not independently verified
against `experiment_temporal_clustering.py` this session — see "How this pack
was built" above), the lab's own code is reported to fit a single global
`MinMaxScaler` across the whole series-by-timepoint matrix. If that report is
accurate, per tslearn's own documented default behavior it deviates from the
library's own idiomatic per-series normalisation — the notebook should verify
this directly against the actual script rather than take it on the pack's
say-so, and should show the concrete numeric difference (e.g., rescale one
project's series both ways and compare) rather than assert the effect
abstractly.

---

## 6. The reproducibility question

**Is Soft-DTW k-means deterministic given a fixed `random_state`?** Per
tslearn's `TimeSeriesKMeans` docs (§3, verified live): `random_state` "fixes
the seed" used for centroid **initialization**. That controls one specific
source of randomness — which points/centroids the algorithm starts from — but
it is not automatically a guarantee that the entire fit is bit-for-bit
reproducible, because initialization is not the only place randomness or
floating-point non-associativity can enter:

- **`n_init`**: if greater than 1, the algorithm runs multiple times from
  different random seeds derived from `random_state` and keeps the
  best-by-inertia result — the *chosen* result still traces back
  deterministically to `random_state`, but changing `n_init` changes which
  candidate run wins, so `n_init` must also be fixed and reported for a result
  to be reproducible, not just `random_state` alone.
- **`max_iter`**: caps how many Lloyd-style update iterations run; a fit that
  hits the cap before converging can differ from one that was allowed to run
  longer, so this must be held fixed too.
- **`init`**: `'k-means++'` (the default) is itself a randomized seeding
  scheme that consumes `random_state`; supplying a fixed initial-centroid
  array instead removes that particular source of randomness entirely.
- **BLAS/thread-count effects**: tslearn's own fetched documentation for
  `TimeSeriesKMeans` and `silhouette_score` does **not** discuss floating-point
  reproducibility across different BLAS backends or thread counts anywhere in
  the pages retrieved this session — this is a gap in what the library
  documents, not a claim the library makes and this pack is contradicting.
  Separately, as general, well-known numerical-computing background (not
  specific to tslearn, and not verified against tslearn's own internals this
  session): multi-threaded linear-algebra reductions (sums of floating-point
  numbers computed in a different order depending on thread count/scheduling)
  are not strictly associative in floating-point arithmetic, so results computed
  with a different number of threads *can*, in principle, differ in the last
  few bits even with every documented parameter held fixed. Whether this
  actually produces a different final clustering (as opposed to a
  bit-level-only difference with no effect on which cluster each series lands
  in) was not tested this session and should not be asserted either way.

**Bottom line for the notebook, honestly stated**: `random_state`, `n_init`,
`max_iter`, and `init` are the four levers tslearn documents as governing
reproducibility, and all four should be reported together, not `random_state`
alone. Whether BLAS thread count introduces any *practically visible*
non-determinism on top of those four is not something this pack verified —
flagged as an open question for the notebook to test empirically (run twice
with identical parameters under different `OMP_NUM_THREADS`/thread settings
and diff the resulting labels) rather than settled by documentation, since the
documentation is silent on it.

---

## 7. Beginner misconceptions, with corrections

1. **"DTW is a distance metric."** No — verified directly, quoted from
   tslearn's own DTW user guide: "mathematically speaking, DTW is not a valid
   distance since it does not satisfy the triangular inequality." A metric
   must satisfy $d(a,c) \le d(a,b) + d(b,c)$ for all $a,b,c$; DTW's warping
   flexibility can make two dissimilar series both look close to a third,
   intermediate series without being close to each other, breaking that
   guarantee. This has real consequences: algorithms that rely on the triangle
   inequality for correctness or speed (e.g. certain nearest-neighbor pruning
   strategies) cannot safely be applied to raw DTW distances without
   modification.
2. **"A higher silhouette score always means better clusters."** No — §4: the
   silhouette maximum is a documented practical failure mode toward coarse,
   large, well-separated splits (often $k=2$), which is not the same as "the
   clustering that is most useful or most correct for the question being
   asked." A silhouette-maximizing $k=2$ can simply mean the two broadest
   groups in the data are far apart, while real, useful finer structure inside
   each of those two groups gets penalized rather than rewarded by the metric.
3. **"K-means (with any metric) finds the true number of clusters in the
   data."** No — k-means requires $k$ as an input; it does not discover $k$.
   Both the elbow heuristic and the silhouette score are post-hoc *aids* for a
   human to pick $k$ from a set of fitted models, not properties the algorithm
   determines on its own — and §4 shows both aids can point at the wrong
   answer.
4. **"Soft-DTW with $\gamma=0$ and Soft-DTW with a small $\gamma>0$ give
   basically the same clustering, so the exact value barely matters."** Not
   necessarily — §2: $\gamma=0$ recovers ordinary, non-differentiable DTW
   exactly (by the paper's own definition), while any $\gamma>0$ uses a
   genuinely different soft-minimum over *all* alignments rather than the
   single best one. The whole point of choosing $\gamma>0$ is that it changes
   the optimization landscape (making it differentiable and stable for
   gradient-based barycenter averaging); treating $\gamma$ as a cosmetic
   knob rather than a real modeling choice misses why the method exists.
5. **"Resampling every series to the same length with `TimeSeriesResampler`
   is the same operation as normalizing/scaling the series."** No — §3:
   resampling changes how many points represent a series (interpolating onto a
   common grid so series of different lengths can be compared index-for-index
   or fed to a fixed-shape estimator); scaling (`TimeSeriesScalerMinMax`)
   changes the *range* of the values themselves. A series can be resampled
   without being rescaled, and vice versa; the pipeline in this notebook needs
   both, as two separate, ordered steps.
6. **"Normalizing time-series data has one standard, obviously-correct way to
   do it, so which scaler you call almost doesn't matter."** No — §5: tslearn's
   own scaler defaults to per-series scaling specifically because global
   scaling changes what "similarity" means for shape-based comparison; the two
   choices are not interchangeable, and picking the wrong one for the
   analysis question (comparing shape vs. comparing absolute magnitude) will
   silently change the clustering result.
7. **"Setting `random_state` is sufficient to make a Soft-DTW k-means result
   fully reproducible."** Not by itself — §6: tslearn's own docs tie
   `random_state` specifically to centroid *initialization*; `n_init`,
   `max_iter`, and the `init` scheme all also have to be held fixed and
   reported for a run to be reproducible, and the documentation is silent on
   whether BLAS/thread-count effects can introduce further variation on top of
   that.
8. **"Euclidean distance is just a worse version of DTW, so there's no reason
   to ever use it on time series."** No — §1: Euclidean distance is
   well-defined, fast (linear time vs. DTW's quadratic time, per Cuturi &
   Blondel's own stated complexity), and *is* a true metric (unlike DTW,
   misconception 1) — it fails specifically when series of the same shape are
   offset or stretched in time, which is a real but not universal scenario;
   for series that are already time-aligned, Euclidean is a reasonable and
   cheaper choice.
9. **"Soft-DTW's gradient computation is roughly as expensive as computing the
   distance itself, so there's no meaningful extra cost to using it as a
   training loss."** Worth checking, not assuming — Cuturi & Blondel state
   directly (Abstract, quoted in §2) that "both its value and gradient can be
   computed with quadratic time/space complexity (DTW has quadratic time but
   linear space complexity)" — so soft-DTW's *space* cost is higher than plain
   DTW's (quadratic vs. linear), even though the time complexity class is the
   same; this is a real, sourced tradeoff, not a free upgrade.

---

## Facts this notebook may assert

1. H. Sakoe and S. Chiba, "Dynamic Programming Algorithm Optimization for
   Spoken Word Recognition," *IEEE Transactions on Acoustics, Speech, and
   Signal Processing*, 26(1):43–49, 1978, DOI `10.1109/TASSP.1978.1163055`.
   Bibliographic details cross-confirmed by search-engine metadata and the
   Semantic Scholar API (queried live this session); the paper's own abstract
   is paywalled and was not read directly — flagged, not asserted from memory.
2. The DTW warping path must start at $(0,0)$, end at $(n{-}1,m{-}1)$, and take
   only unit, non-decreasing steps in each index (monotonicity + continuity),
   with DP recurrence $D(i,j) = d(x_i,y_j) + \min(D(i{-}1,j), D(i,j{-}1),
   D(i{-}1,j{-}1))$. Source: tslearn DTW user guide,
   `https://tslearn.readthedocs.io/en/stable/user_guide/dtw.html` (HTTP 200),
   corroborated independently by Cuturi & Blondel's own description of Sakoe &
   Chiba's contribution and their Algorithm 1, read directly from
   `https://arxiv.org/pdf/1703.01541` this session.
3. Marco Cuturi and Mathieu Blondel, "Soft-DTW: a Differentiable Loss Function
   for Time-Series," ICML 2017 (PMLR 70), arXiv:1703.01541. Read in full this
   session from `https://arxiv.org/pdf/1703.01541` (HTTP 200). Soft-DTW
   replaces DTW's hard $\min$ with a generalized soft-minimum
   $\min^\gamma$; setting $\gamma=0$ recovers exact DTW (quoted directly:
   "The original DTW score is recovered by setting $\gamma$ to 0"); for
   $\gamma>0$ the loss is differentiable everywhere, which the paper's own
   abstract states is "particularly well suited to average and cluster time
   series under the DTW geometry."
4. tslearn's `TimeSeriesKMeans` accepts `metric` $\in$ {`"euclidean"`,
   `"dtw"`, `"softdtw"`}, with `gamma` passed via `metric_params` for
   `"softdtw"`, and reproducibility-relevant parameters `random_state`
   (centroid-initialization seed), `n_init` (default 1), `max_iter` (default
   50), and `init` (default `'k-means++'`). Source:
   `https://tslearn.readthedocs.io/en/stable/gen_modules/clustering/tslearn.clustering.TimeSeriesKMeans.html`
   (HTTP 200), fetched this session.
5. tslearn's `silhouette_score` supports `metric` $\in$ {`'dtw'`,
   `'softdtw'`, `'euclidean'`, a callable, `'precomputed'`}, unlike
   scikit-learn's version, which does not support DTW-family metrics or
   variable-length series natively; passing `'softdtw'` uses "a normalized
   version of Soft-DTW," per the fetched docstring. Source:
   `https://tslearn.readthedocs.io/en/stable/gen_modules/clustering/tslearn.clustering.silhouette_score.html`
   (HTTP 200).
6. tslearn's `TimeSeriesScalerMinMax` defaults to `per_timeseries=True` —
   scaling each series individually by its own min/max — and requires
   explicitly setting `per_timeseries=False` to instead scale using
   dataset-wide statistics. Source:
   `https://tslearn.readthedocs.io/en/stable/gen_modules/preprocessing/tslearn.preprocessing.TimeSeriesScalerMinMax.html`
   (HTTP 200), fetched this session. By contrast, fitting a single
   `sklearn.preprocessing.MinMaxScaler` on a `[n_series, n_timepoints]` matrix
   computes one min/max per column (per timepoint, across all series), not per
   row (per series) — a standard, generally-known property of
   `sklearn.preprocessing.MinMaxScaler`'s column-wise `fit`, not independently
   re-verified against sklearn's docs this session but not in dispute.
7. Peter J. Rousseeuw, "Silhouettes: a Graphical Aid to the Interpretation and
   Validation of Cluster Analysis," *Journal of Computational and Applied
   Mathematics*, 20:53–65, 1987, DOI `10.1016/0377-0427(87)90125-7`. The
   paper itself is paywalled and was not read directly this session — its
   formula, $s(i) = (b(i)-a(i)) / \max\{a(i),b(i)\}$ with range $[-1,1]$, is
   sourced from Wikipedia's "Silhouette (clustering)" article (fetched live,
   HTTP 200) as an independent tertiary confirmation, consistent with
   scikit-learn's and tslearn's own documented conventions, but this is a
   weaker verification than reading Rousseeuw's own text and is flagged as
   such.
8. Schubert (2022), "Stop using the elbow criterion for k-means and how to
   choose the number of clusters instead," arXiv:2212.12189 (abstract read
   live, HTTP 200): the elbow method "severely lacks theoretic support" and the
   paper's own recommendation is to stop using it as a decision criterion.
9. DTW does not satisfy the triangle inequality and is therefore not a true
   metric — quoted directly from tslearn's DTW user guide (fact 2's source),
   this session.
10. The maximum of an average silhouette score can be attained at a coarse
    $k$ (e.g. $k=2$) even when finer, practically meaningful cluster structure
    exists in the data — this follows directly from the silhouette formula in
    fact 7 (more clusters generally shrinks $b(i)$ for many points, lowering
    average $s(i)$ even when the finer split is real), illustrated with one
    concretely quoted, directly-fetched practitioner example
    (`https://builtin.com/data-science/elbow-method`, HTTP 200: "The silhouette
    score is maximum(0.68) for `K=2`, but that's not sufficient to select the
    optimal K"). This is a mathematical consequence of the formula plus one
    illustrative non-peer-reviewed example, not a general theorem with a
    peer-reviewed citation — presented at that level of confidence, not higher.
