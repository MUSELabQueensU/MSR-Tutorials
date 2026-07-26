#%% md
# 05. Pull requests and issues

The `state` field on a pull request takes two values, `open` and `closed`, while a pull
request has three outcomes: still open, merged, or closed without a merge. Only the
`merged_at` timestamp separates the last two.

The issues endpoint compounds the ambiguity: a request for a repository's issues returns
pull requests alongside them, so any issue count taken from the raw response is too high by
a project-specific margin.

Average PR Resolution Time, a row in Table 3 of the paper [1], is never defined there. Three
defensible formulas are computed below, and the median moves from 4.15 days to 8.10 days
with no underlying data changing.

The final section covers `scripts/collect_github_data.py`, which runs the four calls of
Module B over an arbitrary list of repositories, caches each response, paces successive
requests, and falls back to the cache when no token is present.

## What is on disk

Pull requests and issues for `philc/vimium` and `chaynHQ/little-window` are cached under
`../data/cache/`, 50 of each, captured on 2026-07-27 with `state=all` and `per_page=50`.
Fifty items is one page rather than a census: these are the 50 most recently created of each
kind, sufficient to demonstrate every mechanism here and insufficient to characterise either
project. Retrieving every page requires the `Link` header that notebook 03 applied to
commits, and the rules are the same for every list endpoint GitHub serves [8].

#%% code
import sys

sys.path.insert(0, "..")

import pandas as pd

from tutorial.github_api import get, get_token, offline_banner
from tutorial.checks import check, close_to

offline_banner(get_token())

#%% md
## The list endpoint

`GET /repos/{owner}/{repo}/pulls` accepts `state`, which defaults to `open`. That default
omits every pull request the project has finished, so a metric built on it describes a
backlog rather than completed work.

The next cell returns 50 items and reports 36 keys on the first, then tests six field names
against that item.

#%% code
vimium_pulls, source = get(
    "/repos/philc/vimium/pulls",
    params={"state": "all", "per_page": 50, "page": 1},
)

print(f"{len(vimium_pulls)} pull requests from {source}")
print(f"{len(vimium_pulls[0])} keys on one of them")

#%% code
wanted = ["merged", "additions", "deletions", "changed_files", "commits", "review_comments"]
print("absent from the list response:", [f for f in wanted if f not in vimium_pulls[0]])

#%% md
All six are absent. The list response carries 36 keys; twelve further fields exist only on
`GET /repos/{owner}/{repo}/pulls/{number}`, the single-pull-request endpoint. A collector
restricted to the list endpoint cannot compute code churn and cannot read the `merged`
boolean.

## Predict before running

State the value of `state` for a pull request merged last week, and the full set of distinct
values `state` takes across the 100 cached pull requests of these two repositories. Record
both before running the next cell.

#%% code
little_pulls, _ = get(
    "/repos/chaynHQ/little-window/pulls",
    params={"state": "all", "per_page": 50, "page": 1},
)

print(sorted({p["state"] for p in vimium_pulls + little_pulls}))

#%% md
Two values across 100 pull requests, and the field specification admits no others: "State of
this Pull Request. Either `open` or `closed`" [2]. A merged pull request and a rejected one
both read `closed`.

Merged is therefore not a state but a timestamp. A merged pull request is `state: "closed"`
with a non-null `merged_at`; a rejected one is `state: "closed"` with `merged_at: null`.
Nothing else in the list response separates them.

Three pull requests from `vimium` show the pattern.

#%% code
by_number = {p["number"]: p for p in vimium_pulls}

for number in [4935, 4933, 4928]:
    p = by_number[number]
    print(f"#{number}  state={p['state']:<7} created={p['created_at']}")
    print(f"        closed_at={str(p['closed_at']):<21} merged_at={p['merged_at']}")

#%% md
#4935 is open, so both timestamps are null. #4933 was merged, and `closed_at` and
`merged_at` carry the identical instant, `2026-07-23T05:08:19Z`, because merging is itself
the closing action. #4928 was closed with a real `closed_at` and a null `merged_at`, and
that null is permanent: a rejected pull request never acquires a merge time.

