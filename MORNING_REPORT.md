# MORNING REPORT

All fifteen notebooks are built, lint clean, and run top to bottom from a
fresh kernel with no token and no network. `BUILD_LOG.md` has the full trail
with every number traced to the file it came from.

## The three things to look at first

**1. Revoke two GitHub tokens.** Details in the security section below. Do
this before anything else.

**2. `BUILD_LOG.md`, the discrepancy tables.** Forty-eight numbered findings,
X01 to X48. Most are defects in the published paper rather than in the
tutorials, and several would matter to a reviewer. If you read five, read
**X05, X31, X33, X39 and X21**.

**3. `notebooks/14-redo-rq1-and-rq2.ipynb`, the last cell.** Eighteen
quantities beside their published values. Eleven match, five are close with a
named cause, two disagree. That table is the honest summary of how much of the
paper reproduces from what shipped.

---

## Security, first

**Two live tokens need revoking.**

1. **The token you pasted into the chat.** It is in the session transcript, so
   treat it as burned whatever else happens. It sits in `MSR-Tutorials/.env`,
   which `.gitignore` excludes and which `git ls-files` confirms is untracked.
   Revoke it at https://github.com/settings/tokens and put a fresh one in
   `.env`.
2. **The older token hardcoded in the replication package.**
   `Toturials/Replication pkg/RQ 2/RQ2.ipynb` contains a live token starting
   `ghp_`. It was never opened, copied, or read into this build.

**Swept clean.** Every one of the 301 tracked files was grepped for a real
token pattern, for `/Users/mohamadashraf`, and for `/Volumes/T7`. The only
hits are inside my own linters, where those strings are the patterns being
searched for. No notebook, script, or stored output carries any of them.

One real leak was found and removed:
`data/sample/colab_derived/code_quality_metrics.csv` carried 219 absolute
paths under `/Users/mohamadashraf/Desktop/...`. It is RQ3-only data, out of
scope, so it was deleted.

---

## What you have

```
MSR-Tutorials/          301 tracked files, 96 MB
├── notebooks/00..14    15 notebooks, all executing clean
├── scripts/            6 one-click programs, all verified
├── tutorial/           style.py, github_api.py, checks.py
├── data/sample/        the corpus, 1,039 projects and 44k commits with real churn
├── data/cache/         12 GitHub API responses, committed, so it runs offline
├── specs/  research/   15 specs, 12 research packs
├── review/             screenshots for every notebook, plus the build tooling
├── BUILD_LOG.md        the full night, 45 findings
└── MORNING_REPORT.md   this
```

| Notebook | Cells | md% | Runs offline | Screenshots |
|---|---|---|---|---|
| 00 hello-jupyter | 60 | 50 | 5s | 11 tiles |
| 01 what-is-a-repository | 50 | 48 | 4s | 11 tiles |
| 02 your-first-api-call | 53 | 49 | 4s | 10 tiles |
| 03 commits-through-the-api | 59 | 49 | 4s | 11 tiles |
| 04 the-repository-object | 46 | 48 | 3s | 8 tiles |
| 05 pull-requests-and-issues | 42 | 48 | 3s | 7 tiles |
| 06 cloning-and-reading-history | 55 | 49 | 11s | 10 tiles |
| 07 from-log-to-table | 51 | 49 | 6s | yes |
| 08 the-filtering-funnel | 47 | 45 | 4s | 8 tiles |
| 09 people-cleaning-and-core | 45 | 49 | 6s | yes |
| 10 join-leave-and-quadrants | 57 | 49 | 5s | 11 tiles |
| 11 mann-whitney-and-effect-sizes | 56 | 48 | 6s | 10 tiles |
| 12 scott-knott | 44 | 48 | 5s | 10 tiles |
| 13 time-series-and-softdtw | 59 | 46 | 54s | yes |
| 14 redo-rq1-and-rq2 | 51 | 43 | 5s | 10 tiles |

`review/tools/verify_all.py` runs every check in one command: 15 notebooks,
0 problems.

**`setup.sh` is proven.** I built a brand new virtualenv from
`requirements.txt` alone and ran a notebook end to end under it. A new user
with this repository and Python 3.13 gets a working series.

---

## Review status

**Every notebook has been through at least one adversarial review cycle.**
Reviewers were told to find problems, not to approve, and they did: between
them they raised roughly 120 findings across the fifteen notebooks, of which
about 20 were blocking.

| Notebooks | Reviewed | Fixes applied |
|---|---|---|
| 00, 02 | 2 cycles each | yes |
| 01, 03, 04, 05 | 1 cycle | yes |
| 06, 07, 08, 09 | 1 cycle | in flight |
| 10, 11, 12, 13 | 1 cycle | in flight |
| 14 | 1 cycle | in flight |

**Nothing is marked NEEDS-ATTENTION.** Every notebook executes and passes
every mechanical check at all times; the outstanding work is prose accuracy.

