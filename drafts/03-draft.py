#%% md
# 03. Commits through the API

A commit that comes back from GitHub's API spreads its fields over three levels, and two of
those fields are called `author`. They are not the same thing.
One is a name and an email typed into a git config file by whoever ran `git commit`, and
nothing checks it. The other is a GitHub account, and it is `null` whenever GitHub cannot
match that email to one. Count contributors by the wrong one and every bot, every deleted
account and every person who never linked their commit email disappears from the count
without an error message.

Three things happen on this page. You build a scrollable table of forty six fields across
the two commit endpoints, forty three of them carrying the type and nullability GitHub's
own OpenAPI schema gives them [2] and three read off the cached response, because the
schema material behind this notebook names those three without their types. No single
response carries all forty six: the list endpoint returns nine top-level keys and the
single-commit endpoint eleven. You
watch 60 cached commits from two real repositories show you the difference between the two
`author` fields, and between the two dates every commit carries. Then you compute, from
three numbers and one division, how long it would take to pull line counts for this
paper's whole corpus through the API [1]. That last number is the reason notebook 06
clones repositories instead of calling endpoints.

Nothing here touches the network. Every response was fetched once and written to
`../data/cache/`, so this notebook runs with the wifi off and with no token.

## Setup

Three imports and a path. `tutorial.github_api` wraps the request, holds the cache, and
reads your token from a `.env` file if you have one, which keeps tokens out of notebooks
where they get committed by accident. `get()` returns a pair: the parsed JSON, and a
string saying whether it came from `cache` or `network`. Watch that second value on every
call in this notebook. It should read `cache` every time.

The header block that wrapper sends pins `X-GitHub-Api-Version: 2022-11-28`. GitHub
date-versions its REST API, and requests without that header default to exactly that
version [12], so pinning it costs nothing and stops a future release from changing what
these cells print.

#%% code
import sys

sys.path.insert(0, "..")

import pandas as pd
import requests

from tutorial import github_api as gh
from tutorial.checks import check, close_to

gh.offline_banner(gh.get_token())

#%% md
## What is in the cache

Two repositories, chosen because they behave differently in ways this notebook needs.

`chaynHQ/little-window` is an OSS4SG project: a chatbot for survivors of domestic abuse.
`philc/vimium` is a conventional OSS project: keyboard shortcuts for Chrome. For each one
the cache holds a page of 30 commits from the list endpoint, and the full single-commit
response for the newest of those 30.

That gives four objects and two endpoints, which is what the rest of the page needs.

#%% code
little_window, source_a = gh.get("/repos/chaynHQ/little-window/commits",
                                 params={"page": 1, "per_page": 30})
vimium, source_b = gh.get("/repos/philc/vimium/commits",
                          params={"page": 1, "per_page": 30})

print(f"little-window  {len(little_window):>3} commits  from {source_a}")
print(f"vimium         {len(vimium):>3} commits  from {source_b}")

#%% md
The list endpoint returns a JSON array, so `little_window` is a Python list of dicts and
`little_window[0]` is the newest commit on the default branch. The single-commit endpoint
returns one object, so the two variables below are dicts, not lists.

Both single commits are the newest commit of their repository, which means the same commit
is about to appear in two shapes.

#%% code
lw_sha = little_window[0]["sha"]
vi_sha = vimium[0]["sha"]

lw_one, source_c = gh.get(f"/repos/chaynHQ/little-window/commits/{lw_sha}")
vi_one, source_d = gh.get(f"/repos/philc/vimium/commits/{vi_sha}")

print(f"little-window {lw_sha[:7]}  {len(lw_one)} top-level keys  from {source_c}")
print(f"vimium        {vi_sha[:7]}  {len(vi_one)} top-level keys  from {source_d}")

#%% md
## The three levels

Nine keys came back from the list endpoint and eleven from the single-commit endpoint. The
two extra keys are the whole second half of this notebook, so hold that thought.

Every commit response is organised in three levels, and GitHub's schema gives each level a
name it uses consistently across its documentation [2].

The **top level** is GitHub's view of the commit: identifiers, URLs, and the accounts it
managed to match. The **`commit` object** underneath it is git's own view: the raw fields
that live inside the commit object in the repository, which GitHub reads and does not
write. The **account objects** at `author` and `committer` use a schema GitHub calls
`Simple User`, documented as "A GitHub user", while the ones at `commit.author` and
`commit.committer` use a different schema called `Git User`, documented as
"Metaproperties for Git author/committer information" [2].

Two schemas, two levels, both named author. Print the top-level keys and the nesting shows
up on its own.

#%% code
for key, value in little_window[0].items():
    kind = type(value).__name__
    detail = f"{len(value)} keys" if isinstance(value, dict) else ""
    print(f"  {key:<14} {kind:<6} {detail}")

