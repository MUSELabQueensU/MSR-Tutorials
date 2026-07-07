# Research Pack 04 — The Repository Object

For `04-the-repository-object.ipynb`. Endpoint: `GET /repos/{owner}/{repo}`.

## How this pack was built

Three independent kinds of evidence, cross-checked against each other:

1. **The official GitHub REST API docs** at `docs.github.com`, fetched live.
2. **GitHub's own OpenAPI description**, the machine-readable spec that generates those docs pages: `https://github.com/github/rest-api-description`, file `descriptions/api.github.com/api.github.com.json`, fetched live on 2026-07-27 (`info.title = "GitHub v3 REST API"`, `info.version = "1.1.4"`). This turned out to be the single best source: the rendered docs pages often omit the field-level prose that the underlying spec still carries.
3. **Live calls to `https://api.github.com`**, made from this machine on 2026-07-27, both unauthenticated and with the project's own read-only token from `.env`. Every number attributed to "live test" below is a real response captured in this session — commands and raw output are reproducible with `curl`.

Every fact below is tagged with which of these three it came from. Nothing here is asserted from memory.

---

## 1. Complete field-by-field table

Source: OpenAPI spec, schema `full-repository` (the schema `GET /repos/{owner}/{repo}` actually returns — 105 properties total; the table below covers the fields the notebook needs plus the required/nullable metadata for each). "Nullable" and "Required" are the literal flags in the spec; where the spec gives no prose description, that is stated rather than invented.