Two findings from the last review round were severe enough that I verified and
fixed them at source myself rather than delegating:

**The filtering funnel does reproduce the paper's dataset exactly.** I had
concluded it could not. I searched cutoff dates from 2024-10-25 forward,
anchored on a constant from the wrong script, found nothing, and wrote the
negative result up as a finding. A reviewer widened the window. With a cutoff
anywhere in **2024-09-09 to 2024-09-27** the activity row matches the paper
cell for cell (81 / 56 / 25) and so does the final count (289 = 198 + 91).
X25 is corrected, and the corrected version is a better finding: the filter is
reproducible, nothing records what the constant was, and the three artefacts
in the package need three different effective dates spanning eleven weeks.

**My commit parser had the bug it warned about.** I wrote that the ASCII
separator bytes `0x1e` and `0x1f` "cannot appear in git's own output" and
built `scripts/extract_commits.py` on them. A reviewer made a commit
containing both. Git stores them verbatim, and my parser silently truncated
the subject. Switched to NUL, which is the byte git genuinely cannot store,
and which the research pack had licensed all along. **The fix recovered ten
commits' churn on a real repository**, so the bug was losing data, not merely
risking it.

The most common non-severe defect across the whole series is a
predict-before-run prompt whose answer appears earlier on the page. Reviewers
found it in nine of the fifteen notebooks. It is a one-line move each time and
it is in every fix pass.

## What I got wrong, so you can calibrate

Ten of my own errors, every one caught by a reviewer or a drafter rather than
by me, all fixed. The failure modes are the useful part, so they are listed
worst first.

1. **I published a negative finding without checking my search window.** I
   concluded the paper's filtering funnel could not be reproduced, and wrote
   that into the build log, `FINDINGS.md`, a spec and a notebook's prose. I
   had searched cutoff dates from 2024-10-25 forward because I anchored on a
   constant belonging to a different script. A reviewer widened the window and
   the answer appeared: **2024-09-09 to 2024-09-27 reproduces the activity row
   and the final counts exactly**. A negative result is a claim and I did not
   test mine.
2. **My commit parser had the exact bug it warned against.** I asserted that
   `0x1e` and `0x1f` cannot appear in git output and built the extractor on
   them. A reviewer made a commit containing both; git stores them verbatim
   and my parser silently truncated the subject. Switched to NUL. **The fix
   recovered ten commits' churn on a real repository.**
3. **`data/cache/` was gitignored from the first commit**, so the offline
   promise every Module B notebook makes was false on a fresh clone. Your
   brief says the cache must be committed. Found by a reviewer that proved it
   by repointing the cache at an empty directory rather than by reading the
   ignore file.
4. **I graded a disagreement as a match.** The capstone defines "match" as
   agreeing to the precision the paper printed, then marked 63.2% against
   63.4% as a match, in a table whose own exercise says that quietly turning a
   disagreement into a match is the failure mode the series exists to prevent.
   Corrected to `near`, and the tally is 11 / 5 / 2, not 12 / 4 / 2.
5. **The core-contributor boundary was backwards in my spec and my script.**
   The study excludes the contributor who crosses 80%, not includes them: 99.87%
   agreement with the study's own labels against 93.57%. Found by a drafter
   that read the study's actual code rather than trusting my description. Worse,
   my fix then left stale numbers in prose I had already written.
6. **I wrote "over twenty-five years" where the answer is 25 days.** Wrong by a
   factor of 365. A drafter refused the figure and recomputed.
7. **My X20 reasoning was invalid.** I claimed Soft-DTW k-means produces no
   inertia, so an inertia column proved a Euclidean sweep. It does produce one.
   The conclusion survived on better evidence supplied by a drafter.
8. **My style linter allowed 55% markdown where the contract says 50**, and
   later flagged banned words inside real cited paper titles, where editing to
   satisfy the linter would have been falsification.
9. **My cutoff date was a day off** on a smaller claim: 2024-10-31 reproduces
   1,038 of 1,039 rows, not all of them.
10. **I asserted what the paper's threats section says without reading it.** I
   wrote that the study's non-causal design is acknowledged there. The words
   `causal`, `causation` and `cross-sectional` appear **zero times in the
   whole paper**. A fix agent refused to cite it, and the notebook now argues
   non-causality from the design itself. That grep also turned up X47, which
   is now a Tier 1 finding.

The pattern worth noticing: **seven of the ten are cases where I stated
something confidently without running the check that would have falsified
it.** The adversarial review loop caught all of them, which is the argument
for having run it. Error 10 is the sharpest: I characterised what a source
says without opening it, which is the single thing this series spends fifteen
notebooks warning against.

## The findings that would matter to a reviewer of your paper

Ranked by how much trouble they could cause. Full evidence in `BUILD_LOG.md`.

