# MORNING REPORT

`BUILD_LOG.md` has the full trail with every number traced to its file.

## The three things to look at first

**1. Revoke two GitHub tokens.** Details below. Do this before anything else.

**2. `BUILD_LOG.md`, the discrepancy tables.** Thirty-four numbered findings,
X01 to X34, each pinned to a file and line. A dozen of them are defects in the
published paper rather than in the tutorials, and several would matter to a
reviewer. If you read five, read **X05, X18, X21, X31 and X33**.

**3. The two published claims that do not reproduce.** X20, the silhouette
score, and X21, the Figure 5 sentence about conventional OSS. Neither is a
tutorial bug. Both need your decision on how the notebooks should phrase them.

---

## Security, first

**Two live tokens need revoking.**

1. **The token you pasted into the chat.** It is in the session transcript, so
   treat it as burned whatever else happens. It currently sits in
   `MSR-Tutorials/.env`, which `.gitignore` excludes and which `git ls-files`
   confirms is untracked. Revoke it at https://github.com/settings/tokens and
   put a fresh one in `.env`.
2. **The older token hardcoded in the replication package.**
   `Toturials/Replication pkg/RQ 2/RQ2.ipynb` contains a live token starting
   `ghp_`. It was never opened, copied, or read into this build.

**Verified clean.** Every tracked file in `MSR-Tutorials/` was grepped for
`ghp_`, `github_pat_` and `/Users/mohamadashraf`. The only hits are in
`GOAL.md`, `BUILD_LOG.md` and this file, where the strings appear as the rule
being stated, not as data. The six reference scripts on the drive were also
grepped and contain no tokens.

One real leak was found and removed:
`data/sample/colab_derived/code_quality_metrics.csv` carried 219 absolute
paths under `/Users/mohamadashraf/Desktop/Projects/...` in a `path` column. It
is RQ3-only data, which is out of scope, so it was deleted rather than
scrubbed.

---

## What I got wrong, so you can check my work

Three of my own errors, all caught and fixed. I am listing them because you
should know the failure modes, not because they are still open.

1. **`data/cache/` was in `.gitignore` from the first commit.** Every Module B
   notebook promises it runs offline from cached responses, and on a fresh
   clone that promise was false. Your brief says the cache must be committed;
   I wrote the ignore file in the first five minutes and never checked it
   against that line. The notebook 02 reviewer caught it by repointing the
   cache directory at an empty folder and proving the failure. All 12 response
   files are now tracked.
2. **I wrote "over twenty-five years" where the answer is 25 days.** Three
   million commits at 5,000 requests an hour is 600 hours. My spec was wrong
   by a factor of 365. The notebook 03 drafter refused the figure, recomputed,
   and told me. Both specs corrected.
3. **My style linter allowed 55% markdown where the contract says 50.**
   Notebook 00 passed a lint it should have failed. Tightened, and 00 rebuilt
   to exactly 50%.

---

## Status

All 15 specs written. Eleven research packs complete, every URL verified.

| Notebook | Spec | Research | Draft | Lint | Executes offline | Reviewed | Screenshots |
|---|---|---|---|---|---|---|---|
| 00 hello-jupyter | yes | yes | yes | **clean** | **yes, 4.9s** | **2 cycles, applied** | 11 tiles |
| 01 what-is-a-repository | yes | yes | yes | **clean** | **yes, 8s** | pending | 11 tiles |
| 02 your-first-api-call | yes | yes | yes | **clean** | **yes, 5s** | **1 cycle, findings open** | 9 tiles |
| 03 commits-through-the-api | yes | yes | yes | **clean** | **yes, 4s** | pending | 11 tiles |
| 04 the-repository-object | yes | yes | yes | **clean** | **yes, 5s** | pending | 7 tiles |
| 05 pull-requests-and-issues | yes | yes | yes | **clean** | **yes** | pending | 6 tiles |
| 06 cloning-and-reading-history | yes | yes | drafting | | | | |
| 07 from-log-to-table | yes | in progress | | | | | |
| 08 the-filtering-funnel | yes | n/a | drafting | | | | |
| 09 people-cleaning-and-core | yes | yes | drafting | | | | |
| 10 join-leave-and-quadrants | yes | n/a | drafting | | | | |
| 11 mann-whitney-and-effect-sizes | yes | yes | drafting | | | | |
| 12 scott-knott | yes | yes | drafting | | | | |
| 13 time-series-and-softdtw | yes | yes | drafting | | | | |
| 14 redo-rq1-and-rq2 | yes | n/a | drafting | | | | |

Every notebook that exists runs top to bottom from a fresh kernel **with
`.env` renamed away**, so no token and no network. That was the riskiest
requirement in the brief and it holds.

---

## The analysis code is finished and verified

Six one-click scripts, all runnable, all checked against something external.

| Script | Verified against |
|---|---|
| `filter_projects.py` | reproduces the study's own filtered OSS file **project for project, 90 of 90**. OSS4SG differs by one repository, `getodk/build` |
| `join_leave.py` | OSS4SG sticky 63.2% against published 63.4%; Stable 59.7% against 60% |
| `stats_tests.py` | Cliff's delta **verified exact against brute force**, five trials, agreement to 1e-12 |
| `core_contributors.py` | recomputed core flag agrees with the study's own on 93.6% of 44,286 commits |
| `extract_commits.py` | 497 commits from a real clone, churn median 5, max 18,598 |
| `collect_github_data.py` | runs offline from cache with no token |

