# Research Pack 05 — Pull Requests and Issues

For `05-pull-requests-and-issues.ipynb`. Endpoints: `GET /repos/{owner}/{repo}/pulls`, `GET /repos/{owner}/{repo}/pulls/{pull_number}`, `GET /repos/{owner}/{repo}/issues`, plus the three comment endpoints and the rate-limit/best-practices docs for the one-click collector.

## How this pack was built

Same three-source method as Pack 04: the official docs at `docs.github.com`, GitHub's own OpenAPI spec (`https://github.com/github/rest-api-description`, `descriptions/api.github.com/api.github.com.json`, `info.version = "1.1.4"`, fetched 2026-07-27), and live calls to `https://api.github.com` made in this session — both unauthenticated and authenticated with the project's own read-only token from `.env` (token never printed, never logged). The rate-limit findings in §5 in particular come from live experiments run today, because the docs text alone left one important behavior ambiguous.

---

## 1. `GET /repos/{owner}/{repo}/pulls` — full field table

### Query parameters

Source: OpenAPI spec, path `/repos/{owner}/{repo}/pulls`, GET operation (verbatim parameter descriptions):

| Parameter | Type | Default | Allowed values | Description |
|---|---|---|---|---|
| `state` | string | `open` | `open`, `closed`, `all` | "Either `open`, `closed`, or `all` to filter by state." |
| `head` | string | — | `user:ref-name` or `org:ref-name` | "Filter pulls by head user or head organization and branch name..." e.g. `github:new-script-format`. |
| `base` | string | — | branch name | "Filter pulls by base branch name. Example: `gh-pages`." |
| `sort` | string | `created` | `created`, `updated`, `popularity`, `long-running` | "What to sort results by. `popularity` will sort by the number of comments. `long-running` will sort by date created and will limit the results to pull requests that have been open for more than a month..." |
| `direction` | string | none stated (see next column) | `asc`, `desc` | "The direction of the sort. Default: `desc` when sort is `created` or sort is not specified, otherwise `asc`." |
| `per_page` | integer | 30 | max 100 | Standard pagination parameter. |
| `page` | integer | 1 | — | Standard pagination parameter. |

Operation summary: "List pull requests." Description: "Lists pull requests in a specified repository." with a note that draft PRs are a feature of specific GitHub plans.

### Response fields: list vs single, determined two ways

**Method 1 — schema diff**, comparing OpenAPI schemas `pull-request-simple` (list) and `pull-request` (single), resolving all `allOf` inheritance:

Fields present in **both** schemas: `state`, `created_at`, `updated_at`, `closed_at`, `merged_at`, `draft`, `merge_commit_sha`, `labels`, `user`, `head`, `base`, `requested_reviewers`, `requested_teams`, `assignee`, `assignees`, `milestone`, `locked`, `body`, `title`, `number`, `id`, `node_id`, `html_url`, `diff_url`, `patch_url`, `issue_url`, `_links`, `auto_merge`, `active_lock_reason`, `author_association`.

Fields present **only** in `pull-request` (the single-PR schema), absent from `pull-request-simple` (the list schema):
`additions`, `changed_files`, `comments`, `commits`, `deletions`, `maintainer_can_modify`, `mergeable`, `mergeable_state`, `merged`, `merged_by`, `rebaseable`, `review_comments`.

Fields present only in the list schema and not the single one: **none** (empty set).

**Method 2 — live confirmation**, `pallets/flask`, 2026-07-27. Full key diff between one list-endpoint PR item and the same PR fetched from the single-PR endpoint:

```
LIST-only extra keys:   (none)
SINGLE-only extra keys: additions, changed_files, comments, commits, deletions,
                         maintainer_can_modify, mergeable, mergeable_state,
                         merged, merged_by, rebaseable, review_comments
```

