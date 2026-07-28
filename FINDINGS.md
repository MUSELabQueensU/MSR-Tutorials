# Findings against the ICSE 2026 paper

Forty-eight numbered findings from building this tutorial series. Forty-six
are discrepancies in the paper or its artefacts; two, X46 and X48, are bugs of
my own that are worth knowing about anyway.
Each was verified against a file on disk. `BUILD_LOG.md` carries the full
evidence and the session it was checked in; this file is the index, sorted by
what a reviewer would do about it.

The paper is Ouf, Noei, Van Iterson, Guizani and Zou, *An Empirical Analysis
of Community and Coding Patterns in OSS4SG vs. Conventional OSS*, 2026. Line
references are into the plain-text extraction of the paper, `paper.txt`.

Nothing here is a criticism of the result. Most of these are the ordinary
sediment of a large empirical study, and several are the kind of thing that
only shows up when somebody tries to rebuild the pipeline from the artefacts.
They are listed so you can decide which to fix, which to explain, and which to
leave.

---

## Tier 1 — a reviewer could challenge the finding

| # | What | Where |
|---|---|---|
| **X33** | 1,244 of 19,467 commits in the RQ2 sample are Dependabot, and **all 1,244 are flagged as core contributors**. The word "bot" appears once in the whole paper, at `paper.txt:972`, in a Discussion sentence about email domains. The methodology never claims bot removal and none happened before the 80% cut. | `RQ2_commits_with_core.csv` |
| **X05** | The core-contributor definition names two incompatible rules in one sentence: "the top 20% of a project's contributors who were responsible for 80% of its total commits" (`paper.txt:616-618`). The code implements only the second. Over 21 projects they disagree in **21 of 21**. `square_okhttp`: 3 core against 51. `Bahmni_bahmni-core` reverses the sign, 31 against 23. | `experiment_commit_analysis.py:267-276` |
| **X39** | The early-stage retention difference is described as "medium-to-large effect size" (`paper.txt:559-561`). Cliff's delta is **0.2773, which is *small*** by the paper's own thresholds at `paper.txt:277-278`. Cohen's d is 0.3064, also small. | computed from the shipped stage files |
| **X40** | Applying the effect-size rule the paper states for Scott-Knott ESD, separating only at medium or large, **collapses the six groups to two clusters and removes the published finding**. | as above |
| **X31** | Two of the 23 metrics compared in Table 3 are the **same column**. `numOpenPullRequests` and `numMergedPullRequests` are byte-identical in both project files, every row. Table 3 gives them the same p-value and effect letter, which identical columns produce, but different ratios, which they cannot. The Bonferroni divisor of 23 is therefore wrong. | both `Filtered-*-Project-Info.csv` |
| **X21** | Figure 5's claim that conventional OSS falls "under 50% code churn most of the year around" (`paper.txt:710-713`) is contradicted by the study's own weekly file, which puts it **above** 0.5 in 33 of 53 weeks, mean 0.5585. The OSS4SG half of the claim holds. | `weekly_core_ratio.csv` |
| **X18** | The quadrant thresholds are described as medians "per category" (`paper.txt:364-365`). Per-category medians give 50.7% sticky and 49.3% magnetic, reproducing nothing. One global median pair reproduces all four published figures within 2.8 points. A median split applied inside the group being described lands near 50% by construction, so the stated rule cannot yield a stability finding at all. | `join_leave_all_stages.csv` |
| **X29** | The paper calls the test "Scott-Knott-ESD" and says it "incorporates both statistical significance and effect size" (`paper.txt:394-397`). Grepping all 96 lines of `scott_knott.py` for cliff, delta, effect, cohen, esd and magnitude returns **zero hits**. It splits on an F-test p-value alone. | `scott_knott.py:28-52` |
| **X47** | The paper uses **causal verbs on cross-sectional results and never disclaims causation**. `causal`, `causation` and `cross-sectional` appear **zero times** in all 1,286 lines. The Threats to Validity section covers selection, identity resolution, normalisation and language coverage, and never says the design is observational. Meanwhile contribution (3) reads "We **demonstrate** that mission-driven goals **influence** engagement patterns", and five other passages use *shape*, *impact*, *drives* and *affects*. This is the cheapest of the forty-seven to fix: the results do not change, only the verbs. | `paper.txt:105, 114, 119, 198, 503, 947` |
| **X20** | The clustering silhouette does not reproduce. The paper reports 0.404 at K = 4; the shipped sweep gives **0.2637** at k = 4, with its maximum 0.4312 at k = 2. | `elbow_scores.csv` |