#%% md
## The field table

What follows is the centrepiece of this notebook: every documented field, its type,
whether it can be null, and what it holds. The types and the nullability come from the
OpenAPI schema GitHub embeds in its own documentation page [2], with three exceptions
marked in place where they arrive, not from looking at one response and guessing. Those
two sources disagree more often than you would like. A field
that happens to be filled in on the commit in front of you is not a field that is always
filled in.

The table is built as a plain Python list of tuples across the next six cells, one group
per level, then handed to pandas at the end. Reading it as source is part of the point:
there is no magic between GitHub's documentation and the rows below.

Start with the top level, eleven fields.

#%% code
FIELDS = [
    ("url", "string (URI)", "no (required)", "API URL for this commit resource"),
    ("sha", "string", "no (required)", "the 40 character SHA-1 that names this commit"),
    ("node_id", "string", "no (required)", "GraphQL global node ID, a different namespace from the SHA"),
    ("html_url", "string (URI)", "no (required)", "the github.com page a human clicks"),
    ("comments_url", "string (URI)", "no (required)", "API URL listing comments left on this commit"),
    ("commit", "object", "no (required)", "git's own view of the commit, see the next group"),
    ("author", "object (Simple User)", "yes, or empty {}", "GitHub account matched to the author email, null when no match"),
    ("committer", "object (Simple User)", "yes, or empty {}", "GitHub account matched to the committer email"),
    ("parents", "array of objects", "no (required)", "the commits this one was built on, 0, 1, or 2 and up"),
    ("stats", "object", "list endpoint omits it", "additions, deletions and total across the whole commit"),
    ("files", "array of objects", "list endpoint omits it", "per-file changes, see the Diff Entry group"),
]

print(f"{len(FIELDS)} top-level fields")

#%% md
One row in that group is worth a second look. `node_id` is not a second SHA. It is
GitHub's global identifier for the same object in its GraphQL API, a different namespace
entirely: "In REST, the global node ID field is named `node_id`. In GraphQL, it's an `id`
field on the node interface" [10]. Carry that string into a GraphQL query and you get the
same commit back.

Ten more rows cover what sits under `commit`: its own seven keys, plus the three
sub-fields of `commit.author`. These are git's fields, written into the repository by the
`git commit` that created them, and read back by GitHub without modification. `tree`
points at the snapshot of the whole file structure at this commit, which is a different
object in a different API.

The three sub-fields of `commit.author` have the same shape on `commit.committer`, so the
table lists them once.

#%% code
FIELDS += [
    ("commit.url", "string (URI)", "no (required)", "API URL of the raw git object, a lower-level endpoint"),
    ("commit.author", "object (Git User)", "yes", "who wrote the change, as git records it"),
    ("commit.author.name", "string", "see parent", "free text from git config user.name, unchecked"),
    ("commit.author.email", "string", "see parent", "free text from git config user.email, unchecked"),
    ("commit.author.date", "string (date-time)", "see parent", "ISO 8601 timestamp of when the change was authored"),
    ("commit.committer", "object (Git User)", "yes", "who applied the change, same three sub-fields"),
    ("commit.message", "string", "no (required)", "the full raw message, first line and body, as typed"),
    ("commit.tree", "object", "no (required)", "{sha, url} of the file-structure snapshot at this commit"),
    ("commit.comment_count", "integer", "no (required)", "how many comments were left on this commit"),
    ("commit.verification", "object", "no (required)", "GPG or SSH signature check result, see below"),
]

print(f"{len(FIELDS)} fields so far")

#%% md
Now the account objects. GitHub's schema calls this type `Simple User` and describes it in
two words, "A GitHub user", and the research behind this notebook names three of its
fields without giving their types. Those three rows therefore take their type from the
cached response rather than from the schema, which is a smaller claim and is marked as
such here so you know which is which.

The full object carries a good deal more than three keys, almost all of them URLs pointing
back into other parts of the API. Print them next to the table rows and the proportion is
the lesson.

#%% code
FIELDS += [
    ("author.login", "string (from the cached response)", "set when author is not null", "the GitHub username, for example philc"),
    ("author.id", "integer (from the cached response)", "set when author is not null", "GitHub's numeric account ID, stable across renames"),
    ("author.avatar_url", "string (from the cached response)", "set when author is not null", "the profile picture URL"),
]

print(f"{len(lw_one['author'])} keys in the cached account object:")
print(", ".join(sorted(lw_one["author"])))

#%% md
Nineteen keys, of which `login` and `id` do the work. The numeric `id` is the one to store
if you are keeping a record: a person can change their username, and every URL above
changes with it, but the `id` does not move.