The classification below operates on the list endpoint, where the `merged` boolean is
absent.

#%% code
def categorise(pulls):
    """Split pull requests into the three fates state alone cannot express."""
    merged = [p for p in pulls if p["merged_at"] is not None]
    closed_unmerged = [p for p in pulls if p["state"] == "closed" and p["merged_at"] is None]
    still_open = [p for p in pulls if p["state"] == "open"]
    return {"open": len(still_open), "closed, unmerged": len(closed_unmerged),
            "merged": len(merged)}

#%% code
fates = pd.DataFrame(
    {"philc/vimium": categorise(vimium_pulls), "chaynHQ/little-window": categorise(little_pulls)}
)
fates.loc["total"] = fates.sum()
fates

#%% md
`vimium` splits into 26 open, 17 closed and unmerged, and 7 merged. Reporting its 24 closed
pull requests as finished work credits the project with 17 changes that never landed.

`little-window` splits into 47, 3 and 0. Zero merged pull requests among the 50 most
recently created is not a cache error. The project is archived and its remaining traffic is
automated dependency updates that will not be reviewed, yet its `state` column alone would
describe it as 94 percent open.

### Exercise 1

Count `vimium`'s merged and closed-unmerged pull requests separately and assert both counts.
The two conditions must test different fields.

#%% code
merged_count = sum(1 for p in vimium_pulls if p["merged_at"] is not None)
rejected_count = sum(1 for p in vimium_pulls if p["state"] == "closed" and p["merged_at"] is None)

check(
    merged_count == 7 and rejected_count == 17,
    "Of vimium's 50 cached pull requests, 24 are closed: 7 merged and 17 not. If you got "
    "24 and 0 you filtered on state alone, which cannot separate them, because state says "
    "'closed' for both. If you got 0 merged you tested state == 'merged', a value the API "
    "never returns. If you got 7 and 43 your second condition dropped the state check and "
    "counted open pull requests as rejected.",
)

#%% md
<details><summary>Solution</summary>

```python
merged_count = sum(1 for p in vimium_pulls if p["merged_at"] is not None)
rejected_count = sum(1 for p in vimium_pulls if p["state"] == "closed" and p["merged_at"] is None)
```

The merged test requires no state check: a pull request cannot carry a `merged_at` and
remain open. The rejected test requires both conditions, otherwise every open pull request
enters the count.

</details>

### If you see this

```
KeyError: 'merged'
```

the list response was queried for a field that exists only on the single-pull-request
response. The twelve fields in that group are `additions`, `changed_files`, `comments`,
`commits`, `deletions`, `maintainer_can_modify`, `mergeable`, `mergeable_state`, `merged`,
`merged_by`, `rebaseable` and `review_comments` [2]. Retrieving them costs one extra call
per pull request, so a project with a few thousand pull requests spends a few thousand calls
against an hourly budget of 5,000 [3]. The test `merged_at is not None` answers the merged
question at no additional cost.

## Every pull request is an issue

The next cell requests one page of 50 issue items from both repositories with `state=all`.
Predict how many of `vimium`'s 50 carry a `pull_request` key and how many of
`little-window`'s 50 do, and record both numbers before running it.

GitHub's documentation states the mechanism without stating the consequence: "GitHub's REST
API considers every pull request an issue, but not every issue is a pull request. For this
reason, 'Issues' endpoints may return both issues and pull requests in the response. You can
identify pull requests by the `pull_request` key" [4].

#%% code
issue_pages = {
    name: get(f"/repos/{name}/issues", params={"state": "all", "per_page": 50, "page": 1})[0]
    for name in ["philc/vimium", "chaynHQ/little-window"]
}

for name, items in issue_pages.items():
    pull_requests = [i for i in items if "pull_request" in i]
    print(f"{name:<24} {len(items)} items, {len(pull_requests)} with a pull_request key, "
          f"{len(items) - len(pull_requests)} without")

