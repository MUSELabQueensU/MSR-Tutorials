#%% md
# 04. The repository object

A single call to `GET /repos/{owner}/{repo}` returns everything GitHub reports about a
repository. Three of the 23 metrics in Table 3 of the paper [1] are fields on that response,
and a fourth is one of those fields divided by 1024.

The remaining nineteen require something else. This notebook builds a data-collection plan:
one row per metric in Table 3, naming the endpoint and the field that supplies it, or
recording that no endpoint does and a clone is required.

Three fields on the response mislead when read at face value: `watchers_count`,
`open_issues_count` and `updated_at`. What each counts instead is demonstrated on cached
responses from four repositories.

## What is loaded and where it comes from

Four repository responses are on disk under `../data/cache/`, captured on 2026-07-27:
`chaynHQ/little-window` (a small OSS4SG project), `oppia/oppia` (a large one), `philc/vimium`
and `OpenRefine/OpenRefine`. Two of them also have 50 pull requests and 50 issues cached.

`get()` from `tutorial/github_api.py` returns the parsed JSON and the string `cache` or
`network` identifying which one answered. This notebook requires no token and makes no
network request.

#%% code
import sys

sys.path.insert(0, "..")

import pandas as pd

from tutorial.github_api import get, get_token, offline_banner
from tutorial.checks import check, has_columns, shape_is

offline_banner(get_token())

#%% md
## One call, one response

`get("/repos/chaynHQ/little-window")` returns the parsed JSON body and the source. Expect
`cache` as the source and `chaynHQ/little-window` as the full name reported below.

#%% code
little_window, source = get("/repos/chaynHQ/little-window")

print("source:     ", source)
print("full_name:  ", little_window["full_name"])
print("description:", little_window["description"])

#%% md
### If you see this

```
requests.exceptions.HTTPError: 404 Client Error: Not Found for url: https://api.github.com/repos/chaynHQ/little-windows
```

the requested path missed the cache and reached GitHub, which means the string has no file in
`../data/cache/`. A typo in the owner or the repository name is the usual cause; GitHub
answers a request for a repository that does not exist with 404 rather than an empty object.
Compare the string against the four names listed above.

## How big is the response, and is it the same size every time

Most of the repository object is scalars at the top level, with a few nested objects for the
owner, the license and the permissions. The key count is the first property to establish for
any API response, and it is less stable across repositories than the schema suggests.

#%% code
print(f"{len(little_window)} keys")
print(sorted(little_window)[:12])

#%% md
Eighty seven keys for `little-window`. The next two cells compare all four repositories and
read one of the contested keys defensively.

#%% code
repos = ["chaynHQ/little-window", "oppia/oppia", "philc/vimium", "OpenRefine/OpenRefine"]
payloads = {name: get(f"/repos/{name}")[0] for name in repos}

everywhere = set.intersection(*(set(p) for p in payloads.values()))
anywhere = set.union(*(set(p) for p in payloads.values()))

for name, payload in payloads.items():
    print(f"{name:<24} {len(payload)} keys, missing {sorted(anywhere - set(payload))}")
print(f"\n{len(everywhere)} keys present on all four, {len(anywhere)} across the union")

#%% code
for name, payload in payloads.items():
    org = payload.get("organization")
    print(f"{name:<24} owner type {payload['owner']['type']:<12} organization {org and org['login']}")

#%% md
`philc/vimium` carries 85 keys and the other three carry 87. The two it lacks are
`organization` and `custom_properties`, and the second line of output gives the reason:
`philc` is a User and the other three owners are Organizations. The response shape follows
the account type.

This affects code that reads a field by subscripting. `payload["organization"]` succeeds on
three of these four repositories and raises `KeyError` on the fourth, which is why the cell
above uses `payload.get("organization")` and accepts `None`.

## Predict before you run

`chaynHQ/little-window` has 39 stars. State the expected value of its `watchers_count` and of
its `subscribers_count` before running the next cell.

