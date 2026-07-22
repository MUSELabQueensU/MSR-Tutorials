# Mining Software Repositories, from zero

A hands-on series that takes you from never having opened a terminal to
reproducing RQ1 and RQ2 of this paper:

> M. Ouf, S. Noei, Z. Van Iterson, M. Guizani, and Y. Zou, "An Empirical
> Analysis of Community and Coding Patterns in OSS4SG vs. Conventional OSS,"
> ACM, New York, NY, USA, 2026, 13 pages.
> Replication package: https://doi.org/10.5281/zenodo.16337983

You need no prior experience with Python, git, APIs, or statistics. Each
notebook takes 45 to 75 minutes and checks your work as you go.

## Setup

```
./setup.sh
jupyter notebook notebooks/00-hello-jupyter.ipynb
```

`setup.sh` builds a Python environment on your internal disk and registers it
with Jupyter as **MSR Tutorials (Python 3.13)**. Pick that kernel inside every
notebook. The environment never lives on an external drive: exFAT volumes
cannot hold the symlinks a virtualenv needs.

## The series

| # | Notebook | What you leave with |
|---|---|---|
| 00 | Hello, Jupyter | You have run code, loaded research data, and drawn a figure. |
| 01 | What is a repository | Commits, branches, pull requests, issues, stars and forks, seen on a real project. |
| 02 | Your first API call | HTTP, JSON, status codes, tokens, and rate limits. |
| 03 | Commits through the API | Every field of a commit response, and which ones the paper consumes. |
| 04 | The repository object | Stars against forks against subscribers, mapped onto the paper's Table 3. |
| 05 | Pull requests and issues | Resolution time, merged against closed, and a one-click collector. |
| 06 | Cloning and reading history | `git clone`, `git log`, and why the paper mines clones instead of the API. |
| 07 | From log to table | A commit log parsed into a DataFrame, bots removed. |
| 08 | The filtering funnel | 1,039 projects reduced to 289, matching Table 1 step by step. |
| 09 | People cleaning and core | Identity resolution, and the core-contributor definition drawn as a Lorenz curve. |
| 10 | Join, leave, and quadrants | Retention ratio, the four stability profiles, sticky against magnetic. |
| 11 | Mann-Whitney and effect sizes | Why not a t-test, what a p-value is not, and Cliff's delta by hand. |
| 12 | Scott-Knott | Ranking six groups, and reading the resulting figure. |
| 13 | Time series and Soft-DTW | Core development ratio, dynamic time warping, and the four engagement patterns. |
| 14 | Redo RQ1 and RQ2 | The whole pipeline end to end, your numbers beside the published ones. |

Work through them in order, though you do not have to. Each notebook loads
what it needs from `data/sample/` and writes what it produces into
`data/derived/`, so none of them depends on a previous notebook having been
run, and none needs a previous notebook's kernel still running. You can open
notebook 12 on its own and it works.

## A GitHub token

Notebooks 02 to 05 talk to the GitHub API. Without a token you get 60 requests
an hour; with one you get 5,000. Notebook 02 walks you through creating a
read-only token and putting it in `.env`, which git ignores.

Every response the lessons need is also cached under `data/cache/`, so the
whole series runs with the network unplugged. No token is ever required.

## Layout

```
notebooks/   the lessons, in order
scripts/     the one-click programs each module builds up to
tutorial/    shared code: plot style, API helpers, exercise checks
data/        sample/ ships with the repo, derived/ is what you produce, cache/ holds API responses
figures/     figures you generate
specs/       what each notebook set out to teach
research/    the sources behind each notebook's claims, with every URL verified
drafts/      the plain-text source each notebook is built from
review/      execution screenshots and the build tooling
FINDINGS.md  46 findings: 45 against the paper and its artefacts, 1 of my own
BUILD_LOG.md how the series was built, and every number traced to its file
```

You do not need `specs/`, `research/`, `drafts/` or `review/` to work through
the lessons. They are there so you can check any claim a notebook makes.

## What ships in `data/sample/`

| File | Rows | What it is |
|---|---|---|
| `Active-` / `Inactive-` project info, four files | 1,039 | the catalogue before filtering, 422 OSS4SG and 617 OSS |
| `Filtered-OSS4SG-` / `Filtered-OSS-Project-Info.csv` | 193 / 90 | the study's own filtered output |
| `commits_with_churn.csv` | 44,286 | 21 projects with real churn and the study's core flags |
| `RQ2_commits_with_core.csv` | 19,467 | 4 projects, churn columns empty (notebook 07 explains why) |
| `join_leave_*.csv`, four files | 217 / 217 / 145 / 73 | per-project join and leave rates by life stage |
| `little-window-git-log.txt` | 497 records | a captured log so notebook 06 runs with no network |
| `colab_derived/` | 20 files | weekly core churn, cluster centroids and distributions, elbow scores |

`data/cache/` holds twelve real GitHub API responses, committed, so notebooks
02 to 05 run with the network unplugged and no token.

## Honesty about the data

The samples are real output from the study, and they do not always agree with
the published paper. Some of what you will find:

- The filtering funnel reaches 284 projects where the paper reports 289, and
  the reason is that the study's activity filter calls `datetime.now()`.
- The core-contributor definition in the paper names two different rules, and
  on these 21 projects they disagree about who is core in all 21.
- Two of the paper's 23 compared metrics are the same column.
- The clustering silhouette score does not reproduce.
- One claim about conventional OSS in the paper's Figure 5 is contradicted by
  the study's own weekly data.

Every one of these is worked through in the notebook where it lands, with both
numbers shown side by side and the cause named. None of them is smoothed over.
`BUILD_LOG.md` records all of them with the file and line that proves each.

That is not a defect in the lessons. Checking a number against its source and
reporting the disagreement instead of quietly adjusting one is the skill this
series exists to teach. The capstone ends in a table of eighteen quantities
where eleven match the paper, five are close with a named cause, and two
disagree.