#%% md
On `vimium`, 13 of 50. On `little-window`, 49 of 50. Counting the raw response as issues is
wrong for both projects, by 35 percent on the first and by a factor of 50 on the second, and
neither response signals the error.

The discriminator is the presence of the key, not its value. GitHub omits `pull_request`
entirely on a plain issue rather than setting it to null, so `"pull_request" in item` is the
correct test and `item["pull_request"] is None` raises. Where the key is present, it holds a
small object.

#%% code
sample = next(i for i in issue_pages["philc/vimium"] if "pull_request" in i)

print("issue number:", sample["number"])
print("pull_request keys:", sorted(sample["pull_request"]))
print("merged_at inside it:", sample["pull_request"]["merged_at"])

#%% md
The nested object carries `merged_at`, so merge status is available from the issues listing
without a second call.

The same documentation page adds a warning: "the `id` of a pull request returned from
'Issues' endpoints will be an *issue id*" [4]. Joining a table of issues to a table of pull
requests on `id` matches no rows. Join on `number`, the value both endpoints agree on.

### Exercise 2

Filter the pull requests out of `vimium`'s cached issues and assert the difference between
the two counts.

#%% code
vimium_issues = issue_pages["philc/vimium"]
issues_only = [i for i in vimium_issues if "pull_request" not in i]
difference = len(vimium_issues) - len(issues_only)

check(
    len(issues_only) == 37 and difference == 13,
    "The issues endpoint returned 50 items for vimium, of which 13 carry a pull_request "
    "key, leaving 37 issues. Getting 50 and 0 means the filter never fired: check that you "
    "tested for the key's presence with `not in`, and not for a value with "
    "`i['pull_request'] is None`, which raises KeyError on the first plain issue it meets.",
)

#%% md
<details><summary>Solution</summary>

```python
issues_only = [i for i in vimium_issues if "pull_request" not in i]
difference = len(vimium_issues) - len(issues_only)
```

Table 3 reports Open Issue Count and Closed Issue Count as metrics separate from the pull
request counts [1], which is meaningful only if this filter was applied before counting. The
same filter belongs in front of every issue metric in that table.

</details>

## Three comment types, and where the counts live

Issues carry a `comments` integer. Pull requests on the list endpoint do not. The next cell
checks both against the responses already loaded.

#%% code
print("'comments' on an issue item:", "comments" in vimium_issues[0])
print("'comments' on a pull item:  ", "comments" in vimium_pulls[0])
print("comment urls on a pull item:", [k for k in vimium_pulls[0] if "comment" in k])

conversation = [i["comments"] for i in vimium_issues]
print(f"conversation comments across 50 issue items: {sum(conversation)}, "
      f"most on one: {max(conversation)}")

#%% md
Forty comments across the 50 items, 18 of them on a single item. That integer counts one of
three kinds of comment, and the names do not indicate which.

Review comments, from `/pulls/{number}/comments`, are anchored to a line of the diff during
a review. Issue comments, from `/issues/{number}/comments`, are the conversation tab, and
they exist on pull requests as well because a pull request is an issue [5]. Commit comments,
from `/commits/{sha}/comments`, attach to a raw commit and require no pull request [6].
Which of the three the `comments` integer counts is not stated on the page documenting issue
comments [5], and this cache cannot settle it, because the list response carries no
`review_comments` counter to compare against. Confirm it on the single-pull-request
response, which returns `comments` and `review_comments` side by side, before resting a
metric on it.

Three endpoints, three objects, one shared word. The ambiguity in the next metric originates
in the paper rather than in GitHub.

## Resolution time is a decision

Table 3 reports Average PR Resolution Time with p = 0.00, effect size S, and a ratio of
-0.31 [1]. The paper names the metric and never defines it. An exhaustive search of
`paper.txt` located the label in the table and no formula anywhere; the replication package
lists the metric name without a formula.

The formula is therefore a choice, and three choices are defensible.