Both fields exist on the response and both names suggest the same quantity.

#%% code
for field in ["stargazers_count", "watchers_count", "watchers", "subscribers_count"]:
    print(f"{field:<20} {little_window[field]}")

#%% md
Three of the four fields read 39 and one reads 1.

The cause is a naming change made in 2012 and still load bearing. The GitHub blog post
announcing it states: "What used to be known as 'Watching' is now 'Starring'. Starring is
basically a way to bookmark interesting repositories. Watching is a way to indicate that you
want to receive email or web notifications on a Repository" [2]. The existing `watchers`
field could not be removed without breaking every client that read it, so it was left
pointing at the star count and the notification count was given a name that would not
collide: `subscribers_count`.

GitHub's current REST documentation states the outcome in one sentence: "In responses from
the REST API, `subscribers_count` corresponds to the number of watchers, whereas `watchers`,
`watchers_count`, and `stargazers_count` correspond to the number of users that have starred
a repository" [3].

One repository would be a coincidence. Four is a pattern.

#%% code
watch = pd.DataFrame(
    [
        {
            "repo": name,
            "stargazers_count": p["stargazers_count"],
            "watchers_count": p["watchers_count"],
            "watchers": p["watchers"],
            "subscribers_count": p["subscribers_count"],
        }
        for name, p in payloads.items()
    ]
)
watch["stars_per_subscriber"] = (watch["stargazers_count"] / watch["subscribers_count"]).round(1)
watch

#%% md
Star count and both watcher fields agree on every row: 39, 6747, 26712, 11925. The
subscriber counts are 1, 246, 271 and 448, and the last column divides one by the other:
39.0, 27.4, 98.6 and 26.6 stars per subscriber. The two quantities are nowhere near
proportional. A metric built on `watchers_count` would report the star count twice under two
headings, and the correlation between those two columns would be exactly 1 by construction.

Table 3 of the paper reports Star Count, Subscriber Count and Fork Count under Popularity
[1]. Subscriber Count is the field genuinely distinct from stars, so that choice is the
correct one. It also constrains how the data can have been gathered: as of the current API,
`subscribers_count` appears on the single-repository response and not on the list responses,
so a bulk listing could not have supplied it.

### Exercise 1

Assert both properties the four responses showed. Every repository has `watchers_count` equal
to `stargazers_count`, and no repository has `subscribers_count` equal to `stargazers_count`.

#%% code
responses = payloads.values()
mirrors_stars = all(p["watchers_count"] == p["stargazers_count"] for p in responses)
subscribers_differ = all(p["subscribers_count"] != p["stargazers_count"] for p in responses)

check(
    mirrors_stars and subscribers_differ,
    "watchers_count is a legacy alias for stargazers_count and carries the identical "
    "number on all four repositories: 39, 6747, 26712, 11925. If the first condition "
    "failed you compared the wrong pair of fields. If the second failed you used "
    "watchers_count where subscribers_count belongs. The real notification count is "
    "subscribers_count, which reads 1, 246, 271 and 448 on these four.",
)

#%% md
<details><summary>Solution</summary>

```python
responses = payloads.values()
mirrors_stars = all(p["watchers_count"] == p["stargazers_count"] for p in responses)
subscribers_differ = all(p["subscribers_count"] != p["stargazers_count"] for p in responses)
```

`watchers` behaves identically to `watchers_count` and could substitute for it here. Three
names carry one number, and the naming gives no indication of which field is distinct.

</details>

## Predict before you run, again

`little-window` reports `open_issues_count`. State, before running the next cell, whether
that number counts pull requests as well as issues.

The four repositories report 55, 1834, 893 and 732. Whether those numbers mean what the
field name says is the question.

#%% code
for name, p in payloads.items():
    print(f"{name:<24} open_issues_count {p['open_issues_count']:>6}   open_issues {p['open_issues']:>6}")

#%% md
`open_issues` and `open_issues_count` are a second legacy duplicate pair, identical on all
four rows. Neither of them is an issue count.

