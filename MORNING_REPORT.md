# MORNING REPORT

Written incrementally through the night. `BUILD_LOG.md` has the full trail.

## The three things to look at first

1. **Revoke two GitHub tokens.** Details in the security section below. Do
   this before anything else.
2. **`BUILD_LOG.md`, the discrepancy tables.** Twenty-eight numbered findings,
   X01 to X28, each pinned to a file and line. Several are defects in the
   published paper, not in the tutorials. Read X18, X20, X21, X24 and X25
   first; those five change what the notebooks can claim.
3. **The two published claims that do not reproduce**, X20 and X21. Both are
   in RQ2. One is the silhouette score, one is the Figure 5 sentence about
   conventional OSS. Neither is a tutorial bug and both need your decision on
   how the notebooks should phrase them.

## Security, do this first

**Two live tokens need revoking.**

1. **The token you pasted into the chat.** It is in the session transcript, so
   treat it as burned regardless of what else happens. It is currently in
   `MSR-Tutorials/.env`, which `.gitignore` excludes and which was verified
   untracked by `git ls-files`. Revoke it at
   https://github.com/settings/tokens and put a fresh one in `.env`.
2. **The older token hardcoded in the replication package.**
   `Toturials/Replication pkg/RQ 2/RQ2.ipynb` contains a live token starting
   `ghp_`. It was never opened, copied, or read into this build. Revoke it too.

Verified clean: every file in `MSR-Tutorials/` was grepped for `ghp_`,
`github_pat_` and `/Users/mohamadashraf`. The only hit anywhere is `.env`,
which is untracked. The six reference scripts on the drive were also grepped
and contain no tokens.

## Status

See the notebook table below, updated as each one passes review.

All 15 specs are written. Six research packs are complete and URL-verified.

| Notebook | Spec | Research | Draft | Executes | Reviewed | Screenshots |
|---|---|---|---|---|---|---|
| 00 hello-jupyter | yes | yes | yes | **clean, 4.9s** | cycle 1 done, fixing | `review/screenshots/00/` |
| 01 what-is-a-repository | yes | yes | drafting | | | |
| 02 your-first-api-call | yes | yes | yes | **clean, 5s, no token** | in review | `review/screenshots/02/` |
| 03 commits-through-the-api | yes | yes | drafting | | | |
| 04 the-repository-object | yes | yes | drafting | | | |
| 05 pull-requests-and-issues | yes | yes | drafting | | | |
| 06 cloning-and-reading-history | yes | researching | | | | |
| 07 from-log-to-table | yes | researching | | | | |
| 08 the-filtering-funnel | yes | n/a | | | | |
| 09 people-cleaning-and-core | yes | researching | | | | |
| 10 join-leave-and-quadrants | yes | n/a | | | | |
| 11 mann-whitney-and-effect-sizes | yes | researching | | | | |
| 12 scott-knott | yes | researching | | | | |
| 13 time-series-and-softdtw | yes | researching | | | | |
| 14 redo-rq1-and-rq2 | yes | n/a | | | | |

## The analysis code is already done and verified

Five one-click scripts exist, run, and reproduce published numbers. These are
the parts I was least sure would work, and they all landed.

| Script | Verified against |
|---|---|
| `scripts/filter_projects.py` | reproduces the study's own filtered OSS file **project for project, 90 of 90**; OSS4SG differs by one repository |
| `scripts/join_leave.py` | OSS4SG sticky 63.2% against published 63.4%, Stable 59.7% against 60% |
| `scripts/stats_tests.py` | Cliff's delta **verified exact against brute force**; three popularity rows of Table 3 reproduce on significance and effect size |
| `scripts/core_contributors.py` | recomputed core flag agrees with the study's own on 93.6% of 44,286 commits |
| `scripts/collect_github_data.py` | runs offline from cache with no token, degrades with one line |

Scott-Knott, run separately, **reproduces all six of the paper's cluster
assignments exactly**. That is the cleanest replication in the build.

## What changed about the data while you slept

Two things that were listed as blockers in the brief turned out to be
solvable, and both required finding files the brief did not mention.

**The pre-filter dataset exists.** The brief implied only the filtered 283
projects were available. The full 1,039 are on the drive, split across four
`Active-`/`Inactive-` files in
`Cleane version for one drive and github./Datasets/`. 235 + 187 = 422 OSS4SG,
170 + 447 = 617 OSS. They are now in `data/sample/` and notebook 08 runs the
funnel forwards on the real catalogue instead of only checking the paper's
arithmetic.

**The churn problem is solved.** `RQ2_commits_with_core.csv` has zero in every
churn column, which would have made the Core Development Ratio impossible.
`df_all_commits_with_stats_clean.csv` (202 MB, 869,962 commits) has real
churn, real core flags and per-project stability labels. A balanced 21-project,
44,286-commit sample was extracted to `data/sample/commits_with_churn.csv`
(10 MB). Selection method and its bias are documented in `BUILD_LOG.md`.

## Decisions made while you slept

The full list with rationale is at the top of `BUILD_LOG.md`. The ones you are
most likely to want to overturn:

- **D07**, pandas pinned to 2.2.3 rather than the 3.0.5 pip resolves by
  default, so that what a beginner reads online matches their kernel.
- **D12**, the `.head(2)` fix-the-bug exercise you asked for was replaced. No
  `.head(` call exists anywhere in the six reference scripts. The replacement
  is X05, a real contradiction between the paper's stated core-contributor
  definition and the definition its own code implements.
- **D10**, notebook 10 uses the Experiment 8 join/leave file rather than the
  derived one, which has 225 duplicate rows.

## Open items

Filled in at the end of the run.