Rule A counts every closed pull request as `closed_at - created_at`. Rule B counts merged
pull requests only, as `merged_at - created_at`, measuring how quickly accepted work is
accepted. Rule C counts every closed pull request except those still marked draft, on the
argument that a draft is not soliciting review.

Parse the timestamps once.

#%% code
closed = pd.DataFrame(
    [
        {"number": p["number"], "draft": p["draft"], "created_at": p["created_at"],
         "closed_at": p["closed_at"], "merged_at": p["merged_at"]}
        for p in vimium_pulls
        if p["state"] == "closed"
    ]
)
for column in ["created_at", "closed_at", "merged_at"]:
    closed[column] = pd.to_datetime(closed[column], format="ISO8601", utc=True)

closed["days"] = (closed["closed_at"] - closed["created_at"]).dt.total_seconds() / 86400
print(f"{len(closed)} closed pull requests, {closed['draft'].sum()} of them still marked draft")

#%% md
Twenty four closed pull requests. The three rules follow, each reporting its own population
before the comparison.

#%% code
rule_a = closed["days"]
print(f"A, every closed PR:     n={len(rule_a):>2}  median {rule_a.median():.2f} days")

#%% code
merged = closed[closed["merged_at"].notna()].copy()
merged["days"] = (merged["merged_at"] - merged["created_at"]).dt.total_seconds() / 86400
rule_b = merged["days"]
print(f"B, merged PRs only:     n={len(rule_b):>2}  median {rule_b.median():.2f} days")

#%% code
rule_c = closed.loc[~closed["draft"], "days"]
dropped = closed.loc[closed["draft"], "days"]
print(f"C, closed, no drafts:   n={len(rule_c):>2}  median {rule_c.median():.2f} days")
print(f"   the one draft dropped had lasted {dropped.iloc[0] * 24:.1f} hours")

#%% md
Three rules, one repository, one page of data, and the answer ranges from 4.15 days to 8.10
days. The means and the maxima, placed beside the medians, carry information the medians
suppress.

#%% code
spread = pd.DataFrame(
    {"rule": ["A every closed PR", "B merged only", "C closed, no drafts"],
     "n": [len(rule_a), len(rule_b), len(rule_c)],
     "median_days": [rule_a.median(), rule_b.median(), rule_c.median()],
     "mean_days": [rule_a.mean(), rule_b.mean(), rule_c.mean()],
     "max_days": [rule_a.max(), rule_b.max(), rule_c.max()]}
)
spread.round(2)

#%% md
The medians differ by a factor of 1.95 between rule B and rule C, 8.10 divided by 4.15. The
means are 40.90, 22.87 and 42.67 days, between five and seven times their own medians, and
the `max_days` column accounts for the difference: one pull request in this set remained
open for 322 days before being closed. A published "average resolution time" is
uninterpretable without knowing whether it is a mean or a median, and Table 3's row label
states only "Average".

Rule B is faster because merged pull requests are the ones a maintainer accepted. Rule C is
slower than rule A because the single draft in this set lasted 1.7 hours, and removing a
fast case raises the median of the remainder. Neither effect is a defect. Both are the
formula determining the result.

Publishing this metric honestly requires stating the rule beside the number. The paper does
not, so any replication of that row must guess which of these three rows to compare against.

Two further questions underlie all three rules. A draft that became ready for review carries
no `ready_for_review_at` field, so timing from the moment review was requested requires
reconstructing that instant from the Timeline Events API. A pull request that was closed,
reopened and closed again carries only the final `closed_at`, so its elapsed time includes
the dormant interval without recording it.

### Exercise 3

Assert that two of the three rules give different medians, and by how much.

#%% code
gap = rule_c.median() - rule_b.median()

close_to(
    gap,
    3.95,
    0.01,
    "Rule B (merged only) gives a median of 4.15 days and rule C (closed, excluding "
    "drafts) gives 8.10, a gap of 3.95 days off the same cached page of 50. If you got 0.0 "
    "you subtracted a median from itself. If you got about 1.98 you used rule A, which sits "
    "between the two at 6.13 days. The paper does not say which rule produced its number, "
    "so this gap is the size of the ambiguity, not an error in anyone's code.",
)