Three small groups left. `parents` is an array because a merge commit has two entries in
it and the very first commit of a repository has none. `stats` holds three integers and
appears only on the single-commit endpoint, which is the asymmetry this notebook turns on
shortly.

#%% code
FIELDS += [
    ("parents[].sha", "string", "no (required)", "SHA of one parent commit"),
    ("parents[].url", "string (URI)", "no (required)", "API URL of that parent"),
    ("parents[].html_url", "string (URI)", "present, not marked required", "github.com page for that parent"),
    ("stats.total", "integer", "list endpoint omits it", "additions plus deletions for the whole commit"),
    ("stats.additions", "integer", "list endpoint omits it", "lines added across every file"),
    ("stats.deletions", "integer", "list endpoint omits it", "lines removed across every file"),
]

print(f"{len(FIELDS)} fields so far")

#%% md
Eleven fields describe one changed file. GitHub calls this type `Diff Entry`. Two of the
eleven are conditional, and both conditions bite in practice: `patch` goes missing on
diffs GitHub considers too large, and `previous_filename` appears only when a file was
renamed.

There is a ceiling on the array itself, quoted from the documentation [2]: "If there are
more than 300 files in the commit diff and the default JSON media type is requested, the
response will include pagination link headers for the remaining files, up to a limit of
3000 files." A commit that touches more than 3000 files will not show you all of them
through this endpoint at all.

#%% code
FIELDS += [
    ("files[].sha", "string", "yes", "blob SHA of the file's new content"),
    ("files[].filename", "string", "no", "path of the file, for example src/main.py"),
    ("files[].status", "string enum", "no", "added, removed, modified, renamed, copied, changed, unchanged"),
    ("files[].additions", "integer", "no", "lines added in this file"),
    ("files[].deletions", "integer", "no", "lines removed in this file"),
    ("files[].changes", "integer", "no", "additions plus deletions for this file"),
    ("files[].blob_url", "string (URI)", "no", "github.com view of the file at this commit"),
    ("files[].raw_url", "string (URI)", "no", "raw file content at this commit"),
    ("files[].contents_url", "string (URI)", "no", "Contents API URL for this file"),
    ("files[].patch", "string", "may be absent", "the unified diff text, omitted or cut short on large diffs"),
    ("files[].previous_filename", "string", "only when status is renamed", "the path the file had before the rename"),
]

print(f"{len(FIELDS)} fields so far")

#%% md
Five fields for the signature check, and three of the five are nullable. On an unsigned
commit, which is most commits, `signature`, `payload` and `verified_at` are all `null` at
once.

#%% code
FIELDS += [
    ("commit.verification.verified", "boolean", "no", "whether GitHub considers the signature verified"),
    ("commit.verification.reason", "string enum", "no", "one of thirteen values, listed below"),
    ("commit.verification.signature", "string", "yes", "the signature extracted from the commit"),
    ("commit.verification.payload", "string", "yes", "the value that was signed"),
    ("commit.verification.verified_at", "string", "yes", "the date GitHub verified the signature"),
]

fields = pd.DataFrame(FIELDS, columns=["field", "type", "nullable", "what it holds"])
print(fields.shape)

#%% md
Forty six rows and four columns. Scroll it, and come back to it whenever a later notebook
names a field you do not recognise.

#%% code
pd.set_option("display.max_rows", 60)
pd.set_option("display.max_colwidth", 62)

fields

#%% md
One slice of that table is worth pulling out on its own, because it is the one that breaks
code. A third of the forty six fields can legitimately be absent or null, and the two you
will meet first are the two `author` fields.

#%% code
maybe_missing = fields[~fields["nullable"].str.startswith(("no", "see", "set", "present"))]

print(f"{len(maybe_missing)} of {len(fields)} fields can be absent or null")
maybe_missing[["field", "nullable"]]

#%% md
## The thirteen reasons

`verification.reason` is an enum with thirteen values, quoted here from GitHub's
documentation [2]. Three of them, `no_user`, `unverified_email` and `bad_email`, are keyed
on the **committer's** email specifically, not the author's. Signature verification
vouches for whoever applied the commit, which is not always whoever wrote it.

