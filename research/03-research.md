# Research pack — `03-commits-through-the-api.ipynb`

Every fact below was fetched live from the cited URL in this session (curl + WebFetch against `docs.github.com`,
`git-scm.com`, `requests.readthedocs.io`, and `arxiv.org`), or read from `paper.txt` / the lab's own scripts on
this drive. Quotes are verbatim from the page's rendered text or its embedded OpenAPI schema (GitHub's docs site
ships the full schema as JSON inside the page for its interactive examples — pulling that JSON directly is how
the exact field types and `required` lists below were confirmed, not paraphrase). All URLs were re-checked with
`curl -sL -o /dev/null -w "%{http_code}"` on 2026-07-27 and returned `200`.

Endpoint under study: `GET /repos/{owner}/{repo}/commits` (List commits) and `GET /repos/{owner}/{repo}/commits/{ref}`
(Get a commit). Primary source for both: **https://docs.github.com/en/rest/commits/commits?apiVersion=2022-11-28**.

A note on API versions, seen directly on the page: GitHub's REST API is date-versioned. The docs state
*"Requests without the `X-GitHub-Api-Version` header will default to use the 2022-11-28 version"* — that page also
shows `2026-03-10` as the current example version in its curl snippets, so a newer version has since been released,
but every field discussed below is present and unchanged under the default `2022-11-28` version (verified by
`apiVersion=2022-11-28` in the fetched URL). Source: https://docs.github.com/en/rest/about-the-rest-api/api-versions

---

## 1. Query parameters — `GET /repos/{owner}/{repo}/commits`

Pulled verbatim from the parameter schema embedded in the docs page (each `description` field, quoted exactly):

| Parameter | In | Required | Type | Official description (verbatim) |
|---|---|---|---|---|
| `owner` | path | yes | string | "The account owner of the repository. The name is not case sensitive." |
| `repo` | path | yes | string | "The name of the repository without the `.git` extension. The name is not case sensitive." |
| `sha` | query | no | string | "SHA or branch to start listing commits from. Default: the repository's default branch (usually `main`)." |
| `path` | query | no | string | "Only commits containing this file path will be returned." |
| `author` | query | no | string | "GitHub username or email address to use to filter by commit author." |
| `committer` | query | no | string | "GitHub username or email address to use to filter by commit committer." |
| `since` | query | no | string | "Only show results that were last updated after the given time. This is a timestamp in [ISO 8601](https://en.wikipedia.org/wiki/ISO_8601) format: `YYYY-MM-DDTHH:MM:SSZ`. Due to limitations of Git, timestamps must be between 1970-01-01 and 2099-12-31 (inclusive) or unexpected results may be returned." |
| `until` | query | no | string | "Only commits before this date will be returned. This is a timestamp in [ISO 8601](https://en.wikipedia.org/wiki/ISO_8601) format: `YYYY-MM-DDTHH:MM:SSZ`. Due to limitations of Git, timestamps must be between 1970-01-01 and 2099-12-31 (inclusive) or unexpected results may be returned." |
| `per_page` | query | no | integer, default 30 | "The number of results per page (max 100). For more information, see 'Using pagination in the REST API.'" |
| `page` | query | no | integer, default 1 | "The page number of the results to fetch. For more information, see 'Using pagination in the REST API.'" |

Teaching notes worth carrying into the notebook:

- `author` and `committer` accept **either** a GitHub username **or** an email address — the docs say this
  explicitly ("GitHub username or email address"). This is a filter on the *query*, separate from the
  author/committer confusion in §3 below.
- `since`/`until` are half-open on the date the docs describe ("after the given time" / "before this date") — a
  commit exactly on the boundary second is a case worth a predict-before-run exercise.
- The Git-limitation caveat ("timestamps must be between 1970-01-01 and 2099-12-31") is worth keeping verbatim: it
  is the kind of detail a beginner tutorial invents wrong if it isn't quoted.

Source: https://docs.github.com/en/rest/commits/commits?apiVersion=2022-11-28

---

## 2. The full field-by-field response table

GitHub's OpenAPI schema names three distinct object types that appear in a commit response, and the notebook
should teach the names because the docs use them consistently across pages:

- **`Commit`** — the whole response object (`title":"Commit","description":"Commit"` in the schema — GitHub's own
  schema description for this type is literally the one-word string `"Commit"`, nothing more; the real teaching
  content is in each field below, not in a top-level description).
- **`Git User`** — the schema used for `commit.author` and `commit.committer`. Its documented `description` is:
  *"Metaproperties for Git author/committer information."* This is git-level data: `name`, `email`, `date`, all
  plain strings, no link to any GitHub account.
- **`Simple User`** — the schema used for the top-level `author` and `committer`. Its documented `description` is:
  *"A GitHub user."* This is a GitHub account object (login, id, avatar_url, …).