#%% md
<details><summary>Solution</summary>

```python
gap = rule_c.median() - rule_b.median()
```

Subtracting medians rather than taking the median of the differences is deliberate: the two
rules are computed over different populations, seven pull requests and twenty three, so no
pairing exists to difference.

</details>

### If you see this

```
TypeError: unsupported operand type(s) for -: 'str' and 'str'
```

two timestamps that are still strings were subtracted. GitHub returns ISO 8601 text rather
than datetimes, and `json.loads` does not convert it. `pd.to_datetime(series,
format="ISO8601", utc=True)` parses the column and tolerates the nulls that open pull
requests carry in `closed_at`. Passing `format="ISO8601"` rather than letting pandas infer
the format keeps the parse deterministic across pandas versions.

The remaining problem is applying these mechanisms to more than two repositories without
manual supervision.

## The collector

Four calls per repository, issued by hand, is the procedure this module has followed since
notebook 02. `scripts/collect_github_data.py` performs the same four calls with the
additions a real collection run requires: it caches every response under `data/cache/` using
the filenames `tutorial/github_api.py` reads, waits half a second between calls, and pauses
once `x-ratelimit-remaining` reaches 50 or anything under it. Given `--refresh` and a token
it also sends the stored ETag for a URL it already holds, so an unchanged response returns
as a 304. Without `--refresh` the cached file answers and returns before that branch is
reached, which is the case for every run these lessons make.

Pacing, the ETag and the rate-limit pause serve politeness rather than correctness. The
unauthenticated budget is 60 requests an hour and the authenticated budget is 5,000 [3].
Four calls each for the paper's 289 surviving projects is 1,156 requests, which fits inside
one authenticated hour and takes a little over nineteen hours at 60 an hour.

The next cell prints the two constants that govern the collector's request behaviour.

#%% code
from scripts.collect_github_data import (
    PACE_SECONDS, RATE_LIMIT_FLOOR, collect, collect_repository
)

print(f"pace: {PACE_SECONDS}s per call, pause below {RATE_LIMIT_FLOOR} remaining")
print(collect.__doc__.splitlines()[0])

#%% md
Run the collector on two repositories. All eight calls are already cached, so the source
column reads `cache` in all eight rows and the elapsed time prints at about a hundredth of a
second.

With a token and an empty cache the same call issues eight network requests with a half
second pause after each, adding at least four seconds of deliberate waiting to the
round-trip cost. Without a token it prints one line reporting cache use and then reads from
the cache, which is the mode these notebooks run in.

#%% code
import time

started = time.time()
summary = collect(["chaynHQ/little-window", "philc/vimium"])
print(f"{time.time() - started:.2f}s\n")
print(summary.to_string(index=False))

#%% md
Eight rows, one per repository per part, and every source reads `cache`. A row reads
`network` when the response is new, `not-modified` when GitHub confirms the cached copy is
current, `missing` when there is no cached file and no token to fetch one, and `mixed` when
the pages of one listing arrive from more than one of those sources. Requesting `pages=3`
against this cache produces `mixed` in all six listing rows, because page one is on disk and
pages two and three are not.

GitHub's best-practices page states that a conditional request "does not count against your
primary rate limit if a `304` response is returned and the request was made while correctly
authorized" [7]. The final three words carry the rule. Authenticated, a 304 costs nothing
out of the 5,000. Unauthenticated, GitHub charges it as any other request, one out of 60, so
re-checking a URL already held costs exactly as much as fetching it fresh. ETag caching is a
saving for authenticated collectors and no saving for anonymous ones, which is why
`--refresh` requires a token to be worth using.

`collect_repository` returns the payloads rather than a summary, which suits a collection
that is a step in an analysis rather than its endpoint.

#%% code
parts = collect_repository("philc/vimium")