GitHub's description of the issues endpoint gives the reason: "GitHub's REST API considers
every pull request an issue, but not every issue is a pull request. For this reason, 'Issues'
endpoints may return both issues and pull requests in the response. You can identify pull
requests by the `pull_request` key" [4]. In GitHub's internal model a pull request is an
issue with a branch attached, so a count of open issues necessarily includes every open pull
request.

The cached issues response for `little-window` holds 50 items, fetched with `state=all`. The
next cell counts how many carry a `pull_request` key.

#%% code
issues, _ = get(
    "/repos/chaynHQ/little-window/issues",
    params={"state": "all", "per_page": 50, "page": 1},
)

is_pull_request = [item for item in issues if "pull_request" in item]

print(f"items returned by the issues endpoint: {len(issues)}")
print(f"  carrying a pull_request key:         {len(is_pull_request)}")
print(f"  actual issues:                       {len(issues) - len(is_pull_request)}")

#%% md
Forty nine of the 50 items the issues endpoint returned are pull requests. One is an issue.

`little-window` is an archived project whose remaining activity is almost entirely
dependency-update pull requests, which makes it an extreme case. On a repository with a
busier issue tracker the ratio is smaller and the error is identical in kind.

The next cell decomposes the 55 in `open_issues_count` using the cached pull requests for the
same repository.

#%% code
pulls, _ = get(
    "/repos/chaynHQ/little-window/pulls",
    params={"state": "all", "per_page": 50, "page": 1},
)
open_pulls = [p for p in pulls if p["state"] == "open"]
reported = little_window["open_issues_count"]

print(f"open_issues_count says          {reported}")
print(f"open pull requests in the cache {len(open_pulls)}")
print(f"so at most plain issues         {reported - len(open_pulls)}")

#%% md
Every one of those 47 open pull requests is also an open issue by GitHub's definition, so
all 47 fall inside the 55. At most 8 of the 55 can be plain issues, and the single open issue
on the cached page suggests a lower number still. The cache holds one page of 50 items rather
than the repository's whole history, so 8 is a ceiling rather than a measurement.

Fifty five divided by eight is 6.9, so reading `open_issues_count` as a count of open issues
overstates this project's issue count by a factor of at least that. Table 3 reports Open
Issue Count and Open PR Count as separate metrics [1], which is possible only if the two
populations were separated before counting.

### Exercise 2

Count the open issues for `little-window` from the cached issues response, excluding pull
requests. Two conditions are required, the state and the absence of the `pull_request` key,
and omitting either one produces a wrong answer that looks plausible.

#%% code
open_issues_only = [i for i in issues if i["state"] == "open" and "pull_request" not in i]

check(
    len(open_issues_only) == 1,
    "One item on the cached page is open and has no pull_request key, against an "
    "open_issues_count of 55. Getting 50 means neither condition fired. Getting 47 means "
    "you filtered on the state and forgot the pull_request key, so every open pull request "
    "stayed in. Getting 46 means you kept the pull requests and dropped the issue, which is "
    "the filter backwards.",
)
print(f"{len(open_issues_only)} of {len(issues)} cached items, against {reported} reported")

#%% md
<details><summary>Solution</summary>

```python
open_issues_only = [i for i in issues if i["state"] == "open" and "pull_request" not in i]
```

`"pull_request" not in item` is a membership test on the dictionary's keys. The alternative
form, `item["pull_request"] is None`, raises `KeyError` on every plain issue, because GitHub
omits the key rather than setting it to null.

</details>

## Three timestamps, two of which sound the same

Every repository response carries `created_at`, `pushed_at` and `updated_at`. The first is
unambiguous. The other two are the reason activity filters go wrong.

Expect `little-window` to be the oldest-pushed of the four by a wide margin.

#%% code
dates = pd.DataFrame(
    [
        {"repo": n, "created_at": p["created_at"], "pushed_at": p["pushed_at"],
         "updated_at": p["updated_at"], "archived": p["archived"]}
        for n, p in payloads.items()
    ]
)
dates