### 2.1 Top-level fields

| Field | Type | Nullable? | Meaning |
|---|---|---|---|
| `url` | string (URI) | no (required) | The API URL for this commit resource, e.g. `https://api.github.com/repos/octocat/Hello-World/commits/6dcb09b...` |
| `sha` | string | no (required) | The 40-character SHA-1 hash identifying this commit. |
| `node_id` | string | no (required) | GitHub's GraphQL global node ID for this commit. Per GitHub's own docs: *"In REST, the global node ID field is named `node_id`. In GraphQL, it's an `id` field on the node interface."* You can take this value into a GraphQL query to look the same commit up there. Source: https://docs.github.com/en/graphql/guides/using-global-node-ids |
| `html_url` | string (URI) | no (required) | The browser-facing URL, e.g. `https://github.com/octocat/Hello-World/commit/6dcb09b...` — what a human clicks. |
| `comments_url` | string (URI) | no (required) | API URL that lists this commit's line/commit comments (a separate resource from the commit itself). |
| `commit` | object | no (required) | The raw git-level data: git's own author/committer/message/tree/verification. See §2.2. |
| `author` | object | **yes**, and can also be an empty object `{}` | GitHub's *matched account* for the commit's author email. Schema: `oneOf` [`Simple User`, `Empty Object`], `type: ["null","object"]`. See §3. |
| `committer` | object | **yes**, and can also be an empty object `{}` | GitHub's matched account for the commit's committer email. Same schema shape as `author`. |
| `parents` | array of objects | array itself required; items have `{sha, url, html_url}`, of which only `sha` and `url` are marked `required` in the schema | The commit(s) this commit was created from. Zero parents = a repository's root commit. One parent = an ordinary commit. Two or more parents = a merge commit. |
| `stats` | object `{additions, deletions, total}` | present only on the single-commit endpoint (see §4) | Aggregate line-change counts across the whole commit. |
| `files` | array of `Diff Entry` objects | present only on the single-commit endpoint (see §4) | Per-file changes. See §2.3. |

### 2.2 `commit` object (git-level data — the `Git User` / raw-commit fields)

| Field | Type | Nullable? | Meaning |
|---|---|---|---|
| `commit.url` | string (URI) | no (required) | API URL to the raw git commit object in the Git Database API (`/git/commits/{sha}`), a lower-level endpoint distinct from `/commits/{sha}`. |
| `commit.author` | `Git User` object or null | **yes** (`anyOf: [null, Git User]`) | `{name, email, date}` — whoever is credited with *writing* the change, taken straight from the commit's git metadata. Not a GitHub account. See §3. |
| `commit.author.name` | string | — | Free-text name string from `git config user.name` at commit time. Can be anything; git does not validate it. |
| `commit.author.email` | string | — | Free-text email string from `git config user.email` at commit time. Can be anything, including an email tied to no GitHub account or to someone else's account. |
| `commit.author.date` | string (`date-time`) | — | ISO 8601 timestamp of when the change was **authored**. See §4. |
| `commit.committer` | `Git User` object or null | **yes** | Same shape as `commit.author`, describing whoever **applied** the commit. See §4. |
| `commit.message` | string | no (required) | The full raw commit message, exactly as typed — first line plus body, untouched. |
| `commit.tree` | object `{sha, url}` | no (required) | Pointer to the git tree object: the snapshot of the whole repository's file structure at this commit. |
| `commit.comment_count` | integer | no (required) | Count of comments left on this specific commit (fetchable via the top-level `comments_url`). |
| `commit.verification` | `Verification` object | no (required as a field; its sub-fields are individually nullable) | GPG/SSH signature check result. See §6. |

### 2.3 `files[]` entries (`Diff Entry`, single-commit endpoint only)

| Field | Type | Nullable? | Meaning |
|---|---|---|---|
| `sha` | string | yes | Blob SHA of the file's new content. |
| `filename` | string | no | Path of the file, e.g. `src/main.py`. |
| `status` | string enum | no | One of `added`, `removed`, `modified`, `renamed`, `copied`, `changed`, `unchanged`. |
| `additions` | integer | no | Lines added in this file. |
| `deletions` | integer | no | Lines removed in this file. |
| `changes` | integer | no | `additions + deletions` for this file. |
| `blob_url` | string (URI) | no | Link to the file's blob view on GitHub. |
| `raw_url` | string (URI) | no | Link to the raw file content at this commit. |
| `contents_url` | string (URI) | no | Contents API URL for this file at this commit. |
| `patch` | string | not required (may be absent) | The unified diff text for the file. GitHub omits or truncates this for very large diffs. |
| `previous_filename` | string | not required (present only when `status` is `renamed`) | The file's path before the rename. |