Scott-Knott, run separately, **reproduces all six of the paper's cluster
assignments exactly**. That is the cleanest replication in the build.

---

## Two blockers in the brief that turned out to be solvable

**The pre-filter dataset exists.** The brief implied only the filtered 283
projects were available. All 1,039 are on the drive, split across four
`Active-`/`Inactive-` files in `Cleane version for one drive and github./Datasets/`.
235 + 187 = 422 OSS4SG, 170 + 447 = 617 OSS. Copied in, and notebook 08 now
runs the funnel forwards on the real catalogue instead of only checking the
paper's arithmetic.

**The churn problem is solved.** `RQ2_commits_with_core.csv` has zero in every
churn column, which would have made the Core Development Ratio impossible.
`df_all_commits_with_stats_clean.csv` (202 MB, 869,962 commits) has real
churn, real core flags and per-project stability labels. A balanced
21-project, 44,286-commit sample was extracted to
`data/sample/commits_with_churn.csv` (10 MB). **Its selection is biased and
the notebooks say so**: projects with a core commit share at or below 0.05 or
at or above 0.99 were dropped as degenerate, so it over-represents projects
with a healthy core.

---

## The findings that would matter to a reviewer

Ranked by how much trouble they could cause. Full evidence in `BUILD_LOG.md`.

**X33. Bots were never removed before core classification.** In
`RQ2_commits_with_core.csv`, 1,244 of 19,467 commits are from
`dependabot[bot]` or `dependabot-preview[bot]`, and **all 1,244 are flagged
`core_contributor = True`**. 1,180 of them in OpenRefine, whose core commit
share is 88.3%. A dependency-bumping robot is counted among the people who
carry the project. The methodology describes bot removal; this file shows none
happened before the 80% cut.

**X05. The paper's core-contributor definition names two incompatible rules.**
"the top 20% of a project's contributors who were responsible for 80% of its
total commits" is two different cuts. The code implements only the second. Run
over 21 projects they disagree in **21 of 21**. `square_okhttp`: four core
contributors by the 80% rule, fifty-one by the top-20% rule. `Bahmni_bahmni-core`
runs the other way, so there is not even a consistent correction factor.

**X31. Two of the 23 metrics in Table 3 are the same column.**
`numOpenPullRequests` and `numMergedPullRequests` are byte-identical in both
project files, every row. Table 3 gives them the same p-value and effect-size
letter, which identical columns would produce, but different ratios, which
they cannot. The Bonferroni divisor of 23 is therefore wrong.

**X18. The quadrant method as described does not produce the published
numbers.** The paper says thresholds are medians "per category". Per-category
medians give 50.7% sticky and 49.3% magnetic, matching nothing. One global
median pair reproduces all four published figures to within 2.8 points.

**X21. A Figure 5 claim is contradicted by the data, twice.** The paper says
conventional OSS falls "under 50% code churn most of the year around". The
study's own weekly file puts it **above** 0.5 in 33 of 53 weeks. An
independent computation from the 21-project sample agrees in direction.

**X20. The silhouette score does not reproduce.** The paper reports 0.404 at
K = 4. The shipped elbow sweep gives 0.2637 at k = 4, and its maximum is
0.4312 at k = 2.

**X34. Three citation errors.** The Kruskal-Wallis result cites [48], which is
Spearman's 1961 intelligence paper. The Scott-Knott ESD effect-size claim
cites [41], which is Pinto et al. on casual contributors. The Cliff's delta
thresholds cite Macbeth et al. 2011, which a research agent read in full and
reports contains no numeric thresholds.

**X29. The paper claims Scott-Knott ESD; the code is plain Scott-Knott.**
Grepping all 96 lines of `scott_knott.py` for cliff, delta, effect, cohen, esd
and magnitude returns zero hits. It splits on an F-test p-value alone.

**X25. The activity filter is not reproducible by construction.**
`isRepoActive()` calls `datetime.now()`, so the answer depends on the day the
script runs. That is the whole residual gap between my 284 and the published
289. Notebook 08 makes the learner replace it with a fixed cutoff and watch it
become deterministic.

**X32. The normalisation claim contradicts Table 3.** The paper says all
metrics are normalised by code character count. Table 3 lists Code Character
Count itself with ratio 0.31 at p = 0.17. If it were normalised by itself that
row would read 0.00 at p = 1.00.

---

## Decisions made while you slept

Full list with rationale at the top of `BUILD_LOG.md`. The ones you are most
likely to want to overturn:

- **D07**, pandas pinned to 2.2.3 rather than the 3.0.5 pip resolves by
  default, so what a beginner reads online matches their kernel.
- **D12**, the `.head(2)` fix-the-bug exercise you asked for was replaced.
  No `.head(` call exists in any of the six reference scripts. The
  replacement is X05, which is a real defect in the same code.
- **D10**, notebook 10 uses the Experiment 8 join/leave file rather than the
  derived one, which has 225 duplicate rows.
- **D06**, Python 3.13 rather than the system 3.14, which has no `tslearn`
  wheels.

---

## Open items

Filled in at the end of the run.
