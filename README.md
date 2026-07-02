# Mining Software Repositories, from zero

A hands-on series that takes you from never having opened a terminal to
reproducing RQ1 and RQ2 of this paper:

> M. Ouf, S. Noei, Z. Van Iterson, M. Guizani, and Y. Zou, "An Empirical
> Analysis of Community and Coding Patterns in OSS4SG vs. Conventional OSS,"
> in *Proc. 48th Int. Conf. on Software Engineering (ICSE)*, 2026.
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

Work through them in order. Each notebook writes what it produces into
`data/derived/`, and the next one reads from there, so you never need a
previous notebook's kernel still running.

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
research/    the sources behind each notebook's claims
review/      execution screenshots and build tooling
```

## Honesty about the data

The samples in `data/sample/` are real output from the study, and they do not
always match the published paper exactly. The two filtered project files hold
283 projects where the paper reports 289. The commit sample covers four
projects, and its churn columns are empty. Where a notebook cannot reach a
published number from the shipped sample, it says so and shows you both
figures rather than quietly adjusting one. `BUILD_LOG.md` lists every such gap.

That is not a defect in the lessons. Checking a number against its source, and
reporting the disagreement instead of smoothing it over, is the skill the
series is teaching.