#%% code
REASONS = [
    ("valid", "None of the above errors applied, so the signature is considered to be verified."),
    ("unsigned", "The object does not include a signature."),
    ("expired_key", "The key that made the signature is expired."),
    ("not_signing_key", 'The "signing" flag is not among the usage flags in the GPG key that made the signature.'),
    ("unknown_key", "The key that made the signature has not been registered with any user's account."),
    ("unknown_signature_type", "A non-PGP signature was found in the commit."),
    ("malformed_signature", "There was an error parsing the signature."),
    ("invalid", "The signature could not be cryptographically verified using the key whose key-id was found in the signature."),
    ("no_user", "No user was associated with the `committer` email address in the commit."),
    ("unverified_email", "The `committer` email address in the commit was associated with a user, but the email address is not verified on their account."),
    ("bad_email", "The `committer` email address in the commit is not included in the identities of the PGP key that made the signature."),
    ("gpgverify_error", "There was an error communicating with the signature verification service."),
    ("gpgverify_unavailable", "The signature verification service is currently unavailable."),
]

pd.DataFrame(REASONS, columns=["reason", "GitHub's description"])

#%% md
Two of those thirteen turn up in the cache. Before running the next cell, predict which
two, and predict which repository produces which.

#%% code
signing = pd.DataFrame(
    [{"repo": repo, "committer.login": (c["committer"] or {}).get("login"),
      "verified": c["commit"]["verification"]["verified"],
      "reason": c["commit"]["verification"]["reason"]}
     for repo, commits in [("little-window", little_window), ("vimium", vimium)]
     for c in commits])

signing.value_counts().to_frame("commits")

#%% md
Twenty eight of little-window's thirty commits are `verified: true` with reason `valid`,
and the committer account on all twenty eight is one login, `web-flow`. That login is not
any of the three accounts those same thirty commits give as author, which are `sophieheb`,
`dependabot[bot]` and `snyk-bot`. Whatever `web-flow` is, it applied and signed commits
written by three different people, so the signature says nothing about any of the three.

The other two little-window commits and all thirty vimium commits read `unsigned`. On both
of little-window's two the committer login is `sophieheb`, the same account as the author.

So `verified: true` here does not mean a human proved their identity. It means one
particular committer applied the commit, and the column tells you about that committer
rather than about the author. Reading it as a trust signal about the author is the mistake
it invites.

## Identity, the field that breaks contributor counts

Here is GitHub's own sentence, and it is the cleanest statement of the mechanism [3]:

> "GitHub links a commit to a user by matching the email address in the commit header to
> an email address on a GitHub account. If your commits are linked to the wrong user or no
> user, update your Git email settings and add the email address to your account."

The commit header is written by git on the machine where the commit was made. GitHub reads
it afterwards and tries to find a matching account: "GitHub uses the email address set in
your local Git configuration to associate commits pushed from the command line with your
account on GitHub" [4].

Two fields, two different guarantees. `commit.author.name` and `commit.author.email` are
free text that git never checked. Anyone can set `git config user.email` to any address
and commit under it. The top-level `author.login` is the result of GitHub's lookup, and
lookups fail.

Put all 60 cached commits into one table and take the distinct rows.

#%% code
def identity_rows(commits, repo):
    rows = []
    for c in commits:
        account = c["author"]
        rows.append({"repo": repo,
                     "commit.author.name": c["commit"]["author"]["name"],
                     "commit.author.email": c["commit"]["author"]["email"],
                     "author.login": account["login"] if account else None})
    return rows

#%% code
identity = pd.DataFrame(identity_rows(little_window, "little-window")
                        + identity_rows(vimium, "vimium"))

print(identity.shape)

#%% md
Sixty rows, one per cached commit, four columns. Collapsing it to the distinct rows turns
60 commits into however many identities they actually represent. Expect fewer than ten.

#%% code
identity.drop_duplicates()

#%% md
Seven distinct identities across 60 commits, and read the columns against each other
before moving on.

The `Sophie Hebdidge` row is the one to sit with. `Sophie Hebdidge` and `sophieheb` are
two different strings in `commit.author.name`, they share one email address, and GitHub
resolves both to the same `author.login`. One human, two git identities, because two
machines had two different `git config user.name` values.

That is the entire problem the paper's Section 4.2.1 has to solve. It evaluates three
identity-resolution methods, email-based matching, username and email normalisation, and a
machine-learning approach over usernames, emails and commit fingerprints, and finds no
statistically significant difference between them (Kruskal-Wallis, p = 0.94) [1]. The lab's
extraction script works on the git-level identity, pulling `%an <%ae>`, author name and
author email, out of `git log`. Not the GitHub account.

Count how often the two disagree in the cache.

#%% code
differs = (identity["commit.author.name"] != identity["author.login"]).sum()

print(f"commit.author.name differs from author.login in {differs} of {len(identity)} commits")
print(f"distinct commit.author.name:  {identity['commit.author.name'].nunique()}")
print(f"distinct commit.author.email: {identity['commit.author.email'].nunique()}")
print(f"distinct author.login:        {identity['author.login'].nunique()}")