#%% md
The difference between `pushed_at` and `updated_at` reduces each repository to a single
number. Three of the four gaps come out under three days; the fourth is the case of interest.

#%% code
gap = pd.to_datetime(dates["updated_at"], format="ISO8601", utc=True) - pd.to_datetime(
    dates["pushed_at"], format="ISO8601", utc=True
)
for name, days in zip(dates["repo"], gap.dt.total_seconds() / 86400):
    print(f"{name:<24} updated_at is {days:>7.2f} days after pushed_at")

#%% md
`little-window` was last pushed on 2023-06-21 and last updated on 2025-10-04, a gap of 836.93
days between the last commit and the last change to the repository object, on a project that
is archived and therefore accepts no further commits. The other three gaps are 0.00, 2.25 and
0.93 days.

GitHub's search documentation is the clearest official statement of the difference. It
directs a reader asking when a repository was last updated to the `pushed` qualifier, which
"will return a list of repositories, sorted by the most recent commit made on any branch in
the repository" [5]. `updated_at` moves when anything about the repository object changes,
including a description edit, a topic change, or an internal recomputation by GitHub.

The consequence is clearest as a ranking.

#%% code
by_pushed = dates.sort_values("pushed_at", ascending=False)["repo"].tolist()
by_updated = dates.sort_values("updated_at", ascending=False)["repo"].tolist()

for rank, (a, b) in enumerate(zip(by_pushed, by_updated), start=1):
    print(f"{rank}. {a:<24} {b}")

#%% md
The two orders disagree at the top. `oppia/oppia` was pushed most recently, at 10:10 on
2026-07-27, while `philc/vimium` was updated most recently, at 10:43 the same day, having last
been pushed two days earlier. Ranking these four on development activity by `updated_at`
places the wrong project first.

One of the paper's five inclusion criteria removes projects not "updated at least once in
the last year", and Table 1 records it removing 81 projects, 56 OSS4SG and 25 OSS [1]. For
that criterion to denote development activity it has to be implemented against `pushed_at`,
because a project whose description was edited last month has not been developed. Which
field the study used is a separate question; the shipped project tables answer it only
obliquely, carrying a `lastContribution` column and no `pushed_at`. Notebook 08 rebuilds the
filter.

### Exercise 3

Assert that `oppia/oppia` was pushed to more recently than `philc/vimium`, and that
`updated_at` orders them the other way round. ISO 8601 timestamps in this format sort
correctly as plain strings, so no date parsing is required.

#%% code
oppia, vimium = payloads["oppia/oppia"], payloads["philc/vimium"]

check(
    oppia["pushed_at"] > vimium["pushed_at"] and oppia["updated_at"] < vimium["updated_at"],
    "pushed_at moves when a commit lands on any branch. updated_at moves when anything "
    "about the repository object changes, including stars, topics and description edits. "
    "oppia was pushed at 2026-07-27T10:10:06Z and vimium at 2026-07-25T04:40:17Z, so oppia "
    "leads on pushes. vimium was updated at 2026-07-27T10:43:13Z against oppia's "
    "10:11:59Z, so vimium leads on updates. If both halves failed you swapped the two "
    "variables.",
)

#%% md
<details><summary>Solution</summary>

```python
pushed_first = oppia["pushed_at"] > vimium["pushed_at"]
updated_first = oppia["updated_at"] > vimium["updated_at"]

print("oppia pushed more recently:", pushed_first)
print("oppia updated more recently:", updated_first)
```

Naming the two comparisons and printing them before combining them is worth the extra lines,
because a failed conjunction indicates nothing about which half failed.

String comparison is valid here only because these timestamps are zero-padded, fixed-width
and all in UTC with a trailing `Z`. A format that varies in width or carries an offset
requires `pd.to_datetime` before comparison, as notebook 05 does on pull request timestamps.

</details>

## Size, license and topics