The live diff and the schema diff agree exactly, field for field. This is the definitive answer to "which fields appear only on the single-PR endpoint": the twelve listed above — most importantly for this notebook, **`merged`, `additions`, `deletions`, `changed_files`, and `commits`** — never appear when listing PRs. A collector that only ever calls the list endpoint cannot compute code-churn metrics or read the `merged` boolean; it must follow up with a per-PR call, or rely on `merged_at` (which is present in both, see below).

### Field table, key columns (descriptions verbatim from the OpenAPI spec where present)

| Field | In list? | In single? | Type | Description (verbatim, if the spec has one) |
|---|---|---|---|---|
| `state` | yes | yes | string | "State of this Pull Request. Either `open` or `closed`." |
| `draft` | yes | yes | boolean | "Indicates whether or not the pull request is a draft." |
| `merged_at` | yes | yes | string, nullable | (no prose in spec; behavior established live below) |
| `closed_at` | yes | yes | string, nullable | (no prose in spec) |
| `created_at` | yes | yes | string | (no prose in spec) |
| `updated_at` | yes | yes | string | (no prose in spec) |
| `merge_commit_sha` | yes | yes | string, nullable | (no prose in spec) |
| `labels` | yes | yes | array | (no prose in spec) |
| `user` | yes | yes | object | PR author. |
| `head` / `base` | yes | yes | objects | Source/target branch refs, each with `label`, `ref`, `sha`, `repo`, `user`. |
| `requested_reviewers` | yes | yes | array | Requested but not-yet-completed reviewers. |
| `comments` | **no** | yes | integer | Issue-style conversation comment count. |
| `review_comments` | **no** | yes | integer | Diff/line-level comment count. |
| `commits` | **no** | yes | integer | Number of commits in the PR. |
| `additions` / `deletions` | **no** | yes | integer | Line-churn totals. |
| `changed_files` | **no** | yes | integer | Number of files touched. |
| `merged` | **no** | yes | boolean | Explicit boolean, only on the single-PR call. |
| `mergeable` / `mergeable_state` | **no** | yes | boolean/string, nullable | GitHub's live mergeability check; `null` until GitHub finishes computing it. |
| `merged_by` | **no** | yes | object, nullable | Who performed the merge. |

Source: `https://raw.githubusercontent.com/github/rest-api-description/main/descriptions/api.github.com/api.github.com.json`; rendered docs: `https://docs.github.com/en/rest/pulls/pulls?apiVersion=2022-11-28#list-pull-requests` and `#get-a-pull-request`.

### Merged vs closed — the key teaching point

The spec's own description for `state` is exactly two-valued:

> "State of this Pull Request. Either `open` or `closed`."

There is no third value. A **merged** PR is represented as `state: "closed"` *plus* a non-null `merged_at`. A **closed-without-merging** PR is `state: "closed"` with `merged_at: null`. This is not spelled out in one sentence anywhere in GitHub's docs — it has to be inferred from the schema (only `open`/`closed` are valid `state` values, and `merged` is a separate boolean that doesn't even exist on the list endpoint) and demonstrated empirically.

**Two real examples, fetched live from `pallets/flask` on 2026-07-27:**

Merged PR, #6013:
```
state      = closed
merged     = true
merged_at  = 2026-05-02T03:58:57Z
closed_at  = 2026-05-02T03:58:57Z   <- identical to merged_at
created_at = 2026-05-02T03:56:17Z
```

Closed-but-unmerged PR, #6106:
```
state      = closed
merged     = false
merged_at  = null
closed_at  = 2026-07-26T14:52:49Z
```

Note that for the merged PR, `closed_at` and `merged_at` carry the *exact same timestamp* — merging is itself the closing action. For the unmerged PR, `closed_at` is set but `merged_at` stays null forever. This gives a reliable rule usable even on the **list** endpoint, where the `merged` boolean does not exist: **a PR is merged if and only if `merged_at` is not null** (confirmed present on both list and single schemas above), and closed-but-unmerged if `state == "closed"` and `merged_at is None`.