Example row from the live docs (`status: "modified"`), quoted verbatim from the schema's example payload:
`{"filename":"file1.txt","additions":10,"deletions":2,"changes":12,"status":"modified", ..., "patch":"@@ -29,7 +29,7 @@\n....."}`

### 2.4 `verification` object

See §6 for the full field table and the complete `reason` enum.

Source for the whole of §2: https://docs.github.com/en/rest/commits/commits?apiVersion=2022-11-28 (schema and
example payloads extracted directly from the page's embedded JSON, both the "List commits" and "Get a commit"
operation blocks).

---

## 3. The core confusion: `commit.author` vs top-level `author`

This is the single fact the notebook has to land. GitHub has an entire support article dedicated to it, and its
opening sentence is the cleanest statement of the distinction available:

> "GitHub links a commit to a user by matching the email address in the commit header to an email address on a
> GitHub account. If your commits are linked to the wrong user or no user, update your Git email settings and add
> the email address to your account."

Source: https://docs.github.com/en/pull-requests/how-tos/commit-changes/troubleshooting-commits#commits-are-linked-to-the-wrong-user
(this page absorbed the older, now-redirected "Why are my commits linked to the wrong user?" article — the old
URL 301-redirects here).

The same page documents the failure modes precisely, under "Commits are not linked to any user" — GitHub literally
labels the unmatched cases for you when you inspect a commit on github.com:

> "Unrecognized author (with email address): Add the shown email address to your GitHub account. Unrecognized
> author (no email address): Set your commit email address in Git, then add that address to your GitHub account.
> Invalid email: Set a valid commit email address in Git, then add that address to your GitHub account."

And from the commit-email-address article: *"GitHub uses the email address set in your local Git configuration to
associate commits pushed from the command line with your account on GitHub."*
Source: https://docs.github.com/en/account-and-profile/how-tos/email-preferences/setting-your-commit-email-address

Putting this together with what §2 already showed from the schema:

- **`commit.author`** (and `commit.committer`) is the `Git User` type: *"Metaproperties for Git author/committer
  information."* Two free-text strings (`name`, `email`) and a date, written into the commit object by whoever ran
  `git commit` (or by whatever tool did, on their behalf). Git does not verify this in any way — anyone can
  `git config user.email "torvalds@linux-foundation.org"` and commit under that name. It is exactly as trustworthy
  as a return address written on an envelope.
- **top-level `author`** (and `committer`) is the `Simple User` type: *"A GitHub user."* GitHub tries to match
  `commit.author.email` against a verified email on a GitHub account. If it finds one, this field is that account's
  full profile object (login, id, avatar_url, …). If it can't, GitHub returns `null` — or, in some observed cases,
  an empty object `{}` rather than `null` (the schema declares `oneOf: [Simple User, Empty Object]`, `type:
  ["null","object"]`, which is why both shapes are possible; a live GitHub community discussion, "API `/commits`
  `author` and `committer` objects is empty in case of `user.email` is empty," documents the empty-object case:
  https://github.com/orgs/community/discussions/57497 — cited as a secondary corroboration, not a primary doc
  source).

### Consequences for mining research

**Count contributors by `commit.author.email` / `commit.author.name` (the git-level identity), not by the
top-level `author.login`.** Three reasons, all visible in the schema and docs above:

1. Top-level `author` is `null` for every commit whose email GitHub can't match — which includes every bot, every
   contributor who deleted their GitHub account, and every contributor who never added the commit email to their
   profile. Counting by `author.login` silently drops all of them from "who contributed."
2. `commit.author` is always present (nullable only in the unusual case the git object itself lacks it), so it is
   the only field guaranteed to exist across the whole history.