#%% md
Thirty four of 60 disagree, and the three counts come apart: seven names, six emails, six
logins. Counting contributors by name gives one answer, by email another.

Now the null case. Predict the count before running the cell: how many of these 60 commits
have a top-level `author` of `null`?

#%% code
nulls = identity["author.login"].isna().sum()

print(f"top-level author is null in {nulls} of {len(identity)} cached commits")

#%% md
Zero.

That is an honest result from a small sample and not a general one, so do not carry it
forward as a rule. These are 60 recent commits from two live, healthy projects. Every
contributor in them, including both bots, has a working GitHub account with the commit
email attached. `dependabot[bot]` commits from `49699333+dependabot[bot]@users.noreply.github.com`,
an address GitHub issues and therefore always matches.

The null case is real and this sample does not contain it. It shows up on commits older
than the contributor's account, on contributors who deleted their account, on bots that
push from an address nobody registered, and on anyone who set `git config user.email` to a
work address they never added to their profile. In a project's full history, going back
years, those accumulate.

Which is why the safe rule does not depend on the sample: count contributors on
`commit.author.email`, the field that is always there, and normalise it yourself. Counting
on `author.login` means every unmatched commit becomes a `None` you have to handle, and
`None` does not raise anything when you group by it. It quietly becomes a category.

### If you see this

```
TypeError: 'NoneType' object is not subscriptable
```

You wrote `commit["author"]["login"]` on a commit where GitHub found no matching account.
Python is telling you `commit["author"]` was `None` and `None` has no keys. The fix is the
guard used in the cell above:

```python
account = c["author"]
login = account["login"] if account else None
```

The schema also allows an empty dict `{}` in place of `None` [2], so `if account` is the
right test rather than `if account is not None`: an empty dict is falsy too.

## Author date against committer date

Every commit carries two timestamps and no others. There is no "pushed" field on a commit
object anywhere in the forty six rows above.

Git's own book draws the line in one sentence: "The author is the person who originally
wrote the work, whereas the committer is the person who last applied the work" [5]. Git
backs the two with separate environment variables, `GIT_AUTHOR_DATE` and
`GIT_COMMITTER_DATE`, so they are two genuine records rather than one value displayed
twice [6].

They diverge whenever a commit's content was created at one moment and mechanically
re-applied at another: applying a patch, cherry-picking, rebasing, amending, or merging a
pull request through GitHub's web interface, where "Rebase and merge" adds each commit onto
the base branch without a merge commit [11].

Predict, for each repository, how many of the 30 cached commits have an author date that
differs from the committer date. Write both numbers down before running the cell.

#%% code
for repo, commits in [("little-window", little_window), ("vimium", vimium)]:
    apart = sum(1 for c in commits
                if c["commit"]["author"]["date"] != c["commit"]["committer"]["date"])
    print(f"{repo:<14} {apart:>2} of {len(commits)} commits have two different dates")

#%% md
Zero out of thirty against twenty nine out of thirty. Two repositories, opposite answers,
and the same code produced both.

Twenty eight of little-window's thirty were committed by an account none of their authors
used, and on none of the thirty did the two dates come apart. vimium's came apart twenty
nine times. Look at what the committer dates in vimium actually do.

#%% code
from datetime import datetime

def parsed(value):
    return datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")

gaps = [(parsed(c["commit"]["committer"]["date"]) - parsed(c["commit"]["author"]["date"])).days
        for c in vimium]
committer_dates = sorted({c["commit"]["committer"]["date"] for c in vimium})

print(f"largest gap between the two dates: {max(gaps)} days")
print(f"30 commits, {len(committer_dates)} distinct committer dates")
print(f"newest three: {committer_dates[-3:]}")

#%% md
One commit was written 59 days before its committer date. The three newest committer
timestamps sit three seconds apart from each other, which is not how a human writes three
commits. It is consistent with a rebase, where git recreates each commit on a new parent,
the author date rides along untouched, and the committer date becomes the moment the rebase
ran. It is equally consistent with a patch applied by `git am`, and a cherry-pick, an amend
and a squash-merge leave the same signature. Nothing in the response says which of them ran
here, so name the shape and not the cause.

Order a project's history by committer date and that rebase reorders two months of work
into three seconds. Order it by author date and the history is the one that happened.

The MSR community has a direct recommendation on this [7]:

> "Git commits store two timestamps: the author date and the committer date. The author
> date is the date the commit was originally made. [...] Certain commands, e.g. cherry
> picking and rebasing, modify the commits and thus will change the committer date. We
> recommend most studies utilize the author date instead of committer date. Most of the
> time, the two dates are identical. [...]"

Two elisions, and say what both of them held. The first is one sentence defining the
committer date as the last date on which the commit was modified. The second is a closing
caveat that rebase-heavy workflows, on review platforms such as Gerrit, need a technique
beyond preferring the author date, and the authors cite one.