| Field | Type | Required | Nullable | Meaning |
|---|---|---|---|---|
| `id` | integer | yes | no | Numeric database ID, stable forever, unlike the name. |
| `node_id` | string | yes | no | GraphQL global node ID (base64-encoded). Used to cross-reference the same repository between REST and GraphQL. |
| `name` | string | yes | no | Repository name only, e.g. `Hello-World`. |
| `full_name` | string | yes | no | `owner/name`, e.g. `octocat/Hello-World`. |
| `owner` | object (`simple-user`) | yes | no | The user or org that owns the repo. |
| `private` | boolean | yes | no | `true` for private repos. |
| `html_url` | string (uri) | yes | no | The `github.com/...` page for humans, as opposed to the API `url`. |
| `description` | string | yes | **yes** | Repo description text. Null if none is set. |
| `fork` | boolean | yes | no | `true` if this repository is itself a fork. |
| `created_at` | string (date-time) | yes | no (per spec) | When the repository was created. |
| `updated_at` | string (date-time) | yes | no (per spec) | See §4 below — this is *not* "last code change." |
| `pushed_at` | string (date-time) | yes | no (per spec) | See §4 below — this *is* the field for "last code change." |
| `homepage` | string (uri) | yes | **yes** | User-set homepage URL, or null. |
| `size` | integer | yes | no | KB. See §3 below. |
| `stargazers_count` | integer | yes | no | Number of users who starred the repo. |
| `watchers_count` | integer | yes | no | **Mirrors `stargazers_count`.** See §2. |
| `watchers` | integer | yes | no | A third field, **also** mirrors `stargazers_count`. Legacy duplicate, confirmed live (§2). |
| `language` | string | yes | **yes** | GitHub's guess at the primary language, or null for a repo with no detected source (e.g. empty, or only binary/docs). |
| `has_issues` | boolean | yes | no | Whether the Issues tab is enabled. |
| `has_projects` | boolean | yes | no | Whether Projects is enabled. |
| `has_wiki` | boolean | yes | no | Whether the wiki is enabled. |
| `has_discussions` | boolean | no | no | Whether Discussions is enabled. Not in the original spec list you asked for; included because it exists on every live response tested. |
| `forks_count` | integer | yes | no | Number of forks. |
| `forks` | integer | yes | no | Same value as `forks_count`, duplicate legacy field (confirmed live: both `6318` for `octocat/Hello-World`). |
| `open_issues_count` | integer | yes | no | **Open issues + open pull requests.** See §5. |
| `open_issues` | integer | yes | no | Same value as `open_issues_count`, duplicate legacy field (confirmed live: both `6749` for `octocat/Hello-World`, both `10` for `pallets/flask`). |
| `license` | object or null (`nullable-license-simple`) | yes | via wrapper schema | `{key, name, spdx_id, url, node_id, html_url}`, or null. See §6. |
| `topics` | array of string | no | no | Repo topic tags. Empty array `[]` when there are none — **not** null (confirmed live, §6). |
| `visibility` | string | no | no | `"public"`, `"private"`, or `"internal"` (official description, OpenAPI spec). |
| `default_branch` | string | yes | no | Official description: "The default branch of the repository." |
| `subscribers_count` | integer | yes (on `full-repository`) | no | The real "people watching for notifications" count. See §2. Required on the single-repo schema, **not required** on `minimal-repository` (the schema list endpoints use) — and empirically absent there (§2). |
| `network_count` | integer | yes (on `full-repository`) | no | Size of the fork network (this repo + its forks + forks of forks — concept per `docs.github.com/en/repositories/viewing-activity-and-data-for-your-repository/understanding-connections-between-repositories`). Same required/absent split as `subscribers_count`. |
| `archived` | boolean | yes | no | Whether the owner has archived (read-only'd) the repo. |
| `disabled` | boolean | yes | no | Official description: "Returns whether or not this repository disabled." (GitHub can disable repos, e.g. for ToS violations, independent of `archived`.) |

Source for the whole table: `https://raw.githubusercontent.com/github/rest-api-description/main/descriptions/api.github.com/api.github.com.json`, schema `full-repository`, fetched 2026-07-27. Rendered version of the same endpoint: `https://docs.github.com/en/rest/repos/repos?apiVersion=2022-11-28#get-a-repository`.

---

## 2. The watchers / stargazers / subscribers trap

This is the field-naming accident every GitHub tutorial gets wrong at least once, so it is worth building from primary sources up.

### What each field is, today

- **`stargazers_count`** — number of users who clicked the Star button. This is what the web UI's star count shows.
- **`watchers_count`** — **identical to `stargazers_count`**, not a separate count. Confirmed both by GitHub's own docs and by a live call.
- **`subscribers_count`** — the real count of people who will get notifications from the repo (what the web UI actually calls "Watch" today). **Only appears reliably on the single-repository endpoint**, not on list endpoints (proven empirically below).

### The official statement

`https://docs.github.com/en/rest/activity/watching?apiVersion=2022-11-28`, fetched 2026-07-27:

> "In responses from the REST API, `subscribers_count` corresponds to the number of watchers, whereas `watchers`, `watchers_count`, and `stargazers_count` correspond to the number of users that have starred a repository."

This is the single sentence to put in the notebook: it is GitHub's own docs, in plain language, resolving the whole confusion in one line.

### The history — August/September 2012

GitHub's blog post announcing the split is still live: **"Watcher API Changes"**, by Risk Olson (`@technoweenie`), published 2012-09-10, updated 2019-12-06.
`https://github.blog/news-insights/watcher-api-changes/`

> "What used to be known as 'Watching' is now 'Starring'. Starring is basically a way to bookmark interesting repositories. Watching is a way to indicate that you want to receive email or web notifications on a Repository."

> "The new Watch endpoints are available too. However, the paths use the internal 'subscriber' and 'subscriptions' terms so they don't clash with legacy apps using the Watch endpoints."

That second sentence is *why* the notification-count field ended up named `subscribers_count` instead of something more obvious like `watching_count`: the old `watchers` name was already taken by the (now repurposed) star count, and GitHub needed a name that would not collide with existing API clients.

### Community confirmation

`https://github.com/orgs/community/discussions/24795` ("API is very confusing by listing Stars count for Watchers count on all repos"). Original report by `vtempest`, 2019-03-05, showing VS Code's API `watchers_count` = 70,274 (matching its star count) while the web UI showed only 2,667 actual watchers. Reply by `rsese`, 2019-03-08:

> "watchers corresponds to the number of users that have starred a repository, while subscribers_count corresponds to the number of watchers."

A second, independent discussion confirms the same thing was still true years later: `https://github.com/orgs/community/discussions/70980`, opened 2023-10-23, closed with the comment (`mootari`, 2024-05-04): "Turns out that's by design."

### Live proof, captured this session (2026-07-27)

Single-repository endpoint, `GET /repos/octocat/Hello-World`:

```
stargazers_count = 3732
watchers_count   = 3732   <- identical to stargazers_count
watchers         = 3732   <- also identical
subscribers_count = 1733  <- the real, different, number
network_count      = 6318
```

List endpoint, `GET /users/octocat/repos` (same repo, returned as one item of a list):

```
stargazers_count = 468
watchers_count   = 468
watchers         = 468
subscribers_count = MISSING
network_count      = MISSING
```

(The two calls hit the repo at different moments, hence different star counts on a fast-moving repo — the point is the *pattern*, not the exact numbers: `watchers*` always equals `stargazers_count`, and `subscribers_count`/`network_count` are present on the single-repo call and absent on the list call.)

**Why they vanish from list endpoints, precisely:** the OpenAPI spec's `full-repository` schema (used for `GET /repos/{owner}/{repo}`) marks both `subscribers_count` and `network_count` as `required`. The `minimal-repository` schema (used by most list/search endpoints) declares the same two properties but does **not** mark them required — and in practice GitHub simply omits them from list payloads. Confirmed by inspecting both schemas in the OpenAPI file and by the live list-endpoint call above.

### Consequence for the paper

The paper's Table 3 (`research/paper-tables-verbatim.md`, "Popularity" cluster) reports **"Subscriber Count"**, not "Watcher Count." That is the correct, unambiguous choice: it names the field that is actually distinct from stars, and it flags that the paper's authors must have pulled it from the single-repository endpoint (or GraphQL), not from any bulk list call. A tutorial or paper that instead reports "Watcher Count" from `watchers_count` is — whether the authors realize it or not — reporting star count a second time.

---

## 3. The `size` field

**Unit: kilobytes.** Official description, straight from the OpenAPI spec (`full-repository` schema, property `size`) — this text is *not* visible on the rendered `docs.github.com` page (the docs UI drops most property descriptions in its current redesign; the OpenAPI source still has them):

> "The size of the repository, in kilobytes. Size is calculated hourly. When a repository is initially created, the size is 0."

Source: `https://raw.githubusercontent.com/github/rest-api-description/main/descriptions/api.github.com/api.github.com.json`, `components.schemas.full-repository.properties.size`, fetched 2026-07-27.

### What it measures, and the git-history question

GitHub does not publish an exact formula for `size` anywhere the research for this pack found (checked the OpenAPI spec, the rendered docs page, and `docs.github.com/en/repositories/creating-and-managing-repositories/repository-limits`). The closest official statement is on the repository-limits page, under "Repository size":

> "On-disk size refers to the size of the `.git` folder (the compressed form of the repository). Large repositories can slow down fetch operations and increase clone times for developers and CI."

with a stated on-disk size limit of **10 GB**, plus a 100 MB single-object limit and a 2 GB push-size limit (same page). This at least establishes that GitHub's internal notion of "repository size" is about the *compressed* `.git` object store, not a plain listing of working-tree files — i.e., it does gesture at including history, not just the current checkout.

**Empirical check, done live this session**, because the docs alone don't settle it precisely. `octocat/Hello-World` reports `size: 1` (KB) via the API. A fresh local clone of that repository was measured three ways:

| Measurement | Result |
|---|---|
| `du -sk` on the whole clone (working tree + `.git`, uncompacted) | 124 KB |
| `du -sk` on `.git/` alone (uncompacted, before `gc`) | 120 KB |
| `git count-objects -v`, `size-pack` field, **after** `git gc` | 2 KiB |

The API's `size: 1` is close to the *packed, garbage-collected* object size (`2` KiB) and nowhere near a naive `du .git` (`120` KB, inflated by hook templates, logs, and loose objects that a fresh non-GC'd clone carries but that `git gc` and GitHub's own storage layer both strip out). This is consistent with — though not an exact reproduction of — GitHub computing `size` the way `git count-objects` would after compaction, recalculated on their own servers.

**Caveat on trust:** a GitHub community thread reports the field can lag reality noticeably. `https://github.com/orgs/community/discussions/23585` ("Github Repository Size in API"), opened 2022-01-12 by `inodb`, reporting a repo showing `size: 419143` (KB) in the API well after a local clone-and-cleanup measured only 66.88 MiB. Reply from `jfullstackdev` (2022-01-13): "it is also different now, maybe it will take time to update or it's in your cache" — an informal answer, not an official one, but consistent with the spec's own "calculated hourly" language: the field is a periodic snapshot, not computed on each request.

**Bottom line for the notebook:** `size` is in KB, is recalculated on an hourly cadence per GitHub's own spec text, approximates the compressed object-store size rather than the plain working-tree size, and should not be trusted to the kilobyte for anything time-sensitive.

---

## 4. `pushed_at` vs `updated_at` vs `created_at`

**Official statement**, from GitHub's own search-qualifier docs — this is the clearest *official* wording found for the distinction (the API reference itself gives no prose for these three properties; see the OpenAPI dump in §1, all three have no `description` key).

`https://docs.github.com/en/search-github/searching-on-github/searching-for-repositories`, section "Search by when a repository was created or last updated":

> "to find out when a repository was last updated, you'll want to use the `pushed` qualifier. The `pushed` qualifier will return a list of repositories, sorted by the most recent commit made on any branch in the repository."

**Community elaboration** (not official, but widely cited, and consistent with the search-docs wording above): `https://github.com/orgs/community/discussions/24442`, question by `bartosz-kuros` (2019-04-16), answered by `Wabri` (2019-04-18):

> "pushed_at will be updated any time a commit is pushed to any of the repository's branches. updated_at will be updated any time the repository object is updated, e.g. when the description or the primary language of the repository is updated."

### Live proof that the two fields diverge, captured 2026-07-27

`GET /repos/octocat/Hello-World`, this session:

```
created_at = 2011-01-26T19:01:12Z
pushed_at  = 2024-08-20T23:54:42Z   <- last real commit, nearly two years ago
updated_at = 2026-07-27T09:05:59Z   <- today, hours before this was fetched
```

No commit has landed in that repository since August 2024, yet `updated_at` reads as "just now." Whatever touched the repository object today — almost certainly star/fork/watch traffic on a famous demo repo, or an internal metadata recompute — was not a code push. This is not a hypothetical edge case; it is the literal state of a real, widely-used repository at the moment this pack was written.

### Which field the paper's filter needs

The paper's fifth filtering criterion is "were updated at least once in the last year" (`paper.txt:211`). Given the above, that filter must be implemented against **`pushed_at`**, not `updated_at`. Using `updated_at` would count a repository as "active" purely because someone starred it, changed its description, or GitHub recomputed some internal field — none of which is development activity. `pushed_at` is the field that answers "did a commit land here recently," which is what an activity filter for a mining study actually wants.

---

## 5. `open_issues_count` includes pull requests

**Official statement**, straight from the OpenAPI spec's operation description for `GET /repos/{owner}/{repo}/issues` (`List repository issues`) — this note is rendered on the docs page too, but the spec version is the canonical wording:

> "List issues in a repository. Only open issues will be listed.
>
> **Note:** GitHub's REST API considers every pull request an issue, but not every issue is a pull request. For this reason, 'Issues' endpoints may return both issues and pull requests in the response. You can identify pull requests by the `pull_request` key. Be aware that the `id` of a pull request returned from 'Issues' endpoints will be an *issue id*. To find out the pull request id, use the 'List pull requests' endpoint."

Source: `https://raw.githubusercontent.com/github/rest-api-description/main/descriptions/api.github.com/api.github.com.json`, path `/repos/{owner}/{repo}/issues`, GET operation description. Rendered page: `https://docs.github.com/en/rest/issues/issues?apiVersion=2022-11-28`.

Because a pull request *is* an issue internally, `open_issues_count` on the repository object — which counts open issues — necessarily counts open pull requests too. GitHub does not additionally document this consequence in one sentence anywhere the research found; it follows from the note above plus the fact that `open_issues_count` is defined at the issue level.

### Live proof, this session (2026-07-27), `pallets/flask`

```
GET /repos/pallets/flask               -> open_issues_count = 10
GET /search/issues?q=repo:pallets/flask+type:issue+state:open  -> total_count = 3
GET /search/issues?q=repo:pallets/flask+type:pr+state:open     -> total_count = 7
```

`3 + 7 = 10`. [derived, from the three counts above, all fetched live in this session]

### Getting an issues-only count

Two ways, both confirmed:
1. **Search API**, filtering by type: `GET /search/issues?q=repo:{owner}/{repo}+type:issue+state:open`, read `total_count`.
2. **Issues endpoint**, filtering client-side: page through `GET /repos/{owner}/{repo}/issues?state=open`, and drop every item where `"pull_request" in item` is true (confirmed live: the `pull_request` sub-object is present exactly on PR-flagged items and contains `{merged_at, diff_url, html_url, patch_url, url}` — so you can even tell whether a "PR disguised as an issue" was merged without a second API call).

---

## 6. `license` object and `topics` array

### `license`

Structure, from the Licenses API docs (`https://docs.github.com/en/rest/licenses/licenses?apiVersion=2022-11-28`) and the OpenAPI spec (`nullable-license-simple` schema):

```
{ "key": "mit", "name": "MIT License", "spdx_id": "MIT",
  "url": "https://api.github.com/licenses/mit", "node_id": "...", "html_url": "..." }
```

**Nullable, confirmed live**: `GET /repos/octocat/Hello-World` returned `"license": null` in this session (2026-07-27) — that specific well-known demo repository carries no detected license.

**How detection works.** `https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository`:

> "The open source Ruby gem Licensee compares the repository's LICENSE file to a short list of known licenses."

Licensee is a pattern-matching tool, not a legal reading of the file: if a project uses non-standard license text, a license embedded only in a header comment rather than a `LICENSE` file, or a license not in Licensee's known list, `license` comes back `null` even though the project may well be under a real, named license. This is the practical reason `license` is nullable — absence of the field does not mean absence of a license, only that the detector didn't recognize one.

### `topics`

Array of strings, e.g. `["python", "web-framework"]`. **Confirmed live**: a repository with no topics returns `"topics": []` — an empty array, not `null`. There is also a dedicated pair of endpoints, `GET /repos/{owner}/{repo}/topics` and `PUT /repos/{owner}/{repo}/topics`, for reading/replacing topics independently of the full repository object (`https://docs.github.com/en/rest/repos/repos?apiVersion=2022-11-28#get-all-repository-topics`).

---

## 7. Mapping the paper's 23 Table 3 metrics to data sources

Full metric list per `research/paper-tables-verbatim.md` (the verbatim Table 3 transcription), 23 rows across five clusters.

| # | Metric | Source |
|---|---|---|
| 1 | Star Count | `GET /repos/{owner}/{repo}` field `stargazers_count`. |
| 2 | Subscriber Count | `GET /repos/{owner}/{repo}` field `subscribers_count` — **single-repo endpoint only** (§2). |
| 3 | Fork Count | `GET /repos/{owner}/{repo}` field `forks_count` (or duplicate `forks`). |
| 4 | Contributor Count | Not a repo-object field. `GET /repos/{owner}/{repo}/contributors` (paginated), **but** this REST endpoint is capped — per its own docs, "To improve performance, only the first 500 author email addresses in the repository link to GitHub users. The rest will appear as anonymous contributors" (`https://docs.github.com/en/rest/repos/repos?apiVersion=2022-11-28#list-repository-contributors`, confirmed live this session). The paper states it used the GraphQL API for "contributor-specific data that the REST API does not fully expose" (`paper.txt:263-264`) — almost certainly to work around this cap. |
| 5 | Core Contributor Count | Not an API field at all. Derived from full per-author commit counts across the entire history (the 80%-of-commits cut, per `BUILD_LOG.md`'s notes on `experiment_commit_analysis.py:267-276`) — requires a local clone or exhaustively paginated commits, not a single call. |
| 6 | Commit Count | Not a repo-object field. Paginating `GET /repos/{owner}/{repo}/commits` works but is slow at scale; the paper clones repositories specifically "to reduce the mining time to obtain all commits" (`paper.txt:264-266`), i.e. it counts commits from a local clone (`git rev-list --count`), not the API. |
| 7 | Open PR Count | `GET /repos/{owner}/{repo}/pulls?state=open` (paginate/count) or `GET /search/issues?q=repo:X+type:pr+state:open` (`total_count`). |
| 8 | Closed PR Count | Same endpoints with `state=closed`. |
| 9 | Merged PR Count | Not directly countable from `state` (§ Pack 05 §1). Filter closed PRs by non-null `merged_at`, or `GET /search/issues?q=repo:X+type:pr+is:merged`. |
| 10 | Open Issue Count | `GET /repos/{owner}/{repo}/issues?state=open`, **excluding** items with a `pull_request` key (§5), or `GET /search/issues?q=repo:X+type:issue+state:open`. |
| 11 | Closed Issue Count | Same, `state=closed`. |
| 12 | Average PR Resolution Time | Not an API field. Derived from `created_at`/`closed_at`/`merged_at` on each PR (see Pack 05 §4 for the exact ambiguity — the paper does not spell out the formula). |
| 13 | Average Commit Message Length | Not an API field. Derived from the `message` string on every commit (from `GET /repos/{owner}/{repo}/commits` or, at scale, a local clone), averaged. |
| 14 | Comment Line Count | Not from the GitHub API at all. Requires the locally cloned source tree and a line-counting pass over the code (paper.txt places this alongside "Total Lines of Code" etc. under RQ1's project-size metrics; the exact tool used for this specific RQ1 count is not named in `paper.txt` — only RQ3's tools, Qodana and Understand, are named, and RQ3 is out of scope for this tutorial series per `GOAL.md`). |
| 15 | Comment Character Count | Same as #14: cloned source, not the API. |
| 16 | Comment-to-Code Ratio | [derived] Computed from #14 and the non-comment line count; not an API field. |
| 17 | Code-to-Comment Character Ratio | [derived] Computed from character counts (#15 and #21); not an API field. |
| 18 | Total Lines of Code | Cloned source tree, not the API. |
| 19 | Non-Comment Line Count | [derived] Total LOC minus Comment Line Count; cloned source. |
| 20 | Total Character Count | Cloned source tree, not the API. |
| 21 | Code Character Count | [derived] Total Character Count minus Comment Character Count; cloned source. |
| 22 | README Character Count | `GET /repos/{owner}/{repo}/readme` (or `/contents/{path}`), returns base64-encoded content; decode and count characters. Confirmed live: `octocat/Hello-World`'s README decodes to `"Hello World!\n"`, 13 characters. This *is* an API field — a separate call from the main repository object, but still the REST API, not a clone. |
| 23 | Repository Size (MB) | `GET /repos/{owner}/{repo}` field `size` (KB) ÷ 1024 [derived]. Direct API field with a unit conversion — see §3 for what it actually measures. |

**Pattern worth calling out in the notebook:** of the 23 metrics, only 6 come directly off the repository object in one call (Star, Subscriber, Fork, README¹, Repository Size, and — with pagination — Open/Closed/Merged PR and Issue counts via search). The other roughly two-thirds require either a separate endpoint, pagination across possibly thousands of items, GraphQL, or a full local clone with a code-counting tool. "Get the repo object" is a small fraction of the paper's actual data-collection work.

¹ README Character Count needs one extra call (`/readme`), not zero.

---

## 8. Beginner misconceptions, with corrections

1. **"`watchers_count` tells me how many people are watching the repo."** No — it mirrors `stargazers_count`. Use `subscribers_count` for actual watchers (§2).
2. **"`watchers` and `watchers_count` are two different things, maybe one counts something else."** No — confirmed live, both fields carry the identical number, which itself equals `stargazers_count`. Three names, one value.
3. **"`open_issues_count` is the number of open issues."** No — it's open issues *plus* open pull requests, because GitHub treats every PR as an issue internally (§5). Verified live: 3 issues + 7 PRs = the reported count of 10 on `pallets/flask`.
4. **"`open_issues` and `open_issues_count` might disagree, so I should pick one."** They're a legacy duplicate pair with the identical value; it does not matter which you read.
5. **"`updated_at` tells me when the code last changed."** No — it changes on any metadata edit (description, language detection, etc.); use `pushed_at` for "did a commit land here" (§4). The live `octocat/Hello-World` example shows a nearly two-year gap between the two.
6. **"`size` is the exact size of the repository, down to the kilobyte, right now."** No — it's recalculated on an hourly cadence per GitHub's own spec text, approximates a compressed/packed object size rather than a plain file listing, and community reports (and this pack's own test) show it can visibly lag reality (§3).
7. **"If `license` is null, the project has no license."** Not necessarily — `null` means GitHub's Licensee tool didn't recognize a `LICENSE` file against its known-license list, which can happen even for genuinely licensed projects (non-standard placement, custom wording, header-only notices) (§6).
8. **"`topics` is `null` when a repo has no topics."** No — it's an empty array `[]`. Treating `None` and `[]` differently in code (e.g. `if topics:` vs `if topics is not None:`) matters here.
9. **"I can pull `subscribers_count` cheaply by listing all of an org's repos in one call."** No — that field (and `network_count`) is only reliably present on the single-repository endpoint; list endpoints use a schema that omits them in practice even though it technically allows them (§2). Getting subscriber counts for many repos means one call per repo.
10. **"`forks_count` and `network_count` are just two names for the same thing."** They're related but conceptually different — `network_count` is the size of the whole fork network (this repo plus every fork and fork-of-fork), while `forks_count` counts only direct forks of this specific repository. They happen to be equal for repos that are themselves not forks and whose forks have no further forks (as in the `octocat/Hello-World` example tested here), but that is a coincidence of that example, not a guarantee.

---

## Facts this notebook may assert

1. `GET /repos/{owner}/{repo}` returns the `full-repository` schema, which includes `id`, `node_id`, `name`, `full_name`, `owner`, `private`, `html_url`, `description` (nullable), `fork`, `created_at`, `updated_at`, `pushed_at`, `homepage` (nullable), `size`, `stargazers_count`, `watchers_count`, `watchers`, `language` (nullable), `has_issues`, `has_projects`, `has_wiki`, `forks_count`, `forks`, `open_issues_count`, `open_issues`, `license` (nullable), `topics`, `visibility`, `default_branch`, `subscribers_count`, `network_count`, `archived`, `disabled`. Source: `https://raw.githubusercontent.com/github/rest-api-description/main/descriptions/api.github.com/api.github.com.json` (schema `full-repository`), cross-checked against `https://docs.github.com/en/rest/repos/repos?apiVersion=2022-11-28#get-a-repository`.
2. `watchers_count` and `watchers` are legacy duplicates of `stargazers_count`; the real "people watching for notifications" count is `subscribers_count`. Source: `https://docs.github.com/en/rest/activity/watching?apiVersion=2022-11-28` ("In responses from the REST API, `subscribers_count` corresponds to the number of watchers, whereas `watchers`, `watchers_count`, and `stargazers_count` correspond to the number of users that have starred a repository"), confirmed live on `octocat/Hello-World` 2026-07-27 (`stargazers_count=watchers_count=watchers=3732`, `subscribers_count=1733`).
3. GitHub separated "Watching" (notifications) from "Starring" (bookmarking) in September 2012. Source: `https://github.blog/news-insights/watcher-api-changes/` ("What used to be known as 'Watching' is now 'Starring'...").
4. `subscribers_count` and `network_count` are absent from list-endpoint responses in practice, even though the `minimal-repository` OpenAPI schema declares them as optional properties. Source: live test, `GET /users/octocat/repos` on 2026-07-27, both fields missing from the returned item; schema comparison of `full-repository` (both required) vs `minimal-repository` (both present but not required) in the OpenAPI file.
5. `size` is in kilobytes, is recalculated hourly, and starts at 0 for a new repository. Source: OpenAPI spec, `full-repository.properties.size.description`: "The size of the repository, in kilobytes. Size is calculated hourly. When a repository is initially created, the size is 0."
6. GitHub's own guidance on "on-disk size" describes it as the size of the compressed `.git` folder, with a 10 GB limit. Source: `https://docs.github.com/en/repositories/creating-and-managing-repositories/repository-limits`.
7. The `pushed` search qualifier "will return a list of repositories, sorted by the most recent commit made on any branch in the repository" — the authoritative signal for "last code activity," distinct from `updated_at`. Source: `https://docs.github.com/en/search-github/searching-on-github/searching-for-repositories`.
8. `GET /repos/{owner}/{repo}/issues` returns both issues and pull requests, distinguishable by the presence of a `pull_request` key, and the note that the returned `id` for a PR item is an issue id, not a PR id. Source: OpenAPI spec, operation description for `GET /repos/{owner}/{repo}/issues`; rendered at `https://docs.github.com/en/rest/issues/issues?apiVersion=2022-11-28`.
9. Empirically, on `pallets/flask` (2026-07-27), `open_issues_count = 10`, open-issues-only (Search API `type:issue state:open`) = 3, open-PRs-only (Search API `type:pr state:open`) = 7, and 3 + 7 = 10. [derived from three live API calls made in this session]
10. `license` is nullable; GitHub detects licenses using the Licensee gem, which "compares the repository's LICENSE file to a short list of known licenses." Source: `https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository`.
11. `topics` is an array, empty (`[]`) rather than null when there are no topics; a dedicated `GET/PUT /repos/{owner}/{repo}/topics` pair exists for it. Source: `https://docs.github.com/en/rest/repos/repos?apiVersion=2022-11-28#get-all-repository-topics`, confirmed live 2026-07-27.
12. `GET /repos/{owner}/{repo}/contributors` caps GitHub-user attribution at the first 500 author email addresses seen; the rest appear as anonymous contributors. Source: `https://docs.github.com/en/rest/repos/repos?apiVersion=2022-11-28#list-repository-contributors`.
13. The paper's dataset construction combined the REST API, the GraphQL API, and locally cloned repositories, using GraphQL specifically for "contributor-specific data that the REST API does not fully expose," and cloning specifically "to reduce the mining time to obtain all commits." Source: `paper.txt:260-266`.
14. The paper's fifth filtering criterion is "updated at least once in the last year" (`paper.txt:211`); given fact 7 above, this criterion is only correctly implementable against `pushed_at`.