3. This is exactly what the paper does. Section 4.2.1 evaluates three identity-resolution methods — "email-based
   matching," "username and email normalization," and a machine-learning approach on "usernames, emails, and
   commit fingerprints" — all operating on the git-level identity, never on a GitHub account match
   (`paper.txt:304-319`). The lab's own extraction script confirms this in code: it pulls `%an <%ae>` (author name
   and author email) straight from `git log`, never a GitHub account field
   (`experiment_commit_analysis.py:74`, per `BUILD_LOG.md`'s file:line citation for the RQ2 pipeline).

**What breaks either way.** Using `commit.author` (git-level) means the same human can appear as several distinct
identities if they committed from different machines with different `git config` emails — which is exactly why the
paper needed identity resolution in the first place, and why three different methods were tested before picking
email+username normalization (Kruskal-Wallis, p = 0.94 across all three, `paper.txt:314`). Using top-level `author`
(GitHub account) means silently losing every unmatched commit — bots, deleted accounts, contributors who never
linked an email — from any "who are the contributors" count, which for a churn-heavy OSS project can be a large
share of the history.

---

## 4. Author vs committer, and the three dates

### What git itself says

Git's own book states the distinction in one sentence, in the chapter on viewing commit history:

> "The author is the person who originally wrote the work, whereas the committer is the person who last applied
> the work. So, if you send in a patch to a project and one of the core members applies the patch, both of you get
> credit — you as the author, and the core member as the committer."

Source: https://git-scm.com/book/en/v2/Git-Basics-Viewing-the-Commit-History

`git-commit`'s own reference page documents the two independent sets of identity/timestamp environment variables
that back these fields — `GIT_AUTHOR_NAME` / `GIT_AUTHOR_EMAIL` / `GIT_AUTHOR_DATE` and `GIT_COMMITTER_NAME` /
`GIT_COMMITTER_EMAIL` / `GIT_COMMITTER_DATE` — confirming that author and committer are two genuinely separate
records, not a display quirk. Source: https://git-scm.com/docs/git-commit

### When they differ

An MSR-community paper puts the operational cause plainly, in its introduction:

> "Depending on the source of the data, there may be errors or inconsistencies in the time components. For
> example, the Git version control system (VCS) allows users to specify both the authored and committed dates when
> creating new commits. It also allows editing the existing commit graph (rebasing) which allows for modification
> of the timestamps of older commits."

Source: Flint, Chauhan, Dyer, *"Escaping the Time Pit: Pitfalls and Guidelines for Using Time-Based Git Data,"*
MSR 2021 (arXiv:2103.11339, page 1). https://arxiv.org/abs/2103.11339

Concretely, author date and committer date diverge whenever a commit's content was created at one moment and
mechanically re-applied at another:

- **Applying a patch / `git am`** — the classic case in git's own book quote above: the patch author's date stays,
  the applier becomes committer with today's date.
- **Cherry-pick** — the author and author date carry over from the original commit; the committer and committer
  date become whoever ran `git cherry-pick`, at the time they ran it.
- **Rebase** — every rebased commit keeps its original author/author date, but gets a new committer date (the
  rebase's run time), because git recreates each commit on top of a new parent.
- **Amend** (`git commit --amend`) — by default the author and author date are preserved (unless `--reset-author`
  is passed, which `git-commit`'s docs describe as declaring "the authorship of the resulting commit now belongs to
  the committer" — quoted from https://git-scm.com/docs/git-commit); the committer date always updates to the
  amend's run time.
- **Merging via GitHub's web UI** — GitHub's own docs list three PR-merge strategies and what each does to history:
  *"Merge commit — Preserves every commit from the pull request branch and adds an explicit merge point,"*
  *"Squash and merge — Combines all commits in the pull request into a single commit on the base branch,"*
  *"Rebase and merge — Adds each commit onto the base branch without a merge commit, for a linear history."*
  Source: https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/incorporating-changes-from-a-pull-request/about-pull-request-merges.
  Squash-and-merge is the sharpest case for this notebook: several contributors' original commits, each with its
  own author, collapse into one new commit, so whatever the original authors were becomes at best a mention in the
  squashed message — the resulting single commit has one author and one committer, both typically the person who
  clicked the button, dated at merge time. (This mechanism, not the docs page itself, is why a public GitHub issue
  titled "Pull request 'Squash and merge' button changes author details" exists: https://github.com/isaacs/github/issues/1368
  — cited as corroboration of observed behavior, not as a primary doc source.)

### The (nonexistent) third date — "pushed"

A beginner's instinct is to assume there is a "pushed" timestamp on a commit, since GitHub obviously knows when a
commit arrived on its servers. There is no such field on a commit object — nothing in §2's table exposes a push
time. The closest thing GitHub exposes is `pushed_at` on the **repository** object (`GET /repos/{owner}/{repo}`,
covered in notebook 04), which is a single timestamp for the whole repo's last push, not a per-commit field. This
gap is worth stating outright: `commit.author.date` and `commit.committer.date` are the only two timestamps a
commit carries: when the change was written, and when the commit object was last created/modified. When either
notebook or a learner says "the commit date," they should be made to say which one.

### Which one should a mining study use

The same MSR paper gives a direct recommendation, in its discussion of guidelines (Section VI, subsection "Ordering
on Author Date"):

> "Git commits store two timestamps: the author date and the committer date. The author date is the date the
> commit was originally made. The committer date is essentially the last date the commit was modified. Certain
> commands, e.g. cherry picking and rebasing, modify the commits and thus will change the committer date. We
> recommend most studies utilize the author date instead of committer date. Most of the time, the two dates are
> identical. However, for repositories with rebase-heavy workflows, such as those utilizing Gerrit and similar
> review platforms, techniques such as those recommended by Paixao and Maia [16] might be required."

Source: Flint, Chauhan, Dyer, MSR 2021, page 9. https://arxiv.org/abs/2103.11339

The lab's own pipeline follows exactly this recommendation, in code rather than in a stated policy: its `git log`
extraction format string is `'... "date": "%ad" ...'` — `%ad` is git's placeholder for the **author date**, not
`%cd` (committer date) — confirmed by direct grep of `experiment_commit_analysis.py:74` this session. The paper's
prose never states which date it uses (`paper.txt` has no sentence naming "author date" or "committer date"
explicitly), so this is a fact recovered from the implementation, not from the text — worth flagging in the
notebook as `[author: paper.txt does not state which date it uses; the extraction script's %ad confirms author
date was used in practice]` if the notebook asserts it as the paper's choice.

---

## 5. When `stats` and `files` appear

This was checked directly against the two operations' response schemas as embedded in the live docs page, not
inferred from prose. The **List commits** operation's response schema — reused from the same `Commit` type as
"Get a commit," since GitHub's OpenAPI spec shares one type across both operations — technically *declares*
`stats` and `files` as available properties, but the **example response GitHub itself publishes for List commits
has no `stats` or `files` keys at all**; its example object ends after `parents`. The **Get a commit** example
response, fetched from the same page, explicitly includes both:

```
"parents":[...],
"stats":{"additions":104,"deletions":4,"total":108},
"files":[{"filename":"file1.txt","additions":10,"deletions":2,"changes":12,"status":"modified", ...}]
```

— this is GitHub's own worked example for `GET /repos/{owner}/{repo}/commits/{ref}` (source, same page:
https://docs.github.com/en/rest/commits/commits?apiVersion=2022-11-28), and it is the one authoritative place that
demonstrates `stats`/`files` actually populate only on the single-commit call. This matches the well-established
community understanding (see the search results surfaced this session, e.g. multiple StackOverflow/GitHub-issue
threads asking "why doesn't `/commits` return stats") but the example payload above is the primary-source evidence,
seen directly.

**Practical consequence, and why the tutorial series clones instead of hitting the API per-commit for churn:** to
get `stats.additions`/`stats.deletions` for every commit of a project, you need one `GET .../commits/{ref}` call
*per commit*, not one call per page of 100. A project with 10,000 commits needs roughly 10,000 requests just for
churn, chewing through the 5,000/hour authenticated rate limit (notebook 02) in two hours even before you touch any
other data. The paper states its own reason for avoiding this outright: *"The locally cloned repositories reduced
the mining time to obtain all commits"* (`paper.txt:265`). `git log --numstat` on a local clone gets every commit's
per-file insertions/deletions in a single process invocation, independent of commit count and with no rate limit —
this is exactly the trade-off notebook 06 teaches.

### The `files` array limit

Quoted verbatim from the "Get a commit" section of the live docs:

> "If there are more than 300 files in the commit diff and the default JSON media type is requested, the response
> will include pagination link headers for the remaining files, up to a limit of 3000 files. Each page contains
> the static commit information, and the only changes are to the file listing."

Source: https://docs.github.com/en/rest/commits/commits?apiVersion=2022-11-28 ("Get a commit" section note block).

So: 300 files per page, paginated via the same `Link` header mechanism as §6, capped entirely at 3000 files. A
commit that touches more than 3000 files (a large vendored-dependency bump, for instance) will not expose every
file through this endpoint at all.

---

## 6. Pagination with `Link` headers

GitHub's pagination guide explains the mechanism plainly:

> "When a response from the REST API would include many results, GitHub will paginate the results and return a
> subset of the results. For example, `GET /repos/octocat/Spoon-Knife/issues` will only return 30 issues from the
> octocat/Spoon-Knife repository even though the repository includes over 1600 open issues."
>
> "You can use the link header from the response to request additional pages of data."

The exact header format, quoted verbatim from a worked example on the same page:

```
link: <https://api.github.com/repositories/1300192/issues?page=2>; rel="prev", <https://api.github.com/repositories/1300192/issues?page=4>; rel="next", <https://api.github.com/repositories/1300192/issues?page=515>; rel="last", <https://api.github.com/repositories/1300192/issues?page=1>; rel="first"
```

The page explains each relation:

> "The URL for the previous page is followed by `rel="prev"`. The URL for the next page is followed by
> `rel="next"`. The URL for the last page is followed by `rel="last"`. The URL for the first page is followed by
> `rel="first"`."

And on why you should not hand-build page URLs yourself, the page is explicit that the query parameter *names*
themselves are not something you can assume:

> "The URLs in the link header use query parameters to indicate which page of results to return. The query
> parameters in the link URLs may differ between endpoints, however each paginated endpoint will use the `page`,
> `before`/`after`, or `since` query parameters... In all cases, you can use the URLs in the link header to fetch
> additional pages of results."

Combined with the direct instruction earlier on the page — *"You can use the URLs from the link header to request
another page of results"* — the guidance amounts to: treat the `Link` header's URLs as opaque, ready-to-use links,
not a template you reconstruct with your own pagination scheme, because the parameter name backing "next page" is
not guaranteed to be `page` on every endpoint.

Source: https://docs.github.com/en/rest/using-the-rest-api/using-pagination-in-the-rest-api?apiVersion=2022-11-28

**Max `per_page`:** 100, per the commits endpoint's own parameter description quoted in §1: *"The number of
results per page (max 100)."* Default, if omitted, is 30.

### Parsing a `Link` header in Python

The `requests` library parses this automatically; its own documentation uses GitHub's pagination as the worked
example:

```python
>>> url = 'https://api.github.com/users/kennethreitz/repos?page=1&per_page=10'
>>> r = requests.head(url=url)
>>> r.headers['link']
'<https://api.github.com/users/kennethreitz/repos?page=2&per_page=10>; rel="next", <https://api.github.com/users/kennethreitz/repos?page=6&per_page=10>; rel="last"'
```

> "Requests will automatically parse these link headers and make them easily consumable:"
>
> ```python
> >>> r.links["next"]
> {'url': 'https://api.github.com/users/kennethreitz/repos?page=2&per_page=10', 'rel': 'next'}
> >>> r.links["last"]
> {'url': 'https://api.github.com/users/kennethreitz/repos?page=7&per_page=10', 'rel': 'last'}
> ```

Source: https://requests.readthedocs.io/en/latest/user/advanced/ ("Link Headers" section). This means the idiomatic
loop is `while "next" in response.links: response = requests.get(response.links["next"]["url"], ...)` — never
string-formatting a `?page=N` URL by hand.

---

## 7. `verification` object

Field table, quoted verbatim from the live docs' "Signature verification object" note (present on both the List
commits and Get a commit sections of the page):

| Field | Type | Description (verbatim) |
|---|---|---|
| `verified` | boolean | "Indicates whether GitHub considers the signature in this commit to be verified." |
| `reason` | string | "The reason for verified value. Possible values and their meanings are enumerated in table below." |
| `signature` | string, nullable | "The signature that was extracted from the commit." |
| `payload` | string, nullable | "The value that was signed." |
| `verified_at` | string, nullable | "The date the signature was verified by GitHub." |

Full `reason` enum, quoted verbatim:

| Value | Meaning (verbatim) |
|---|---|
| `expired_key` | "The key that made the signature is expired." |
| `not_signing_key` | 'The "signing" flag is not among the usage flags in the GPG key that made the signature.' |
| `gpgverify_error` | "There was an error communicating with the signature verification service." |
| `gpgverify_unavailable` | "The signature verification service is currently unavailable." |
| `unsigned` | "The object does not include a signature." |
| `unknown_signature_type` | "A non-PGP signature was found in the commit." |
| `no_user` | "No user was associated with the `committer` email address in the commit." |
| `unverified_email` | "The `committer` email address in the commit was associated with a user, but the email address is not verified on their account." |
| `bad_email` | "The `committer` email address in the commit is not included in the identities of the PGP key that made the signature." |
| `unknown_key` | "The key that made the signature has not been registered with any user's account." |
| `malformed_signature` | "There was an error parsing the signature." |
| `invalid` | "The signature could not be cryptographically verified using the key whose key-id was found in the signature." |
| `valid` | "None of the above errors applied, so the signature is considered to be verified." |

Note that `no_user`, `unverified_email`, and `bad_email` all key off the **`committer`** email specifically, not
the author — worth flagging next to §3/§4, since it means signature verification is tied to whoever applied the
commit, not necessarily whoever wrote it.

The vast majority of commits in a typical OSS project will show `"verified": false, "reason": "unsigned"` — signing
is opt-in and most contributors never configure it. GitHub's own example payload for both List commits and Get a
commit uses exactly this: `"verification":{"verified":false,"reason":"unsigned","signature":null,"payload":null,"verified_at":null}`.

Source: https://docs.github.com/en/rest/commits/commits?apiVersion=2022-11-28

---

## 8. Which fields the paper's metrics consume

| Paper metric | API field(s) that would supply it | Where the paper says it | Is the API sufficient? |
|---|---|---|---|
| Commit count | Count of `sha` entries across every page of `GET /repos/{owner}/{repo}/commits` (no single field holds this — you count list items) | "OSS4SG projects exhibit significantly higher commit counts—twice as many as conventional OSS" (`paper.txt:498-500`) | Yes, but slow: a project with thousands of commits needs the full paginated crawl, not one call. |
| Commit message length | `commit.message`, string, length taken over it | "the average commit message length is statistically significant... commit messages in OSS4SG projects are 50% longer" (`paper.txt:515-518`) | Yes — present on both List and Get, no extra call needed. |
| Code churn (insertions + deletions) | `stats.additions` + `stats.deletions` (or per-file `files[].additions`/`.deletions` for finer-grained work) | "code churn (sum of insertions and deletions)... commit additions and deletions are highly correlated, both are necessary to calculate code churn" (`paper.txt:622-624`) | **No, not at scale.** Only the single-commit endpoint carries `stats`/`files` (§5) — one request per commit. This is the concrete reason the paper clones repositories instead (`paper.txt:265`, and see notebook 06). |
| Commit dates (life-stage windows, daily time series) | `commit.author.date` (recommended, §4) or `commit.committer.date` | Daily commit-frequency series and life-stage segmentation, `paper.txt:635-648`, `paper.txt:612-621` | Yes — present on both endpoints, no extra call. |
| Contributor identity (for core/casual split, join/leave, cross-project participation) | `commit.author.name` + `commit.author.email` (git-level identity, §3) — **not** top-level `author.login` | Identity resolution via "email-based matching" and "username and email normalization," `paper.txt:304-319`; confirmed in code as `%an <%ae>` from `git log`, `experiment_commit_analysis.py:74` | Yes for the raw strings, but the paper still has to run its own normalization on top — the API does no identity resolution for you, and top-level `author` would silently drop unmatched contributors (§3). |

---

## 9. Beginner misconceptions

1. **"The API gives me every commit."** It gives every commit reachable from the branch you asked for (`sha`
   parameter, default the repository's default branch), and only one page at a time (default 30, max 100 per
   page, §1/§6). Commits on other branches, or ones that were rebased away, will not appear.
2. **"`author` in the response is the GitHub user who wrote the commit."** It is GitHub's best-effort *match* of
   the git-level `commit.author.email` to an account, and it is `null` for bots, deleted accounts, and anyone whose
   commit email was never added to a GitHub profile (§3).
3. **"The date on a commit is when it was pushed."** There is no per-commit "pushed" field at all. There are only
   `commit.author.date` and `commit.committer.date` (§4); the closest thing to a push time is the whole-repository
   `pushed_at` field on a completely different endpoint (`GET /repos/{owner}/{repo}`, notebook 04).
4. **"`stats` and `files` come back with the list endpoint."** They do not — confirmed directly against GitHub's
   own example payloads in §5. Only `GET /repos/{owner}/{repo}/commits/{ref}` returns them.
5. **"Author date and committer date are basically the same thing, just named differently."** They record two
   different events — who wrote the change vs. who last applied it — and diverge routinely under rebase,
   cherry-pick, patch application, and squash/rebase merges (§4).
6. **"If `commit.author.email` looks like a real email, the commit is verified/trustworthy."** Nothing about
   `commit.author`/`commit.committer` is checked by git or GitHub — it is free text set by whoever ran the commit
   (§3). Verification (§7) is a separate, opt-in, cryptographic-signature mechanism (`verification.verified`), and
   even that only vouches for the **committer**'s email, not the author's.
7. **"I can build page 2's URL myself by appending `?page=2`."** Query parameter names for pagination are not
   guaranteed to be `page` on every endpoint (some use `before`/`after` or `since`) — GitHub's own guidance is to
   follow the URLs the `Link` header hands you, not to reconstruct them (§6).
8. **"A merge commit has one parent, just like a regular commit."** `parents` is an array precisely because merge
   commits have two or more (§2.1); zero parents marks the very first commit of a repository's history.
9. **"`node_id` is just another ID for the same commit, like a second SHA."** It's a different namespace entirely —
   GitHub's global GraphQL node identifier, not derived from git at all, used to look the same object up through
   the GraphQL API instead of REST (§2.1, sourced from GitHub's node-ID guide).
10. **"The `files` array always has every changed file."** It's capped at 300 per page (paginated up to 3000
    total) — a commit that touches more files than that will not show all of them through this endpoint (§5).

---

## Facts this notebook may assert

1. `GET /repos/{owner}/{repo}/commits` accepts query parameters `sha`, `path`, `author`, `committer`, `since`,
   `until`, `per_page` (max 100, default 30), `page` (default 1), with the exact descriptions in §1.
   Source: https://docs.github.com/en/rest/commits/commits?apiVersion=2022-11-28
2. `since`/`until` expect ISO 8601 timestamps in the form `YYYY-MM-DDTHH:MM:SSZ`, valid between 1970-01-01 and
   2099-12-31. Source: https://docs.github.com/en/rest/commits/commits?apiVersion=2022-11-28
3. The full commit response schema — `sha`, `node_id`, `url`, `html_url`, `comments_url`, `commit.{author,
   committer, message, tree, comment_count, verification}`, top-level `author`/`committer`, `parents`, `stats`,
   `files` — matches §2's tables, extracted directly from the docs' embedded OpenAPI schema and example payloads.
   Source: https://docs.github.com/en/rest/commits/commits?apiVersion=2022-11-28
4. `commit.author`/`commit.committer` use the `Git User` schema, documented as "Metaproperties for Git author/committer
   information" — plain `name`/`email`/`date` strings with no link to a GitHub account.
   Source: https://docs.github.com/en/rest/commits/commits?apiVersion=2022-11-28
5. Top-level `author`/`committer` use the `Simple User` schema ("A GitHub user"), are nullable, and can also
   appear as an empty object. GitHub matches them by email: "GitHub links a commit to a user by matching the email
   address in the commit header to an email address on a GitHub account."
   Source: https://docs.github.com/en/pull-requests/how-tos/commit-changes/troubleshooting-commits#commits-are-linked-to-the-wrong-user
6. Git's own documentation defines author as "the person who originally wrote the work" and committer as "the
   person who last applied the work." Source: https://git-scm.com/book/en/v2/Git-Basics-Viewing-the-Commit-History
7. Author date and committer date are backed by separate environment variables (`GIT_AUTHOR_DATE` /
   `GIT_COMMITTER_DATE`) and diverge under rebase, cherry-pick, patch application, and amend.
   Source: https://git-scm.com/docs/git-commit
8. MSR-community guidance (Flint, Chauhan, Dyer, MSR 2021) recommends using author date over committer date for
   most studies, because committer date changes under rebase/cherry-pick while author date does not.
   Source: https://arxiv.org/abs/2103.11339
9. GitHub's example response for "List commits" contains no `stats` or `files` keys; GitHub's example response for
   "Get a commit" contains both, populated (`stats.additions=104, deletions=4, total=108`, with a `files` array).
   Source: https://docs.github.com/en/rest/commits/commits?apiVersion=2022-11-28
10. The `files` array is capped: "If there are more than 300 files in the commit diff and the default JSON media
    type is requested, the response will include pagination link headers for the remaining files, up to a limit of
    3000 files." Source: https://docs.github.com/en/rest/commits/commits?apiVersion=2022-11-28
11. GitHub paginates via a `Link` response header with `rel="next"`, `rel="prev"`, `rel="first"`, `rel="last"`, and
    recommends using the URLs it provides rather than reconstructing them, since the underlying query parameter
    name is not guaranteed to be `page` on every endpoint.
    Source: https://docs.github.com/en/rest/using-the-rest-api/using-pagination-in-the-rest-api?apiVersion=2022-11-28
12. Maximum `per_page` for the commits list endpoint is 100.
    Source: https://docs.github.com/en/rest/commits/commits?apiVersion=2022-11-28
13. Python's `requests` library exposes parsed pagination links via `response.links["next"]["url"]`, documented
    using GitHub's own API as the worked example.
    Source: https://requests.readthedocs.io/en/latest/user/advanced/
14. The `verification` object has fields `verified`, `reason`, `signature`, `payload`, `verified_at`, and 13
    possible `reason` values, all quoted in full in §7.
    Source: https://docs.github.com/en/rest/commits/commits?apiVersion=2022-11-28
15. Three of the `verification.reason` values (`no_user`, `unverified_email`, `bad_email`) are keyed on the
    **committer**'s email specifically. Source: https://docs.github.com/en/rest/commits/commits?apiVersion=2022-11-28
16. `node_id` is a GraphQL global node ID, distinct from the git SHA: "In REST, the global node ID field is named
    `node_id`. In GraphQL, it's an `id` field on the node interface."
    Source: https://docs.github.com/en/graphql/guides/using-global-node-ids
17. The paper states its reason for mining commits from local clones rather than the API: "The locally cloned
    repositories reduced the mining time to obtain all commits." Source: `paper.txt:265`.
18. The paper's identity resolution operates on git-level author identity (email/username normalization), not on
    GitHub account matching, and tested three methods with statistically indistinguishable results
    (Kruskal-Wallis, p = 0.94). Source: `paper.txt:304-319` (p = 0.94 at `paper.txt:314`).
19. The lab's own RQ2 extraction script pulls the **author** date (`%ad` in its `git log` format string), not the
    committer date. Source: `experiment_commit_analysis.py:74`.
20. GitHub documents three pull-request merge strategies with different effects on commit history: "Merge commit,"
    "Squash and merge," and "Rebase and merge," quoted in full in §4.
    Source: https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/incorporating-changes-from-a-pull-request/about-pull-request-merges

---

## Open items for the drafting agent

- `paper.txt` never states explicitly whether its own daily-commit-frequency and life-stage analyses use author
  date or committer date — fact 19 above (the `%ad` in the extraction script) is the only direct evidence, and it
  is a code fact, not a paper-text fact. The notebook should present this distinction clearly rather than assert
  the paper "used author date" as if the paper's prose said so.
- The commits endpoint's `author`/`committer` **query parameters** (§1: filter by GitHub username or email) are a
  different thing from the **response fields** of the same names (§2, §3). Both notebook prose and any code sample
  should be careful never to let a variable named `author` silently mean both across one cell.