Three further fields, each carrying a caveat that surfaces only on the project it applies to.

`size` is in kilobytes, and Table 3's Repository Size metric is in megabytes, so the paper's
figure is this field divided by 1024. GitHub's specification of the field reads: "The size
of the repository, in kilobytes. Size is calculated hourly. When a repository is initially
created, the size is 0" [6]. Hourly calculation means the value can be an hour stale, and it
approximates the compressed object store rather than the files in a checkout.

#%% code
for name, p in payloads.items():
    topics = p["topics"]
    licence = p["license"]["spdx_id"] if p["license"] else None
    print(f"{name:<24} {p['size'] / 1024:>8.2f} MB   {str(licence):<14} {len(topics)} topics")

#%% md
`little-window` and `vimium` are around 7 MB, `oppia` and `OpenRefine` around 400 MB, and
all four carry a recognised license.

`license` is nullable, and a null does not mean the project is unlicensed. GitHub detects
licenses with the Licensee gem, which "compares the repository's LICENSE file to a short
list of known licenses" [7], so custom wording, an unusual filename or a notice held only in
file headers each produce `None` on a project that is licensed in fact. The conditional in
the cell above is present because `p["license"]["spdx_id"]` raises
`TypeError: 'NoneType' object is not subscriptable` on such a project.

`topics` is an array and it is empty rather than null when a repository has no topics, which
is why `len(topics)` is safe above. `little-window` and `vimium` have zero, `oppia` has 19
and `OpenRefine` has 12.

### If you see this

```
KeyError: 'subscribers_count'
```

the payload came from a list endpoint, such as `GET /users/{owner}/repos` or a search result,
rather than from `GET /repos/{owner}/{repo}`. List responses use a smaller schema,
`minimal-repository`, which declares `subscribers_count` and `network_count` as optional
properties and omits them in practice [8]. No flag enables them. Obtaining subscriber counts
for 289 projects requires 289 separate calls, a line item in a collection budget and the
reason notebook 05 ends with a collector that paces itself.

## Mapping Table 3 onto the API

For each of the 23 metrics, across five sections, the question is which endpoint returns it
and which field on that response carries it. Three answers are possible: the repository
object already loaded, a different endpoint requiring another call and possibly many pages,
or nothing GitHub serves, which means a clone.

The metric names and the five section headings below are transcribed from Table 3 of the
paper [1]. That table also carries an ID column recording which metrics correlate with each
other, which notebook 11 takes up. The endpoints and fields come from the GitHub REST
documentation [9] and its OpenAPI description [8].

The first of the three mapping cells covers Popularity and Community Composition.

#%% code
OBJ = "/repos/{owner}/{repo}"

popularity_and_community = [
    ("Popularity", "Star Count", "repository object", OBJ, "stargazers_count"),
    ("Popularity", "Subscriber Count", "repository object", OBJ, "subscribers_count"),
    ("Popularity", "Fork Count", "repository object", OBJ, "forks_count"),
    ("Community Composition", "Contributor Count", "another endpoint", OBJ + "/contributors", "login, counted"),
    ("Community Composition", "Core Contributor Count", "clone", "git log --format=%ae", "commits per author"),
]

#%% md
Contributor Count carries a limitation of its own. The contributors endpoint attributes only
"the first 500 author email addresses in the repository" to GitHub users and returns the rest
as anonymous [9], which is why the paper uses the GraphQL API for "contributor-specific data
that the REST API does not fully expose" [1]. Core Contributor Count requires a commit count
per author across the entire history, which notebook 09 derives from a clone.

Contributions is the longest of the five sections at seven rows.