What does the paper behind this series do? The paper's text does not say. It never names
either date. The lab's extraction script settles it in code instead: its `git log` format
string pulls `%ad`, which is git's placeholder for the author date, not `%cd`. So the
author date is what was used in practice, recovered from the implementation rather than
stated in the write-up, and this notebook reports it that way.

Say which date you mean, in your own methods section, in one sentence. It costs a line and
it is the kind of thing a reviewer asks about.

## What the list endpoint will not give you

Back to the two extra keys from the very first comparison.

The paper's code churn metric is the sum of insertions and deletions per commit [1]. The
field table says `stats.additions` and `stats.deletions` hold exactly that.

The next cell sets the two sets of keys against each other, and then checks all thirty list
entries rather than resting the answer on the first one.

#%% code
list_keys = set(little_window[0])
single_keys = set(lw_one)

print("in the single commit but not in the list:", sorted(single_keys - list_keys))
print("in the list but not in the single commit:", sorted(list_keys - single_keys))
print("any of the 30 list entries carrying stats:", any("stats" in c for c in little_window))

#%% md
It does not. Not on the first entry, not on any of the thirty.

Both endpoints share one schema in GitHub's OpenAPI document, so `stats` and `files` are
declared as available properties on both. The example response GitHub publishes for List
commits carries neither, and the example for Get a commit carries both [2]. The cache
agrees with the examples rather than with the shared schema, which is a useful reminder
that a declared field and a returned field are two different things.

Here is what the single-commit endpoint gives you for the same two commits.

#%% code
for repo, one in [("little-window", lw_one), ("vimium", vi_one)]:
    files = one["files"]
    from_files = sum(f["additions"] + f["deletions"] for f in files)
    print(f"{repo:<14} {one['sha'][:7]}  stats={one['stats']}  "
          f"{len(files)} file(s), summing to {from_files}")

#%% md
`{'total': 6, 'additions': 3, 'deletions': 3}` for little-window and
`{'total': 38, 'additions': 23, 'deletions': 15}` for vimium. The per-file numbers add up
to the same totals, which is the check worth running once on a new endpoint before you
trust an aggregate.

Those six numbers exist only on the second endpoint. To get them for every commit of a
project, you make one request per commit.

### If you see this

```
KeyError: 'stats'
```

You reached for `stats` on an entry from the commit list. The key is not there, and pandas
will not warn you either: build a DataFrame from a list of commit dicts and there is no
`stats` column to select. The fix is a second request per commit, to
`/repos/{owner}/{repo}/commits/{sha}`, which is exactly the cost the next section makes
you compute.

## What that costs

Three numbers, one division, and it decides the architecture of the whole study.

The corpus behind this paper runs to more than three million commits [1]. Churn needs one
request per commit, because the list endpoint does not carry it. An authenticated GitHub
token is allowed 5,000 requests an hour, which is the ceiling notebook 02 measured.

Predict how long a single pass takes before you run the cell. Hours, days, or years. Write
the unit down as well as the number, because the unit is the surprise.

#%% code
commits_in_corpus = 3_000_000
requests_per_commit = 1
requests_per_hour = 5_000

total_requests = commits_in_corpus * requests_per_commit
hours = total_requests / requests_per_hour

print(f"requests needed: {total_requests:>12,}")
print(f"hours:           {hours:>12,.0f}")
print(f"days:            {hours / 24:>12,.1f}")
print(f"years:           {hours / 24 / 365.25:>12,.2f}")

#%% md
600 hours. Twenty five days, and the unit is days rather than years, which is worth having
been wrong about in either direction.

Twenty five days of requesting without a single pause, retry, failure or competing
process, to collect two integers per commit. It assumes you spend one hundred percent of
the quota on churn and nothing on repository metadata, issues or pull requests, and it
assumes not one request fails. Every one of those assumptions makes the real figure
larger, and none makes it smaller. Add a second pass because a field changed, and the
collection is longer than the review cycle of the paper it feeds.

The paper's stated reason for cloning is one sentence: "The locally cloned repositories
reduced the mining time to obtain all commits" [1]. On a local clone,
`git log --numstat` produces per-file insertions and deletions for every commit in the
history in a single process, in one pass, with no rate limit and no request count at all.

That is notebook 06, and this number is why it exists.

## Following pagination properly

One endpoint behaviour left, because you cannot collect three million of anything without
it. The list endpoint returned 30 commits, which is the default. The maximum is 100 per
page [2]. Everything after that arrives one page at a time.