## Tier 2 — internal inconsistencies inside the paper

| # | What |
|---|---|
| **X34** | Three citation errors. The Kruskal-Wallis result cites [48], which is Spearman's 1961 intelligence paper. The Scott-Knott ESD effect-size claim cites [41], which is Pinto et al. on casual contributors. The Cliff's delta thresholds cite Macbeth et al. 2011, which contains no numeric thresholds; they trace to Romano et al. 2006. |
| **X32** | The paper says all metrics are normalised by code character count (`paper.txt:302-303`, `:1069`). Table 3 lists Code Character Count itself at ratio 0.31, p = 0.17. Normalised by itself it would read 0.00 at p = 1.00. |
| **X16** | Table 3's caption defines its last column as `(OSS4SG/OSS - 1)`, so the Core Contributor Count entry of 1.80 means 2.8 times. The prose (`paper.txt:493`) and the summary box (`:522`) both read the same 1.80 as "1.8 times higher". |
| **X14** | Table 4's early-OSS column disagrees with the paper's own prose. The prose says 27% and 11%; the table prints 26% and 10%. Computing from the source counts gives 26.9% and 10.6%, so **the prose is right and the table is wrong**. Early-stage Increasing is also printed as 18 where the data gives 17.3. |
| **X30** | The early-stage retention ratios "8%" and "3%" are **medians** (8.48%, 2.94%). The paper does not say which statistic it quotes. The means are 9.35% and 5.54%, which would have made the second figure 6%. |
| **X38** | The prose lists the five inclusion criteria with activity fifth and lifespan fourth (`paper.txt:207-211`); Table 1 lists them the other way round. No numerical effect, since the lifespan row removes zero, but "the fifth criterion" is ambiguous. |
| **X15** | `paper.txt:423` renders a readability metric as "Code-to-Comment Ratio"; the PDF prints "Comment-to-Code Ratio". |
| **X43** | Table 1's lifespan row shows zero removals only because it is applied last. Applied first it removes **132 projects**, and eight projects have a **negative** lifespan. |

## Tier 3 — the replication package cannot reproduce the paper

| # | What |
|---|---|
| **X25** | `isRepoActive()` calls `datetime.now()` (`repoScraping.py:751-761`), so the filter's answer depends on the day it runs. **Run today it leaves zero projects**, since the newest `lastContribution` in the catalogue is 2024-10-26. **Corrected 2026-07-27:** A cutoff between 2024-09-09 and 2024-09-27 produces the paper's activity row 81/56/25 and its final 289 = 198 + 91. This does not identify the date the study used. `is_active` bounds the window on one side only (`scripts/filter_projects.py:79`), so the survivor count is a monotone step function of the cutoff, falling from 295 at 2024-06-01 to 256 at 2025-06-01. Every total the sweep passes through is therefore reachable by some cutoff, and finding the one that reaches 289 is solving a monotone equation rather than recovering a parameter. A two-sided window would not repair the inference either: `lastContribution` is a single field frozen at scrape time and carries no information about whether a project was active on an earlier date. What stands is that nothing in the paper or the package records the constant, and that two artefacts in the same download match on **project names** under windows that do not overlap: the `Active`/`Inactive` split under 2024-10-27 to 2024-10-30, the `Filtered-*` lists under 2024-11-02 to 2024-11-28. |
| **X35** | `experiment_commit_analysis.py:130` clones with `--depth 1` and then reads full history. A depth-1 clone contains exactly one commit: tested, 1 against 497 for the same repository. |
| **X24** | The contributor criterion is applied to `numAuthenticatedContributors`, not `numContributors` (`repoScraping.py:1352`). Table 1's row label says only "< 10 Contributors". The two columns differ by 61 projects on the first step. |
| **X04** | `RQ2_commits_with_core.csv` has zero in `insertions`, `deletions` and `churn` on all 19,467 rows, confirmed with two independent parsers. Core Development Ratio cannot be computed from it. A trailing record separator in a `git log --numstat` format string produces exactly this, and I reproduced the bug and its symptom while writing `scripts/extract_commits.py`. Not proof of the cause. |
| **X44** | `cluster_distribution.csv` and `cluster_centroids.csv` **permute their cluster IDs**. Only cluster 1 means the same thing in both. Labelling the centroid plot from the distribution table mislabels three of four patterns, including both headline patterns. |
| **X09** | `experiment_temporal_clustering.py:494` defaults to `--n-clusters 2` where the paper reports K = 4. |
| **X12** | The RQ2 `README.md` advertises `core_contributor_threshold` and `target_series_length` as config keys. Neither is read; both are hardcoded. It also claims chi-square tests, seasonal decomposition and hierarchical clustering that no script implements. |
| **X36** | The paper describes identity resolution as "username and email normalization following Zhu and Wei". `merge_identities.py:21-31` strips whitespace and lowercases, nothing more. No Gmail dot removal, no `+tag` stripping. |
| **X08** | The paper segments life stages by age quartiles with a seven-year minimum (`paper.txt:375-380`). `recreate_experiment.py:59-88` uses fixed windows: early `[start, +7y)`, middle `[+7y, +10y)`, late `[+10y, +13y)`. |
| **X11** | `recreate_experiment.py:232-233` fits one global `MinMaxScaler` across the whole series matrix, normalising per timepoint rather than per series. tslearn's own scaler defaults to per-series. |
| **X10** | Two different medoid definitions across the package: distance-to-centroid in one script, sum-of-pairwise-distances in another. |
| **X06** | `BUFFER_MONTHS = 5` is applied as `timedelta(days=5 * 30)`, which is 150 days, not five calendar months. |
| **X07** | `scott_knott.py` computes the retention ratio into a column named `JoinRatio` and plots it labelled `Retention Ratio`. |
| **X37** | The shipped commit sample carries strict ISO-8601 dates, which is git's `%aI`. The extraction script formats with `%ad`. |