#%% code
contributions = [
    ("Contributions", "Commit Count", "another endpoint", OBJ + "/commits", "sha, counted"),
    ("Contributions", "Open PR Count", "another endpoint", OBJ + "/pulls", "state=open, counted"),
    ("Contributions", "Closed PR Count", "another endpoint", OBJ + "/pulls", "state=closed, counted"),
    ("Contributions", "Merged PR Count", "another endpoint", OBJ + "/pulls", "merged_at not null, not in the shipped data"),
    ("Contributions", "Open Issue Count", "another endpoint", OBJ + "/issues", "open, no pull_request key"),
    ("Contributions", "Closed Issue Count", "another endpoint", OBJ + "/issues", "closed, no pull_request key"),
    ("Contributions", "Average PR Resolution Time", "another endpoint", OBJ + "/pulls", "closed_at - created_at"),
]

#%% md
Four of those seven rows encode decisions rather than lookups, and notebook 05 takes each of
them apart. Merged PR Count cannot be read off `state`, the issue counts are wrong unless
the `pull_request` key is filtered out, and the resolution time formula is a choice the
paper never states.

One of the seven cannot be checked against what the study shipped, and the row above is
marked to say so. In `../data/sample/Filtered-OSS-Project-Info.csv` and
`../data/sample/Filtered-OSS4SG-Project-Info.csv`, `numOpenPullRequests` and
`numMergedPullRequests` are the same column twice:
`df["numOpenPullRequests"].equals(df["numMergedPullRequests"])` returns `True` on all 90
OSS rows and all 193 OSS4SG rows. Two metrics with two different derivations, one filtering
on `state` and one on `merged_at`, arrive in the replication package as one set of numbers.
Table 3 reports the pair with the same p-value, 0.15, and the same effect size letter, but
with different ratios, -0.20 against 0.15 [1], and two identical columns cannot produce two
different ratios. Whatever the paper computed Merged PR Count from is not what the CSVs
carry, so that row is a derivation to follow rather than a number to check.

The last eleven metrics are where the API runs out.

#%% code
readability_and_size = [
    ("Readability", "Average Commit Message Length", "another endpoint", OBJ + "/commits", "commit.message"),
    ("Readability", "Comment Line Count", "clone", "cloned source tree", "comment lines"),
    ("Readability", "Comment Character Count", "clone", "cloned source tree", "comment characters"),
    ("Readability", "Comment-to-Code Ratio", "clone", "cloned source tree", "two counts, divided"),
    ("Readability", "Code-to-Comment Character Ratio", "clone", "cloned source tree", "two counts, divided"),
    ("Project Size", "Total Lines of Code", "clone", "cloned source tree", "lines"),
    ("Project Size", "Non-Comment Line Count", "clone", "cloned source tree", "lines minus comments"),
    ("Project Size", "Total Character Count", "clone", "cloned source tree", "characters"),
    ("Project Size", "Code Character Count", "clone", "cloned source tree", "characters minus comments"),
    ("Project Size", "README Character Count", "another endpoint", OBJ + "/readme", "content, base64 decoded"),
    ("Project Size", "Repository Size (MB)", "repository object", OBJ, "size, divided by 1024"),
]

#%% md
The three lists concatenate into one DataFrame. Expect 23 rows and 5 columns, and a first row
reading Popularity, Star Count, repository object.

#%% code
table3 = pd.DataFrame(
    popularity_and_community + contributions + readability_and_size,
    columns=["section", "metric", "where", "endpoint", "field"],
)

shape_is(
    table3, 23, 5,
    "Table 3 of the paper has 23 metric rows across five sections. 22 or 24 means a tuple "
    "was dropped or duplicated between the three lists.",
)
has_columns(
    table3, ["section", "metric", "where", "endpoint", "field"],
    "A row that does not name its section, metric, kind of source, endpoint and field "
    "cannot be read as a collection plan.",
)

#%% code
table3

#%% code
print(table3["where"].value_counts().to_string())
print()
print(table3["section"].value_counts().to_string())

#%% md
Four metrics of 23 come off the repository object. Ten require a different endpoint, most of
them paginated across every pull request or every commit a project ever had. Nine require the
source code on disk, which the paper obtains by cloning and notebooks 06 and 07 build.