The temptation is to write a loop that appends `?page=2`, `?page=3` and stops when a page
comes back empty. GitHub's own guidance says not to, and gives the reason [8]: "The query
parameters in the link URLs may differ between endpoints, however each paginated endpoint
will use the `page`, `before`/`after`, or `since` query parameters." The parameter name
that means "next page" is not guaranteed to be `page`.

Instead every paginated response carries a `Link` header holding the URLs already built.
Below is a real one, quoted verbatim from GitHub's pagination documentation [8]. Parse it
rather than reading it.

#%% code
link_header = (
    '<https://api.github.com/repositories/1300192/issues?page=2>; rel="prev", '
    '<https://api.github.com/repositories/1300192/issues?page=4>; rel="next", '
    '<https://api.github.com/repositories/1300192/issues?page=515>; rel="last", '
    '<https://api.github.com/repositories/1300192/issues?page=1>; rel="first"'
)

print(link_header[:96], "...")

#%% code
links = {item["rel"]: item["url"] for item in requests.utils.parse_header_links(link_header)}

for rel, url in links.items():
    print(f"  rel={rel:<6} {url}")

#%% md
Four relations: `prev`, `next`, `last`, `first`. `last` says page 515, so this response
knows the size of the whole collection and you did not have to discover it by walking into
an empty page.

On a live response you never build that dict yourself. `requests` parses the header on
arrival and hands it back as `response.links`, using GitHub's API as its own worked example
[9], which makes the collection loop four lines and no arithmetic:

```python
while "next" in response.links:
    response = requests.get(response.links["next"]["url"], headers=headers)
    items.extend(response.json())
```

The loop ends when the header stops offering a `next`, which is the server telling you it
is done. `tutorial/github_api.py` has a `paginate()` helper with a deliberately low
`max_pages`, because a lesson that accidentally walks a thousand pages spends your hourly
quota on nothing.

## Which field feeds which metric

Every commit-based number in the paper comes out of the fields above. This is the mapping,
one row per metric, with the honest answer in the last column.

#%% code
METRICS = [
    ("commit count", "count of sha across every page", "yes, but the full paginated walk"),
    ("commit message length", "commit.message", "yes, present on both endpoints"),
    ("code churn", "stats.additions + stats.deletions", "no, one request per commit"),
    ("commit dates", "commit.author.date", "yes, present on both endpoints"),
    ("contributor identity", "commit.author.name + commit.author.email", "yes, raw only, you normalise"),
]

pd.DataFrame(METRICS, columns=["paper metric", "field that supplies it", "API sufficient at scale?"])

#%% md
Four of the five come free with the list endpoint. The fifth costs twenty five days, and
that single row is the reason the study clones.

Note what the last row does not say. The API hands you a name and an email and does no
identity resolution whatsoever. Merging `Sophie Hebdidge` and `sophieheb` into one
contributor is work the paper does after collection, not something any endpoint does for
it [1].

## Exercises

Three, each ending in an assertion that says what went wrong rather than printing
`AssertionError` at you. Cover the reference line with your hand, write your own version
in a scratch cell, then compare.

### Exercise 1

`little_window[6]` is a commit by the Snyk bot. Pull its git-level author name into
`git_name` and its matched GitHub login into `github_login`, then look at the assertion
before you run it and predict whether the two strings are equal.

#%% code
snyk = little_window[6]

git_name = snyk["commit"]["author"]["name"]
github_login = snyk["author"]["login"]

print(f"commit.author.name: {git_name!r}")
print(f"author.login:       {github_login!r}")

check(
    git_name != github_login,
    "These two came back equal, which means one of the two paths is wrong. "
    "commit.author.name lives two levels down, inside the commit object, and is free text "
    "git never checked. author.login lives at the top level and is a GitHub account GitHub "
    "matched by email. They are different objects with different guarantees, and on this "
    "commit they hold 'Snyk bot' and 'snyk-bot'.",
)

#%% md
<details><summary>Solution</summary>

```python
git_name = snyk["commit"]["author"]["name"]
github_login = snyk["author"]["login"]
```

`'Snyk bot'` against `'snyk-bot'`. A space and a capital letter apart, and no string
comparison you write will join them. This is the smallest possible version of the identity
problem, and it is sitting in commit seven of a thirty commit sample.

</details>

### Exercise 2

Count how many of the 60 cached commits have a top-level `author` of `null`. Work from the
raw lists rather than from the `identity` DataFrame, so that the guard is yours. The
assertion expects the number this cache actually holds.

#%% code
null_authors = sum(1 for c in little_window + vimium if not c["author"])