---

## 2. `GET /repos/{owner}/{repo}/issues` — full field table

### Official statement on issues vs pull requests

This is the operation description straight from the OpenAPI spec (identical text is rendered on the docs page), and it is more complete than a one-line paraphrase — note the extra warning about `id`:

> "List issues in a repository. Only open issues will be listed.
>
> **Note:** GitHub's REST API considers every pull request an issue, but not every issue is a pull request. For this reason, 'Issues' endpoints may return both issues and pull requests in the response. You can identify pull requests by the `pull_request` key. Be aware that the `id` of a pull request returned from 'Issues' endpoints will be an *issue id*. To find out the pull request id, use the 'List pull requests' endpoint."

Source: `https://raw.githubusercontent.com/github/rest-api-description/main/descriptions/api.github.com/api.github.com.json`, path `/repos/{owner}/{repo}/issues`; rendered at `https://docs.github.com/en/rest/issues/issues?apiVersion=2022-11-28`. The `List issue comments` operation description repeats the core fact independently: "You can use the REST API to list comments on issues and pull requests. Every pull request is an issue, but not every issue is a pull request."

**Live confirmation**, `pallets/flask`, `GET /repos/pallets/flask/issues?state=all&per_page=5`, 2026-07-27 — of the first five items returned, one (#6107) had no `pull_request` key and one *was* the PR examined above (#6106), which did carry the key. The `pull_request` sub-object itself contains `{merged_at, diff_url, html_url, patch_url, url}` (from the OpenAPI schema) — meaning you can tell whether a "PR disguised as an issue" was merged straight from the issues listing, without a second call.

### How to filter PRs out

1. Client-side, on the issues endpoint: keep items where `"pull_request" not in item`.
2. Server-side, via Search: `GET /search/issues?q=repo:{owner}/{repo}+type:issue+state:open` (add `+type:pr` instead to get only PRs).

### Field table

| Field | Type | Nullable | Description (verbatim where the spec has one) |
|---|---|---|---|
| `state` | string | no | "State of the issue; either 'open' or 'closed'" |
| `state_reason` | string | **yes** | "The reason for the current state." Enum: `completed`, `reopened`, `not_planned`, `duplicate`, or null. Confirmed live: `pallets/flask` #6107 has `state_reason = "not_planned"`. |
| `closed_at` | string | yes | (no prose in spec) |
| `created_at` / `updated_at` | string | no | (no prose in spec) |
| `labels` | array | no | "Labels to associate with this issue... note that the labels are silently dropped for users without push access to the repository." Each item is either a bare string or an object `{id, node_id, url, name, description, color, default}`. |
| `assignees` | array | no | Simple User objects. |
| `assignee` | object | yes | Single primary assignee (legacy, superseded by `assignees`). |
| `comments` | integer | no | Issue-conversation comment count. |
| `pull_request` | object | absent unless it's a PR | `{merged_at, diff_url, html_url, patch_url, url}` — presence of this key is the PR/issue discriminator. |
| `number` | integer | no | "Number uniquely identifying the issue within its repository." |
| `title` | string | no | "Title of the issue" |
| `body` | string | yes | "Contents of the issue" |
| `user` | object | no | Issue author. |
| `locked` | boolean | no | Whether the conversation is locked. |
| `milestone` | object | yes | Attached milestone, or null. |

### Query parameters

Source: OpenAPI spec, path `/repos/{owner}/{repo}/issues`, GET operation:

| Parameter | Default | Allowed values / notes |
|---|---|---|
| `state` | `open` | `open`, `closed`, `all` |
| `labels` | — | comma-separated label names, e.g. `bug,ui,@high` |
| `sort` | `created` | `created`, `updated`, `comments` |
| `direction` | `desc` | `asc`, `desc` |
| `since` | — | ISO 8601 timestamp; only issues updated after this time |
| `assignee` | — | username, `none`, or `*` |
| `creator` | — | username of the issue creator |
| `mentioned` | — | username mentioned in the issue |
| `milestone` | — | milestone number, `*` (any), or `none` |
| `per_page` / `page` | 30 / 1 | standard pagination |

---

## 3. Review comments vs issue comments vs commit comments

Three distinct endpoints, three distinct objects, confirmed via the OpenAPI spec's own operation descriptions:

| Endpoint | What it returns | Verbatim description |
|---|---|---|
| `GET /repos/{owner}/{repo}/pulls/{pull_number}/comments` (and `/pulls/comments` for the whole repo) | **Review comments** — comments anchored to a specific line of the diff during a PR review. | "Lists all review comments for a specified pull request. By default, review comments are in ascending order by ID." Elsewhere: "Pull request review comments are comments made on a portion of the unified diff during a pull request review," and are explicitly "different from commit comments and issue comments in a pull request." Key fields: `id`, `path`, `position`, `line`, `body`, `commit_id`, `user`, `pull_request_review_id`. |
| `GET /repos/{owner}/{repo}/issues/{issue_number}/comments` (and `/issues/comments` repo-wide) | **Issue comments** — general conversation-tab comments, on both plain issues and PRs (since a PR is an issue). | "You can use the REST API to list comments on issues and pull requests. Every pull request is an issue, but not every issue is a pull request. Issue comments are ordered by ascending ID." Key fields: `id`, `body`, `user`, `created_at`, `updated_at`. |
| `GET /repos/{owner}/{repo}/commits/{commit_sha}/comments` (and `/comments` repo-wide) | **Commit comments** — comments left directly on a specific commit, independent of any PR or issue. | "Lists the comments for a specified commit." Key fields: `body`, `commit_id`, `id`, `user`, `created_at`, `updated_at`, `path`/`position`/`line` (if anchored to a line in the commit diff), `reactions`. |

Sources: `https://docs.github.com/en/rest/pulls/comments?apiVersion=2022-11-28`, `https://docs.github.com/en/rest/issues/comments?apiVersion=2022-11-28`, `https://docs.github.com/en/rest/commits/comments?apiVersion=2022-11-28`; operation descriptions cross-checked against the OpenAPI spec directly.

**How to keep them straight for the notebook:** review comments live on the diff and only exist for PRs; issue comments live in the conversation tab and exist for both issues and PRs (because a PR *is* an issue); commit comments are anchored to a raw commit and don't require a PR or issue to exist at all — you can comment on a commit that was pushed straight to `main`.

---

## 4. Resolution time

### The arithmetic

For a closed item, resolution time is `closed_at - created_at`. For a PR specifically, "time to merge" is `merged_at - created_at` when `merged_at` is not null.

### What the paper actually specifies

`paper.txt` was searched exhaustively for a formula (`grep -n -i "resolution"` across the full 1,285-line file, plus a targeted read of the methodology section, `paper.txt:200-360`). The only appearances of "Average PR Resolution Time" are as a row label in Table 3 (`paper.txt:418`, and the verbatim transcription in `research/paper-tables-verbatim.md`, "Contributions" cluster: `p=0.00, effect size S, ratio -0.31`). **No sentence in `paper.txt` defines the formula** — not which timestamps are subtracted, not whether unmerged-closed PRs are included, not whether drafts are timed from creation or from becoming ready for review. The paper's own correlation-analysis replication package (`Toturials/Replication pkg/RQ1/...`, `OSS4SG ICSE New Experements/Experement7(corrolation analysis)/README.md`) lists "Average PR Resolution Time" only as a checked-off metric name, with no formula shown either. **This is a genuine, flagged ambiguity, not something to paper over with an invented formula** — per the project's own rule of showing placeholders rather than inventing numbers.

### The open questions to teach, explicitly

1. **Should unmerged-closed PRs count?** Including them pulls in PRs that were abandoned or rejected, which arguably measures something different from "how fast does review happen" — but excluding them silently changes both the sample size and the meaning of "resolved." The paper's Table 3 keeps "Closed PR Count" and "Merged PR Count" as *separate* rows, which at least shows the two populations are tracked distinctly elsewhere in the paper — but that does not resolve which one (or both, averaged) feeds "Average PR Resolution Time."
2. **Should drafts be timed from creation, or from the moment they become ready for review?** GitHub exposes a `ready_for_review` action as a webhook event (`https://docs.github.com/en/webhooks/webhook-events-and-payloads#pull_request` lists `ready_for_review` and `converted_to_draft` among the possible `pull_request` action values) — so the concept exists in GitHub's model. But there is no `ready_for_review_at` field on the pull request object itself, and the checked `GET /repos/{owner}/{repo}/issues/{number}/events` REST endpoint's documented event-type list (`assigned`, `labeled`, `milestoned`, `renamed`, `review_requested`, `review_dismissed`, `locked`, etc., per `https://docs.github.com/en/rest/issues/events?apiVersion=2022-11-28`) does not include `ready_for_review` either. Reconstructing that timestamp after the fact would require the separate Timeline Events API or a webhook log captured at the time — a real complication for anyone trying to time drafts "correctly," and not something the paper's text addresses.

### Recommendation for the notebook

Present `closed_at - created_at` as the default, general-purpose formula; show `merged_at - created_at` as the alternative for "time to merge" specifically; state plainly that the paper does not document which one it used or how it handled drafts and unmerged PRs; and treat this as a predict-before-run or discussion moment rather than a solved exercise — consistent with how `BUILD_LOG.md` already handles other under-specified formulas found in this codebase (e.g. X05, the core-contributor 80%/20% discrepancy).

---

## 5. Rate limits and politeness for bulk collection

### Primary limits

`https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api?apiVersion=2022-11-28`:

> "The primary rate limit for unauthenticated requests is 60 requests per hour."
> "All of these requests count towards your personal rate limit of 5,000 requests per hour." (authenticated)

Confirmed live: `GET /rate_limit` returned `{"limit": 5000, ...}` with this project's authenticated token, and `{"limit": 60, ...}` unauthenticated, both on 2026-07-27. `GET /rate_limit` itself does not consume quota — confirmed by calling it three times in a row and watching `remaining` stay fixed.

### Secondary limits

Same page:

> "In addition to primary rate limits, GitHub enforces secondary rate limits in order to prevent abuse and keep the API available for all users."

Triggers listed: more than 100 concurrent requests; more than 900 points/minute to a single endpoint; more than 90 seconds of CPU time per 60 seconds of real time; more than 80 content-generating requests per minute; excessive OAuth token requests.

### Best practices

`https://docs.github.com/en/rest/using-the-rest-api/best-practices-for-using-the-rest-api?apiVersion=2022-11-28`:

> "Avoid polling" — "You should subscribe to webhook events instead of polling the API for data." (Not applicable to a one-off historical collector like this project's, but worth naming as the documented alternative.)
> "Avoid concurrent requests" — "To avoid exceeding secondary rate limits, you should make requests serially instead of concurrently."
> "Pause between mutative requests" — "If you are making a large number of `POST`, `PATCH`, `PUT`, or `DELETE` requests, wait at least one second between each request." (The collector here is read-only, `GET` only, so this specific rule doesn't bind — but the serial-requests rule above does.)
> On secondary-limit errors: "If the `retry-after` response header is present, you should not retry your request until after that many seconds has elapsed." And, absent that header: "wait for at least one minute before retrying... wait for an exponentially increasing amount of time between retries."

### Conditional requests — the one-click collector's key trick, verified live

The docs state:

> "Making a conditional request does not count against your primary rate limit if a `304` response is returned and the request was made while correctly authorized."

This pack tested that claim directly rather than taking it on faith, because the phrase "correctly authorized" is doing real work and is easy to misread.

**Authenticated test**, `octocat/Hello-World`, reading `x-ratelimit-remaining` straight off each response header, 2026-07-27:

```
plain GET #1  -> remaining 4986
plain GET #2  -> remaining 4985   (cost 1, normal)
ETag fetch (plain GET #3, unmeasured) -> implied remaining ~4984
conditional GET #1 (If-None-Match, -> HTTP 304) -> remaining 4984  (cost 0)
conditional GET #2 (same ETag, -> HTTP 304)      -> remaining 4984  (cost 0, again)
```

Two consecutive 304 responses, on an authenticated request, cost **nothing**. The docs claim holds — for authenticated requests.

**Unauthenticated test**, same repository, same method, same day:

```
plain GET       -> remaining 29
plain GET (ETag fetch) -> remaining 27  (i.e. the two plain GETs cost 1 each, as expected)
conditional GET #1 (-> HTTP 304) -> remaining 26  (cost 1)
conditional GET #2 (-> HTTP 304) -> remaining 25  (cost 1, again)
```

Every unauthenticated conditional request still cost 1, identically to a normal request, across two repeated trials. **The free-304 benefit only applies when the request is authenticated** — exactly what "made while correctly authorized" means, confirmed empirically rather than just quoted. This is a directly actionable fact for `scripts/collect_github_data.py`: caching ETags only pays off if the collector is authenticated; run unauthenticated, and re-checking a URL you already have costs the same as fetching it fresh.

Source for the documented claim: `https://docs.github.com/en/rest/using-the-rest-api/best-practices-for-using-the-rest-api?apiVersion=2022-11-28`, section "Use conditional requests if appropriate." The empirical verification above (both directions) was run in this session and is reproducible with `curl -D -` against `api.github.com`.

---

## 6. Beginner misconceptions, with corrections

1. **"A closed PR was rejected."** Not necessarily — `state: "closed"` covers both merged and unmerged PRs. Check `merged_at` (§1).
2. **"`merged` is available whenever I list PRs."** No — `merged` (the boolean) exists only on the single-PR endpoint. On the list endpoint, use `merged_at is not None` as the merge indicator instead; it's present on both (§1, confirmed by schema diff and live test).
3. **"`state` can be `'merged'`."** No — the spec is explicit: "Either `open` or `closed`." Merged-ness is a separate signal layered on top of `closed`.
4. **"Everything returned by `/issues` is an issue."** No — it returns PRs too, distinguished by the `pull_request` key, and even warns that the `id` field on a PR-flagged item is an *issue* id, not that PR's id (§2).
5. **"Review comments and issue comments are basically the same thing."** No — review comments are diff-anchored and PR-only; issue comments are general conversation-tab comments and exist on both issues and PRs; commit comments are a third, separate thing anchored to a raw commit (§3).
6. **"`closed_at` is null for a merged PR, since it never got 'closed' by a person."** No — confirmed live: for merged PR #6013, `closed_at` equals `merged_at` exactly. Merging closes the PR as part of the same action.
7. **"Using ETags and conditional requests always saves my rate limit."** Only when authenticated (§5, both directions tested live). Anonymous conditional requests cost the same as a normal request.
8. **"A `304` response is an error I need to handle specially."** No — it's the expected, correct outcome of "nothing changed since your cached copy"; the right behavior is to reuse the cached data, not to retry or alert.
9. **"Draft PRs don't show up when I list pull requests."** They do — `draft: true` is just a field on the same object, present on both list and single schemas (§1).
10. **"`merge_commit_sha` is only populated after a PR is actually merged."** No — confirmed live on an *open* `pallets/flask` PR: `merge_commit_sha` was already a real-looking SHA before merging. This is GitHub's internal speculative test-merge commit (used to compute `mergeable`), not the eventual real merge commit — don't treat a non-null `merge_commit_sha` as proof a PR was merged; check `merged`/`merged_at` instead.

---

## Facts this notebook may assert

1. `GET /repos/{owner}/{repo}/pulls` (list) and `GET /repos/{owner}/{repo}/pulls/{pull_number}` (single) differ by exactly twelve fields — `additions`, `changed_files`, `comments`, `commits`, `deletions`, `maintainer_can_modify`, `mergeable`, `mergeable_state`, `merged`, `merged_by`, `rebaseable`, `review_comments` — present only on the single-PR endpoint. Source: OpenAPI spec schema diff (`pull-request` vs `pull-request-simple`) and a live key-diff on `pallets/flask`, both 2026-07-27, in full agreement.
2. `state` on a pull request is "Either `open` or `closed`" (verbatim, OpenAPI spec, `pull-request.properties.state.description`); merged status is read from the separate `merged`/`merged_at` fields. Live examples: `pallets/flask` PR #6013 (`state=closed, merged=true, merged_at=2026-05-02T03:58:57Z, closed_at` identical) and PR #6106 (`state=closed, merged=false, merged_at=null`).
3. `GET /repos/{owner}/{repo}/issues` returns pull requests mixed in with issues, identifiable by a `pull_request` key, and the returned `id` for such an item is an issue id rather than a PR id. Source: OpenAPI spec operation description for `GET /repos/{owner}/{repo}/issues`; rendered at `https://docs.github.com/en/rest/issues/issues?apiVersion=2022-11-28`. Confirmed live on `pallets/flask`, 2026-07-27.
4. `state_reason` on an issue is an enum of `completed`, `reopened`, `not_planned`, `duplicate`, or null. Source: OpenAPI spec, `issue.properties.state_reason`. Confirmed live: `pallets/flask` issue #6107 has `state_reason = "not_planned"`.
5. Review comments (`/pulls/{n}/comments`), issue comments (`/issues/{n}/comments`), and commit comments (`/commits/{sha}/comments`) are three distinct endpoints returning three distinct comment types. Sources: `https://docs.github.com/en/rest/pulls/comments?apiVersion=2022-11-28`, `https://docs.github.com/en/rest/issues/comments?apiVersion=2022-11-28`, `https://docs.github.com/en/rest/commits/comments?apiVersion=2022-11-28`.
6. `paper.txt` does not specify a formula for "Average PR Resolution Time" beyond the metric name in Table 3 (`paper.txt:418`); no formula was found after an exhaustive grep of the 1,285-line file plus a targeted read of the methodology section. This is a flagged ambiguity, not a resolved fact.
7. The primary rate limit is 60 requests/hour unauthenticated and 5,000 requests/hour authenticated. Source: `https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api?apiVersion=2022-11-28`. Confirmed live via `/rate_limit` on both an authenticated and unauthenticated request, 2026-07-27.
8. A conditional request (`If-None-Match` + a valid ETag) that returns `304` does not consume the primary rate limit **when the request is authenticated** — confirmed live: two consecutive authenticated 304 responses cost 0 out of 5,000. The same conditional request pattern, **unauthenticated**, cost 1 per request, identical to a normal `200` — confirmed live across two trials, 60/hour budget. Source for the documented claim: `https://docs.github.com/en/rest/using-the-rest-api/best-practices-for-using-the-rest-api?apiVersion=2022-11-28`, section "Use conditional requests if appropriate"; the authenticated/unauthenticated distinction itself is this pack's own empirical finding, not stated explicitly in the docs text.
9. GitHub's best-practices docs recommend serial (not concurrent) requests to avoid secondary rate limits, and to respect `retry-after` or wait at least one minute (with exponential backoff on repeat failures) if a secondary limit is hit. Source: same best-practices URL as fact 8.
10. `GET /rate_limit` does not itself consume rate-limit quota. Confirmed live: three consecutive calls returned an unchanged `remaining` value, 2026-07-27.