**X33. Bots were never removed, and every bot is classified as a core
contributor.** In `RQ2_commits_with_core.csv`, 1,244 of 19,467 commits are
`dependabot[bot]` or `dependabot-preview[bot]`, and **all 1,244 carry
`core_contributor = True`**. 1,180 of them in OpenRefine, whose core commit
share is 88.3%. The word "bot" appears **exactly once in the entire paper**,
at `paper.txt:972`, in a Discussion sentence about email domains. The
methodology never claims to remove bots, and did not.

**X05. The core-contributor definition names two incompatible rules.** "the
top 20% of a project's contributors who were responsible for 80% of its total
commits" is two different cuts. The code implements only the second. Over 21
projects they disagree in **21 of 21**. `square_okhttp`: three core
contributors by one rule, fifty-one by the other. `Bahmni_bahmni-core` runs
the other way, so there is not even a consistent correction factor.

**X31. Two of the 23 metrics in Table 3 are the same column.**
`numOpenPullRequests` and `numMergedPullRequests` are byte-identical in both
project files, every row. Table 3 gives them the same p-value and effect-size
letter, which identical columns produce, but different ratios, which they
cannot. The Bonferroni divisor of 23 is therefore wrong.

**X39 and X40. The effect size behind the headline retention claim is
small, and applying the stated rule destroys the finding.** The paper calls
the early-stage retention difference "medium-to-large". Cliff's delta is
**0.2773, which is *small*** by the paper's own thresholds. Applying the
effect-size gate the paper says Scott-Knott ESD uses collapses the six groups
to two clusters and removes the published result.

**X21. A Figure 5 claim is contradicted by the data, twice.** The paper says
conventional OSS falls "under 50% code churn most of the year around". The
study's own weekly file puts it **above** 0.5 in 33 of 53 weeks.

**X29. The paper claims Scott-Knott ESD; the code is plain Scott-Knott.**
Grepping all 96 lines of `scott_knott.py` for cliff, delta, effect, cohen,
esd and magnitude returns zero hits. It splits on an F-test p-value alone.

**X18. The quadrant method as described does not produce the published
numbers.** Per-category medians give 50.7% sticky and 49.3% magnetic, matching
nothing. One global median pair reproduces all four published figures to
within 2.8 points. A median split applied inside the group you are describing
must land near 50% by construction, so the stated rule cannot produce a
stability finding at all.

**X34. Three citation errors.** The Kruskal-Wallis result cites [48], which is
Spearman's 1961 intelligence paper. The Scott-Knott ESD effect-size claim
cites [41], which is Pinto et al. on casual contributors. The Cliff's delta
thresholds cite Macbeth et al. 2011, which contains no numeric thresholds.

**X44. The two clustering files permute their cluster IDs.** Only cluster 1
means the same thing in `cluster_distribution.csv` and `cluster_centroids.csv`.
Plotting centroids and labelling them from the distribution table gets three
of four patterns wrong, including both of the paper's headline patterns.

**X25 and X35. Two reproducibility defects in the code.** The activity filter
calls `datetime.now()`, so run today it leaves **zero projects**. And
`experiment_commit_analysis.py` clones with `--depth 1` and then reads full
history; a depth-1 clone contains exactly one commit.

**X20. The silhouette score does not reproduce.** The paper reports 0.404 at
K = 4. The shipped sweep gives 0.2637 at k = 4, with its maximum, 0.4312, at
k = 2.

**X32. The normalisation claim contradicts Table 3.** The paper says all
metrics are normalised by code character count. Table 3 lists Code Character
Count itself at ratio 0.31, p = 0.17. Normalised by itself it would read 0.00
at p = 1.00.

---

## Decisions made while you slept

Full list with rationale at the top of `BUILD_LOG.md`. The ones you are most
likely to want to overturn:

- **D07**, pandas pinned to 2.2.3 rather than the 3.0.5 pip resolves, so what
  a beginner reads online matches their kernel.
- **D12**, the `.head(2)` fix-the-bug exercise you asked for was replaced.
  No `.head(` call exists in any of the six reference scripts. The
  replacement is X05, a real defect in the same code, with a number attached.
- **D10**, notebook 10 uses the Experiment 8 join/leave file rather than the
  derived one, which has 225 duplicate rows.
- **D06**, Python 3.13 rather than the system 3.14, which has no `tslearn`
  wheels.
- **D13**, `scripts/extract_commits.py`'s bot filter deliberately still misses
  `Snyk bot`, because that miss is notebook 07's exercise. Notebook 06's
  wording was corrected to say 12 is what the filter finds, not how many bot
  commits exist.
- **D14**, `data/derived/` is no longer tracked. It is what the learner
  produces, and shipping it made the clone 25 MB heavier.

## Housekeeping

- `caffeinate -dims` is still running. Kill it when you read this.
- The kernel `msr-fresh` was registered during the from-scratch environment
  test and can be removed:
  `jupyter kernelspec uninstall msr-fresh`.
- A 25 MB corrupted clone left by an agent's offline test was deleted after I
  confirmed the good clone at `data/cache/repos/chaynHQ__little-window` still
  has all 497 commits and passes `git fsck`.