## Tier 4 — data quality in the shipped artefacts

| # | What |
|---|---|
| **X27** | `scratchfoundation_scratch-blocks` appears in the master commits file under **both** ecosystems: 1,969 commits labelled OSS and 1,968 labelled OSS4SG. One project, two labels. |
| **X41** | The same defect in `join_leave_all_stages.csv`: `scratch-blocks` appears once as `SG=1` and once as `SG=0` with identical rates. 217 rows describe 210 repositories, and `platform` appears twice within OSS4SG with *different* rates. |
| **X02** | `Filtered-OSS4SG-Project-Info.csv` has 193 rows but 186 unique names; seven repositories are duplicated. |
| **X19** | `join_leave_all_stages.csv` covers 217 projects, not the 289 the paper analyses, so the published percentages cannot be reached exactly from it. |
| **X22** | The derived `join_leave_rates.csv` has 435 rows but 210 unique repositories: 225 duplicates. |
| **X03** | The two filtered project files total 283 where the paper reports 289. |
| **X23** | `daily_commit_frequency.csv` is indexed over 366 days; the extraction script builds `range(1, 366)`, which is 365 and silently drops 29 February. |
| **X42** | The global medians land exactly on two projects, since 217 is odd. Switching `>` to `>=` moves OSS4SG sticky from 63.2% to 62.5%. |
| **X46** | Not a finding against the paper. My own extractor asserted that `0x1e` and `0x1f` cannot appear in git output and was built on them. Git stores both verbatim, and the parser silently truncated any subject containing one. Switched to NUL. Listed here because the same trap is available to anyone writing a `git log` parser. |
| **X48** | Not a finding against the paper. Three of my own notebooks shipped with unclosed `<details>` blocks, one of them with all three unclosed, which folds every cell after the first exercise behind a collapsed toggle. The notebooks still execute, so nothing but a reader notices. Now checked by the linter. |
| **X01, X13, X17, X26, X28, X45** | Smaller items: the brief's own description of the sample size, the absence of the `.head(2)` bug it referenced, the raw-versus-normalised metric caveat, filter-order attribution, a second confirmation of X21, and a gap in my own bot filter. See `BUILD_LOG.md`. |

---

## Where each is taught

Every finding below was verified by me against a file on disk this session.

Every finding in Tiers 1 to 3 appears in a notebook, worked through with both
numbers shown and the cause named:

| Notebook | Findings it teaches |
|---|---|
| 06 cloning and reading history | X04, X35 |
| 07 from log to table | X33, X36, X45 |
| 08 the filtering funnel | X24, X25, X26, X38, X43 |
| 09 people cleaning and core | X05, X33 |
| 10 join, leave and quadrants | X06, X07, X18, X19, X42 |
| 11 Mann-Whitney and effect sizes | X16, X17, X31, X32 |
| 12 Scott-Knott | X29, X30, X39, X40 |
| 13 time series and Soft-DTW | X08, X09, X11, X20, X21, X44 |
| 14 the capstone | the eighteen-row comparison table |
