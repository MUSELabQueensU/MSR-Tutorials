# Spec — `05-pull-requests-and-issues.ipynb`

## Job

Pull requests and issues, and the one-click collector that Module B has been
building toward. This notebook closes the API module.

## Learning objectives

1. Tell a merged pull request from a closed one, from the response alone.
2. Separate pull requests out of the issues endpoint.
3. Compute a resolution time and state the decisions it hides.
4. Run a collector that caches, paces itself, and degrades without a token.

## The centrepieces

**Merged against closed.** `state` is only ever "open" or "closed". A merged
pull request has `state: "closed"` and a non-null `merged_at`. A rejected one
has `state: "closed"` and `merged_at: null`. Nothing else distinguishes them.

**Every pull request is an issue.** The issues endpoint returns pull requests
too, marked by the presence of a `pull_request` key. Counting issues without
filtering that key inflates every issue metric in the paper's Table 3.

**Conditional requests.** The research pack verified empirically that an
ETag-based 304 costs nothing against the rate limit **when authenticated**,
and costs a full request when not. That asymmetry shapes the collector.

**Resolution time is a decision, not a measurement.** `closed_at - created_at`
is the obvious formula, and the research pack confirms `paper.txt` names
"Average PR Resolution Time" in Table 3 without ever defining it. Open
questions the notebook makes the learner answer: do rejected pull requests
count, does a draft's clock start at creation or at ready-for-review, and what
happens to a pull request closed and reopened. The notebook computes it three
ways and shows the spread.

## The one-click collector

`scripts/collect_github_data.py`. Takes a list of repositories, pulls
repository metadata, commits, pull requests and issues, caches every response
under `data/cache/`, paces itself between calls, honours `x-ratelimit-remaining`
by pausing, uses ETags where it can, and falls back to cache with a single
calm line when there is no token. The notebook demonstrates it on two small
repositories and states the expected wall time before running it.

## Exercises, minimum three

1. From cached pull requests, count merged and closed-unmerged separately and
   assert both. Failure message says `state` alone cannot tell them apart.
2. Filter pull requests out of the cached issues response and assert the
   difference between the two counts. Failure message names the
   `pull_request` key.
3. Compute median resolution time under two different rules and assert they
   differ. Failure message says the formula is a choice the paper does not
   state.

## Predict-before-run, minimum two

1. "Predict what `state` says for a merged pull request."
2. "A repository reports 55 open issues. Predict how many are actually pull
   requests."

## Definition of done

Runs clean from a fresh kernel, no token, from cache, under 60 seconds.
`scripts/collect_github_data.py` importable and runnable, demonstrated on two
repositories. References cite the GitHub REST documentation on pull requests,
issues, pagination, and conditional requests.