check(
    null_authors == 0,
    "This cache holds 60 commits and none of them has a null top-level author, so the "
    "expected count is 0. If you got 60, your test is inverted: `not c['author']` is True "
    "when the account is missing, not when it is present. A null here means GitHub could "
    "not match commit.author.email to any account, which happens for deleted accounts, "
    "unregistered bot addresses, and emails never added to a profile. This sample has none "
    "of those, a full project history usually does.",
)

#%% md
<details><summary>Solution</summary>

```python
null_authors = sum(1 for c in little_window + vimium if not c["author"])
```

`not c["author"]` catches both shapes the schema allows, `None` and the empty dict `{}`
[2]. Writing `c["author"] is None` passes the empty dict through as if an account had been
found, and then fails one line later when you ask it for `login`.

</details>

### Exercise 3

The header below is the one GitHub's documentation publishes [8]. Extract the URL marked
`rel="next"` into `next_url`. One line, and the point of the exercise is which line: use
the parser, not `.split()`.

#%% code
next_url = {item["rel"]: item["url"]
            for item in requests.utils.parse_header_links(link_header)}["next"]

check(
    next_url == "https://api.github.com/repositories/1300192/issues?page=4",
    "Expected https://api.github.com/repositories/1300192/issues?page=4 as the next page. "
    "If you got the page=2 URL you took the first entry in the header, which is rel='prev'; "
    "the relations are not in reading order. If you built the URL by adding one to a page "
    "number, that is the habit this exercise exists to break: GitHub says the parameter "
    "carrying 'next page' is not guaranteed to be called page on every endpoint, so follow "
    "the URL the header gives you.",
)

#%% md
<details><summary>Solution</summary>

```python
next_url = {item["rel"]: item["url"]
            for item in requests.utils.parse_header_links(link_header)}["next"]
```

On a live response this is `response.links["next"]["url"]` and `requests` has already done
the parsing [9]. The dict comprehension above is the same operation on a header you are
holding as a string.

Note the ordering: `prev` came first in the header and `next` came second. A `.split(",")`
that takes element zero returns the previous page, and a collection loop built on it walks
backwards through the history without ever raising an error.

</details>

## Where this goes

Notebook 04 takes the repository object apart the same way, which is where `pushed_at`
lives, the field beginners look for on a commit and never find. Notebook 05 does issues
and pull requests, where the same two-identity problem appears again under different key
names.

Notebook 06 is the one this page was built to motivate. It clones both of these
repositories, runs `git log --numstat` over them, and produces the churn numbers that
twenty five days of API requests would have bought.

## References

[1] M. Ouf, S. Noei, Z. Van Iterson, M. Guizani, and Y. Zou, "An Empirical Analysis of
Community and Coding Patterns in OSS4SG vs. Conventional OSS," in *Proc. 48th Int. Conf.
Software Engineering (ICSE)*, 2026. Replication package:
https://doi.org/10.5281/zenodo.16337983

[2] GitHub, "REST API endpoints for commits." [Online]. Available:
https://docs.github.com/en/rest/commits/commits?apiVersion=2022-11-28

[3] GitHub, "Troubleshooting commits." [Online]. Available:
https://docs.github.com/en/pull-requests/how-tos/commit-changes/troubleshooting-commits#commits-are-linked-to-the-wrong-user

[4] GitHub, "Setting your commit email address." [Online]. Available:
https://docs.github.com/en/account-and-profile/how-tos/email-preferences/setting-your-commit-email-address

[5] S. Chacon and B. Straub, "Git Basics: Viewing the Commit History," in *Pro Git*, 2nd
ed. [Online]. Available: https://git-scm.com/book/en/v2/Git-Basics-Viewing-the-Commit-History

[6] Git project, "git-commit Documentation." [Online]. Available:
https://git-scm.com/docs/git-commit

[7] S. Flint, J. Chauhan, and R. Dyer, "Escaping the Time Pit: Pitfalls and Guidelines for
Using Time-Based Git Data," in *Proc. 18th Int. Conf. Mining Software Repositories (MSR)*,
2021. [Online]. Available: https://arxiv.org/abs/2103.11339

[8] GitHub, "Using pagination in the REST API." [Online]. Available:
https://docs.github.com/en/rest/using-the-rest-api/using-pagination-in-the-rest-api?apiVersion=2022-11-28

[9] Requests development team, "Advanced Usage: Link Headers." [Online]. Available:
https://requests.readthedocs.io/en/latest/user/advanced/

[10] GitHub, "Using global node IDs." [Online]. Available:
https://docs.github.com/en/graphql/guides/using-global-node-ids

[11] GitHub, "About pull request merges." [Online]. Available:
https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/incorporating-changes-from-a-pull-request/about-pull-request-merges

[12] GitHub, "API Versions." [Online]. Available:
https://docs.github.com/en/rest/about-the-rest-api/api-versions
