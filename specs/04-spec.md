# Spec — `04-the-repository-object.ipynb`

## Job

Read a repository's metadata and map it onto the paper's Table 3. This is
where the learner sees a published metrics table stop being abstract.

## Learning objectives

1. Name the fields of a repository response and what each counts.
2. Explain the watchers, stargazers and subscribers confusion correctly.
3. Choose between `pushed_at` and `updated_at` for an activity filter, and
   justify the choice.
4. Map each of the paper's 23 metrics to its source, or say it needs a clone.

## The three traps, all verified live in the research pack

**Watchers.** `watchers_count` mirrors `stargazers_count`. `subscribers_count`
is the real watch count and is absent from list-endpoint payloads. Four
repositories confirm it in `data/cache/`. The paper reports Subscriber Count,
which is the unambiguous field.

**`open_issues_count` includes pull requests.** Proved on `pallets/flask` in
the research pack: 10 = 3 open issues + 7 open pull requests. Every pull
request is also an issue, so any count of "issues" from this field is wrong
unless you subtract.

**`pushed_at` against `updated_at`.** `updated_at` moves when anything about
the repository changes, including a description edit. `pushed_at` moves on a
push. The research pack found `octocat/Hello-World` with `pushed_at` in August
2024 and `updated_at` on the day it was checked. The paper's filter is
"updated at least once in the last year", and notebook 08 shows the study's
code used `lastContribution`. The learner decides which field that corresponds
to and what the ambiguity costs.

## The Table 3 mapping

One row per metric from `research/paper-tables-verbatim.md`, 23 rows, each
naming the endpoint and field that supplies it or the reason it cannot come
from the API. Roughly a third need a clone or a second endpoint, and seeing
that is the point: a metrics table is a data-collection plan.

## Exercises, minimum three

1. Assert `watchers_count == stargazers_count` on all four cached
   repositories and assert `subscribers_count` differs. Failure message
   explains the legacy alias.
2. Compute open issues excluding pull requests for a cached repository and
   assert it is lower than `open_issues_count`. Failure message states every
   pull request is also an issue.
3. Given two cached repositories, assert which is more recently pushed using
   `pushed_at`, and show that `updated_at` gives a different ordering. Failure
   message names what each field actually tracks.

## Predict-before-run, minimum two

1. "Predict whether `open_issues_count` counts pull requests."
2. "`little-window` has 39 stars. Predict its `watchers_count`."

## Definition of done

Runs clean from a fresh kernel, no token, from cache, under 20 seconds.
Table 3 mapping rendered as a DataFrame with 23 rows. References cite the
GitHub REST documentation and the OpenAPI description.