That split is the finding of this notebook. One call supplies four rows of Table 3 and no
more, and the three categories cut across the paper's results rather than aligning with
them: the three metrics with a large effect size, Star Count and Subscriber Count and Fork
Count, all come off the repository object, while the three with a medium one, Core
Contributor Count and Commit Count and Closed PR Count, require a clone or a walk through
thousands of items [1]. A metrics table in a paper reads as a list of results. From the
collection side it is a list of separate mechanisms that all have to work.

### Exercise 4

Assert the split printed above, so that a later edit to the mapping cannot change it
silently.

#%% code
counts = table3["where"].value_counts().to_dict()

check(
    counts == {"another endpoint": 10, "clone": 9, "repository object": 4},
    "The split is 4 from the repository object, 10 from another endpoint, and 9 from a "
    "clone. If your total is not 23 a metric name was dropped or duplicated when the three "
    "lists were concatenated. If the totals shift by one, check Repository Size (MB), "
    "which reads the size field off the repository object and only needs dividing by 1024, "
    "and README Character Count, which does need a second call to /readme.",
)

#%% md
<details><summary>Solution</summary>

```python
counts = table3["where"].value_counts().to_dict()
```

`value_counts` returns a Series indexed by value, so `.to_dict()` produces a mapping that
compares cleanly against a literal. Comparing two dictionaries also catches an unexpected
fourth category, which comparing three integers would not.

</details>

## Where this goes

Notebook 05 takes the six "another endpoint" rows that concern pull requests and issues and
turns them into working counts, starting with the question left open here: how a merged pull
request is distinguished from a rejected one when `state` reads `closed` for both. It ends
with `scripts/collect_github_data.py`, which runs the repository, commits, pull request and
issue calls over any list of repositories.

Eight of the nine metrics that require a clone report p-values of 0.98, 0.60, 0.57, 0.34,
0.31, 0.19, 0.17 and 0.07, none of them near the Bonferroni-corrected threshold of 0.0022
the paper sets for 23 comparisons [1]. The ninth, Core Contributor Count, reports 0.00 and
rests on the definition notebook 09 examines. The most expensive part of the collection
produced one strong result and eight null ones.

That is a fact about this study rather than about cloning. Notebook 11 computes these
p-values rather than quoting them.

#%% md
## References

[1] M. Ouf, S. Noei, Z. Van Iterson, M. Guizani, and Y. Zou, "An Empirical Analysis of
Community and Coding Patterns in OSS4SG vs. Conventional OSS," in *Proc. 48th Int. Conf.
Software Engineering (ICSE)*, 2026. Replication package:
https://doi.org/10.5281/zenodo.16337983

[2] R. Olson, "Watcher API Changes," *The GitHub Blog*, Sep. 10, 2012. [Online]. Available:
https://github.blog/news-insights/watcher-api-changes/

[3] GitHub, "REST API endpoints for watching," *GitHub Docs*. [Online]. Available:
https://docs.github.com/en/rest/activity/watching?apiVersion=2022-11-28

[4] GitHub, "REST API endpoints for issues," *GitHub Docs*. [Online]. Available:
https://docs.github.com/en/rest/issues/issues?apiVersion=2022-11-28

[5] GitHub, "Searching for repositories," *GitHub Docs*. [Online]. Available:
https://docs.github.com/en/search-github/searching-on-github/searching-for-repositories

[6] GitHub, "GitHub REST API description," schema `full-repository`, property `size`.
[Online]. Available:
https://raw.githubusercontent.com/github/rest-api-description/main/descriptions/api.github.com/api.github.com.json

[7] GitHub, "Licensing a repository," *GitHub Docs*. [Online]. Available:
https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository

[8] GitHub, "GitHub REST API description," schemas `full-repository` and
`minimal-repository`. [Online]. Available:
https://github.com/github/rest-api-description

[9] GitHub, "REST API endpoints for repositories," *GitHub Docs*. [Online]. Available:
https://docs.github.com/en/rest/repos/repos?apiVersion=2022-11-28