for name, (payload, part_source) in parts.items():
    size = len(payload) if isinstance(payload, list) else 1
    print(f"{name:<12} {size:>3} records from {part_source}")

#%% md
The same script runs from a terminal, which is the appropriate way to collect 289 projects
overnight rather than inside a notebook:

```
python scripts/collect_github_data.py chaynHQ/little-window philc/vimium
python scripts/collect_github_data.py --pages 3 --refresh oppia/oppia
```

`--pages 3` walks three pages of each listing endpoint instead of one. `--refresh` queries
GitHub even when a cached copy exists; it is the only mode that sends an ETag and the only
mode that requires a token.

### Exercise 4

Assert that the collector returned the expected number of rows and that it did so without
reaching the network.

#%% code
offline_sources = {"cache", "not-modified"}

check(
    len(summary) == 8 and set(summary["source"]) <= offline_sources,
    "Two repositories times four parts is 8 rows: repository, commits, pulls, issues. A "
    "source of 'network' means the collector went out to GitHub, which is correct behaviour "
    "but not what this cell claims. A source of 'missing' means there was no cached file "
    "and no token, so that part came back empty rather than raising, which is what you get "
    "if a repository name is misspelled: still 8 rows, four of them empty.",
)

#%% md
<details><summary>Solution</summary>

```python
offline_sources = {"cache", "not-modified"}
print(len(summary), set(summary["source"]), set(summary["source"]) <= offline_sources)
```

The subset test rather than an equality test is deliberate. A run answering every part from
cache and a run confirming some of them with 304 responses are both offline in the relevant
sense, and asserting the exact set would fail the check for a reason that is not a failure.

</details>

## Where this goes

The next module leaves the API, for a reason visible in the metric mapping built in notebook
04. Commit Count and Average Commit Message Length both require every commit a project has
made, which at 100 items per page is one request per hundred commits, and the filtering
criteria retained only projects with at least 500 of them [1]. The paper's account of its
data collection states that local clones made obtaining every commit tractable [1]. Notebook
06 performs the clone.

One question carries forward. Three resolution times were computed here from one page of 50
pull requests; the paper reports one, computed over every pull request in 289 projects. The
difference that matters is not sample size: the rule producing the three numbers here is
stated, and the rule producing the paper's is not.

#%% md
## References

[1] M. Ouf, S. Noei, Z. Van Iterson, M. Guizani, and Y. Zou, "An Empirical Analysis of
Community and Coding Patterns in OSS4SG vs. Conventional OSS," in *Proc. 48th Int. Conf.
Software Engineering (ICSE)*, 2026. Replication package:
https://doi.org/10.5281/zenodo.16337983

[2] GitHub, "REST API endpoints for pull requests," *GitHub Docs*. [Online]. Available:
https://docs.github.com/en/rest/pulls/pulls?apiVersion=2022-11-28

[3] GitHub, "Rate limits for the REST API," *GitHub Docs*. [Online]. Available:
https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api?apiVersion=2022-11-28

[4] GitHub, "REST API endpoints for issues," *GitHub Docs*. [Online]. Available:
https://docs.github.com/en/rest/issues/issues?apiVersion=2022-11-28

[5] GitHub, "REST API endpoints for issue comments," *GitHub Docs*. [Online]. Available:
https://docs.github.com/en/rest/issues/comments?apiVersion=2022-11-28

[6] GitHub, "REST API endpoints for commit comments," *GitHub Docs*. [Online]. Available:
https://docs.github.com/en/rest/commits/comments?apiVersion=2022-11-28

[7] GitHub, "Best practices for using the REST API," *GitHub Docs*. [Online]. Available:
https://docs.github.com/en/rest/using-the-rest-api/best-practices-for-using-the-rest-api?apiVersion=2022-11-28

[8] GitHub, "Using pagination in the REST API," *GitHub Docs*. [Online]. Available:
https://docs.github.com/en/rest/using-the-rest-api/using-pagination-in-the-rest-api?apiVersion=2022-11-28
