#%% md
# 01. What is a repository

A repository page on GitHub presents git's data and GitHub's data in one layout, without marking
the boundary between them. This notebook separates the two on a single example,
`chaynHQ/little-window`. Open `https://github.com/chaynHQ/little-window` in a second window and
keep it beside this one.

Little Window was a chatbot that directed women experiencing abuse towards the help they were
looking for. The paper this series rebuilds cites it in its introduction as the worked example
of what open source for social good means [1]. It is also small: 39 stars, 6 forks, and a commit
history short enough to read to the bottom.

No cell here reaches the network. Every GitHub response the notebook reads was saved into
`../data/cache/` on 27 July 2026. The repository is archived, which freezes its commits, its
issues and its pull requests; the star count can still move, and where the browser and the cache
disagree on it, the browser is current.

#%% code
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, "..")

import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

from tutorial.style import INK, MUTED, apply_style, finish, savefig
from tutorial.github_api import get
from tutorial.checks import check

apply_style()
print("imports fine, figure style applied")

#%% md
## Reading GitHub without asking GitHub

`get()` in `tutorial/github_api.py` takes a path such as `/repos/chaynHQ/little-window`, looks
for a matching file under `../data/cache/`, and returns the response stored there together with
the string `cache` or `network` identifying its origin. The cached file is what keeps the
notebook offline: when one exists for the requested path and query parameters, `get()` reads it
from disk and opens no connection. When none exists, `get()` issues a live request to
`api.github.com`, and the `token=None` argument decides only whether that request carries an
`Authorization` header. Every path this notebook requests is already on disk, so no credential
appears in this file and no request leaves the machine.

The cache holds twelve JSON responses and a `repos/` directory holding a full git clone of
little-window that notebook 06 reads. Each JSON filename is the API path with the slashes
replaced by `_`, and six of the twelve append the request's query parameters after a `__`.

#%% code
cache = Path("../data/cache")

for path in sorted(cache.glob("*.json")):
    print(f"  {path.stat().st_size / 1000:>7.0f} kB   {path.name}")

#%% code
repo, source = get("/repos/chaynHQ/little-window", token=None)

print(f"{repo['full_name']} came from the {source}")
print(f"{len(repo)} top level fields in one repository object")

#%% md
## Which of these does git know about

87 fields, and almost every one of them belongs to GitHub rather than to git.

Git is a program that runs on the local machine and manages a directory of files and their
history. GitHub is a company that stores copies of git repositories on its servers and wraps
them in a website. The distinction decides where a value lives, who can change it, and whether
it survives the loss of GitHub.

The next two cells split a subset of the 87 fields along that line. From the three fields git
itself deals in, expect `master`, an `https://` URL and a `git@github.com:` one.

#%% code
for field in ["default_branch", "clone_url", "ssh_url"]:
    print(f"{field:<16} {repo[field]}")

#%% code
for field in ["stargazers_count", "forks_count", "open_issues_count",
              "has_issues", "has_wiki", "archived"]:
    print(f"{field:<20} {repo[field]}")

#%% md
None of the fields in the second list exists inside git. A clone carries the commits, the
branches and the files; it does not carry the 39 stars, the 55 open issues or the archived flag,
which live in GitHub's database.

When notebook 04 reads counts out of the API it reads GitHub's bookkeeping rather than git's
history, and the two have different failure modes.

#%% md
The identity block GitHub prints under the repository name is assembled from the fields below.
Expect JavaScript, 7,110 KB, an MIT licence, creation in January 2018, a last push in June 2023,
and the archived flag set.

#%% code
print(repo["full_name"])
print(repo["description"][:88].rstrip() + " ...")
print()
print(f"language     {repo['language']}")
print(f"size         {repo['size']:,} KB")
print(f"license      {repo['license']['name']}")
print(f"created      {repo['created_at'][:10]}")
print(f"last push    {repo['pushed_at'][:10]}")
print(f"archived     {repo['archived']}")

#%% md
The repository page carries a banner stating that the repository has been archived. The
maintainers stopped the project in 2020 and published an explanation, and the `homepage` field
points at that explanation rather than at a live site.

An archived repository does not move, so the commit list loaded below returns the same values
indefinitely. There are also no releases, no tags, no running GitHub Actions, and no further
development.

#%% md
## A commit

Git's glossary defines a commit twice over. As a noun, "a single point in the Git history"; as a
verb, "the action of storing a new snapshot of the project's state in the Git history" [2].

Every commit is named by a SHA: "the unique identifier of an object", "usually represented by a
40 character hexadecimal string" [2]. All forty characters come back in the response; the first
seven are the customary short form and the form this notebook prints.

Every commit also "contains a (possibly empty) list of the logical predecessor(s) in the line of
development, i.e. its parents" [2]. That list is the entire structure of git history; there is
no separate index of ordering.

The next cell loads the first page of the commit list. Expect 30 commits, newest first, and a
majority authored by dependabot.

#%% code
commits, source = get("/repos/chaynHQ/little-window/commits", token=None,
                      params={"page": 1, "per_page": 30})

print(f"{len(commits)} commits on page 1, from the {source}")
for c in commits[:3]:
    print(f"  {c['sha'][:7]}  {c['commit']['author']['date'][:10]}  {c['commit']['author']['name']}")

#%% code
for child, parent in zip(commits[:4], commits[1:5]):
    named = child["parents"][0]["sha"][:7]
    print(f"{child['sha'][:7]} names {named} as its parent, and {parent['sha'][:7]} is next "
          f"in the list: {named == parent['sha'][:7]}")

#%% md
Four `True` results. The API returned these commits in list order, and the parent links run in
the same order, because this stretch of history is a straight line with no merges in it.

The agreement is not a rule. List order is GitHub sorting by date; the parent links are the
repository's structure. The two diverge wherever a branch was merged, and the parent links are
the authoritative ones.

## Branch and HEAD

A branch is "a line of development", and its tip "is referenced by a branch head, which moves
forward as additional development is done" [2]. Pro Git is more concrete: a branch is "a
lightweight movable pointer to one of these commits", cheap to create because it is "a simple
file that contains the 40 character SHA-1 checksum of the commit it points to" [4].

HEAD adds one level of indirection. It is "the current branch" [2], a pointer at a pointer: git
"keeps a special pointer called HEAD" [4] to record which branch is checked out. Switching
branches copies nothing.

The repository object carries the branch name. Its tip is the newest commit in the list above.

#%% code
print("default branch:    ", repo["default_branch"])
print("tip of that branch:", commits[0]["sha"])
print("short form:        ", commits[0]["sha"][:7])

#%% md
`master`, not `main`. GitHub changed the default for new repositories in 2020, and this
repository was created in 2018 [3]. Git privileges no branch name; either string behaves
identically, and code that hard-codes `main` misses every repository older than the change
without reporting the omission.

## Drawing it

The next three figures are drawn here rather than reproduced. Pro Git's diagrams are licensed
CC BY-NC-SA 3.0 [5], and the NonCommercial clause rules them out for material whose distribution
terms are not settled.

The three carry a title and no axes, because neither axis holds a measured quantity. The
zero-based-axis and labelled-value rules this series applies elsewhere govern charts of data,
and none of these is a chart of data. Three drawing helpers follow.

#%% code
def box(ax, x, y, w, h, label, edge, size=10, mono=False):
    ax.add_patch(Rectangle((x, y), w, h, facecolor="white", edgecolor=edge, linewidth=1.6, zorder=2))
    ax.text(x + w / 2, y + h / 2, label, ha="center", va="center", zorder=3,
            fontsize=size, family="monospace" if mono else None, color=INK)


def arrow(ax, start, end, color=MUTED, width=1.5):
    # shrinkA and shrinkB default to 2 points, which leaves a gap at every box edge
    ax.annotate("", xy=end, xytext=start,
                arrowprops=dict(arrowstyle="->", color=color, linewidth=width, shrinkA=0, shrinkB=0))


def blank(ax, xlim, ylim):
    ax.set_xlim(0, xlim)
    ax.set_ylim(0, ylim)
    ax.axis("off")
    return ax

#%% md
Figure one is the commit graph: five commits from the list above, oldest on the left, each
arrow running from a commit back to the commit it names as its parent. The rightmost SHA should
read `6f41059`, the value the previous cell printed as the tip.

Two cells build it, because the figure object survives between them.

#%% code
shas = [c["sha"][:7] for c in reversed(commits[:5])]

fig, ax = plt.subplots(figsize=(9.5, 3.6))
blank(ax, 10, 4)

xs = [0.35 + i * 1.9 for i in range(5)]
for x, sha in zip(xs, shas):
    box(ax, x, 0.9, 1.5, 0.8, sha, INK, mono=True)
for i in range(1, 5):
    arrow(ax, (xs[i] - 0.06, 1.3), (xs[i - 1] + 1.56, 1.3))

ax.text(5.0, 0.45, "each arrow points from a commit to its parent", ha="center",
        fontsize=10, color=MUTED)
finish(ax, title="Five commits of chaynHQ/little-window, oldest on the left")

#%% code
tip = xs[-1] + 0.75
box(ax, tip - 0.6, 2.15, 1.2, 0.6, repo["default_branch"], MUTED, mono=True)
box(ax, tip - 0.6, 3.05, 1.2, 0.6, "HEAD", MUTED, mono=True)
arrow(ax, (tip, 2.12), (tip, 1.75), color=MUTED)
arrow(ax, (tip, 3.02), (tip, 2.78), color=MUTED)

ax.text(tip - 0.85, 2.4, "a branch is a pointer to one commit", ha="right", fontsize=10, color=MUTED)
ax.text(tip - 0.85, 3.3, "HEAD points at the branch, not at the commit", ha="right",
        fontsize=10, color=MUTED)

finish(ax, title="Five commits of chaynHQ/little-window, oldest on the left")
savefig(fig, "../figures/01-commit-graph.png")
fig

#%% md
The arrows run right to left, from newer to older. A commit records its parent and records
nothing about what came after it, because no successor existed when its SHA was computed.

The two boxes above the chain are the whole of branching. `master` is a file holding one SHA.
`HEAD` is a file holding the string `master`. A new commit moves `master` one step right and
changes nothing else in the figure.

#%% md
### Exercise 1

A merge commit is what git records when two lines of development come back together: "a
successful merge results in the creation of a new commit ... having as parents the tips of the
merged branches" [2]. A merge commit is therefore detectable from the `parents` array alone.

Collect every merge commit on this page into `merge_commits`. Predict the count first: the page
holds thirty commits, mostly dependabot bumps.

#%% code
merge_commits = [c for c in commits if len(c["parents"]) > 1]

# Every commit here has one parent except the merges, so the surplus parent
# links over commits is a second, independent count of the same thing.
surplus_parents = sum(len(c["parents"]) for c in commits) - len(commits)

check(
    len(merge_commits) == surplus_parents and all(len(c["parents"]) == 2 for c in merge_commits),
    "The two counts disagree, so one of them is wrong. Each merge on this page has exactly "
    "two parents, one per merged branch tip, and every other commit has one. If your list "
    "came back with all 30, you tested len(parents) >= 1, which every commit here satisfies. "
    "If it came back empty, you tested the message text for the word 'Merge' on a repository "
    "whose merges happen to say it, which is a habit that breaks the first time someone "
    "edits a merge message.",
)
for c in merge_commits:
    print(c["sha"][:7], [p["sha"][:7] for p in c["parents"]], c["commit"]["message"].splitlines()[0])

#%% md
<details><summary>Solution</summary>

```python
merge_commits = [c for c in commits if len(c["parents"]) > 1]
```

`5f245aa` has parents `9ab72ac` and `ba614d8`; `9ab72ac` has parents `b17e456` and `9b474ae`.
Both messages start `Merge pull request`, which is GitHub's wording, written by GitHub's merge
button. The two-parent shape underneath is git's.

Notice what this does to counting. Two of the thirty commits on this page record work arriving
rather than work being done. Notebook 09 has to decide whether a merge commit counts towards a
contributor's activity, and the answer changes the numbers.

</details>

## A commit is not a diff

This misconception costs the most later in the series. The cell below requests one commit,
`6f41059`, in full. Predict whether the response describes a list of changed lines or a reference
to a complete copy of the project, and record the answer before running it.

#%% code
detail, _ = get(f"/repos/chaynHQ/little-window/commits/{commits[0]['sha']}", token=None)

print("commit  ", detail["sha"][:7])
print("tree    ", detail["commit"]["tree"]["sha"][:7])
print("parents ", [p["sha"][:7] for p in detail["parents"]])
print("stats   ", detail["stats"])
for f in detail["files"]:
    print(f"  {f['filename']}  +{f['additions']} -{f['deletions']}  ({f['status']})")

#%% md
The response carries both, which is why the misconception survives.

`stats` and `files` are a diff: three lines added, three removed, one file touched. Read alone,
they support the conclusion that a commit stores changes.

Pro Git is direct about which of the two a commit is: "Git thinks of its data more like a series
of snapshots of a miniature filesystem. With Git, every time you commit ... Git basically takes
a picture of what all your files look like at that moment and stores a reference to that
snapshot" [6]. Other systems, it says, are "delta-based version control". Git is not.

`tree` is the commit. A commit object "specifies the top-level tree for the snapshot of the
project at that point; the parent commits if any ...; the author/committer information" [7].
`289e8be` names the entire directory listing of little-window as it stood on 24 November 2020,
every file, changed or not.

Nothing in the commit holds `+3 -3`. Given a tree and a parent tree, that line follows by
comparison, and GitHub computed it before answering. The model it implants is wrong, and the
error surfaces as soon as changes are counted.

#%% code
fig2, (left, right) = plt.subplots(1, 2, figsize=(10, 4.4))
blank(left, 6, 6)
blank(right, 6, 6)

cols = [0.5, 2.35, 4.2]
rows = {"A": 3.6, "B": 2.45, "C": 1.3}
kept = [{"A", "B", "C"}, {"B"}, {"A"}]

for j, x in enumerate(cols):
    left.text(x + 0.68, 4.85, f"version {j + 1}", ha="center", fontsize=10, color=MUTED)
    for name, y in rows.items():
        if name in kept[j]:
            box(left, x, y, 1.35, 0.8, name if j == 0 else f"diff of {name}", MUTED, size=9)
        else:
            left.text(x + 0.68, y + 0.4, "nothing kept", ha="center", va="center",
                      fontsize=9, color=MUTED)
    if j:
        arrow(left, (cols[j - 1] + 1.45, 0.75), (x + 1.25, 0.75), color=MUTED)

left.text(0.5, 0.2, "each version is stored as changes against a base version", fontsize=9, color=MUTED)
finish(left, title="Delta storage keeps the changes")

#%% code
for j, x in enumerate(cols):
    right.text(x + 0.68, 4.85, f"commit {j + 1}", ha="center", fontsize=10, color=MUTED)
    for name, y in rows.items():
        box(right, x, y, 1.35, 0.8, name, INK, size=9)
    if j:
        arrow(right, (cols[j - 1] + 1.45, 0.75), (x + 1.25, 0.75), color=MUTED)

right.text(0.5, 0.2, "unchanged files are a link to the copy already stored", fontsize=9, color=MUTED)
finish(right, title="Git keeps the whole tree")
savefig(fig2, "../figures/01-snapshot-vs-diff.png")
fig2

#%% md
The left panel is CVS, Subversion and Perforce, which Pro Git names as the delta-based
alternatives [6]. Under that model, retrieving version 3 of file A requires walking back to the
base version and replaying the changes.

The right panel is git. Every commit names all three files. The word "link" in the caption is
Pro Git's own qualification: where a file has not changed, git stores "a link to the previous
identical file it has already stored" rather than the file again [6]. What a commit *means* is
the whole tree, even where what it *costs* is one pointer.

### If you see this

```
NameError: name 'Rectangle' is not defined
```

A figure cell ran before the import cell at the top. Every figure in this notebook uses
`Rectangle` through the `box` helper. Run the import cell, then the helper cell.

## Fork and clone

Cloning belongs to git. `git clone` "clones a repository into a newly created directory, creates
remote-tracking branches for each branch in the cloned repository ... and creates and checks out
an initial branch" [8]. It is a command, it produces a directory, and it requires no involvement
from GitHub.

Forking belongs to GitHub. The word does not appear in git's official glossary; Pro Git uses it
only inside the chapter about GitHub: "When you 'fork' a project, GitHub will make a copy of the
project that is entirely yours; it lives in your namespace, and you can push to it" [9].
GitHub's documentation adds the part git has no way to store: "A fork has its own settings and
permissions but stays connected to the upstream repository" [10]. That connection is a row in
GitHub's database.

Two fields in the repository object concern forking. Expect `False` and 6.

#%% code
print("is this repository itself a fork?", repo["fork"])
print("forks_count                      ", repo["forks_count"])

#%% code
fig3, ax3 = plt.subplots(figsize=(9.5, 4.4))
blank(ax3, 10, 6)

ax3.axhline(2.4, color=MUTED, linestyle=(0, (4, 4)), linewidth=1.2)
ax3.text(9.9, 2.55, "GitHub's servers", ha="right", fontsize=10, color=MUTED)
ax3.text(9.9, 2.05, "your computer", ha="right", fontsize=10, color=MUTED)

box(ax3, 0.3, 2.9, 3.0, 1.0, repo["full_name"], INK, size=10)
box(ax3, 6.3, 4.6, 3.0, 1.0, "you/little-window", MUTED, size=10)
box(ax3, 6.3, 0.9, 3.0, 1.0, "little-window/", INK, size=10)
finish(ax3, title="Fork and clone start at one repository and end in different places")

#%% code
arrow(ax3, (3.35, 3.7), (6.2, 5.0), color=MUTED, width=1.8)
arrow(ax3, (3.35, 3.1), (6.2, 1.5), color=INK, width=1.8)

ax3.text(0.3, 5.4, "Fork: GitHub makes a copy under your account", fontsize=10, color=MUTED)
ax3.text(0.3, 0.85, "git clone: a copy lands on your disk", fontsize=10, color=INK)

finish(ax3, title="Fork and clone start at one repository and end in different places")
savefig(fig3, "../figures/01-fork-vs-clone.png")
fig3

#%% md
The dashed line is the distinction. A fork never leaves GitHub. A clone never stays on it.

Six forks are six copies GitHub made and recorded, and GitHub can enumerate them. The number of
clones of little-window is available to no one, because a clone is an exchange between a client
and a server that leaves no readable record. A study that treats fork count as a proxy for use
adopts that proxy for lack of an alternative, and should say so.

The `git clone` documentation says the new branch is "forked from" the cloned repository's
active branch [8]. That is the ordinary English sense of branching off, written years before
GitHub existed, and it does not refer to the Fork button.

## Pull requests and issues

Both belong to GitHub, and neither leaves a trace in git.

A pull request is a proposal: "proposals to merge code changes into a project ... letting you
discuss and review changes before merging them" [11]. Git provides a plumbing command,
`git request-pull`, that formats a summary for transmission by email, but no object in git's
model, no blob, tree, commit or tag, represents a reviewable proposal with comments attached.

An issue is a conversation: "quick to create, flexible ... issues can track bug reports, new
features and ideas, and anything else you need to write down or discuss with your team" [12].

Expect 50 pull requests on the first cached page, 47 of them open, and the newest requesting a
merge of a Snyk branch into `master`.

#%% code
pulls, _ = get("/repos/chaynHQ/little-window/pulls", token=None,
               params={"page": 1, "per_page": 50, "state": "all"})

open_pulls = [p for p in pulls if p["state"] == "open"]
print(f"{len(pulls)} pull requests on page 1, {len(open_pulls)} of them open")

newest = pulls[0]
print(f"#{newest['number']}  {newest['title']}")
print(f"  merge {newest['head']['ref']} into {newest['base']['ref']}")

#%% md
A pull request names two branches and requests that one be merged into the other. That is the
whole of its git-shaped content; the number, the title, the review comments and the merge button
belong to GitHub.

The repository object reports `open_issues_count` as 55, and the repository is archived, so no
issue has been opened since 2023. Predict how many of the 50 items returned by the issues
endpoint are issues in the ordinary sense of the word before running the cell.

#%% code
issues, _ = get("/repos/chaynHQ/little-window/issues", token=None,
                params={"page": 1, "per_page": 50, "state": "all"})

disguised = [i for i in issues if "pull_request" in i]
real = [i for i in issues if "pull_request" not in i]

print(f"{len(issues)} items came back")
print(f"  {len(disguised)} carry a 'pull_request' key")
print(f"  {len(real)} do not")
print()
print("who opened the ones that do:", Counter(i["user"]["login"] for i in disguised).most_common())

#%% md
One.

Forty-nine of the fifty items returned by the endpoint named `issues` are pull requests. They
carry a `pull_request` key that the others lack, and that key is the only feature distinguishing
them in the response. Taking the length of this list as the issue count is wrong by a factor of
fifty on this repository.

Forty-three of the forty-nine were opened by `dependabot[bot]` or `snyk-bot`. A count that does
not separate automated accounts measures automation as though it were community.

#%% code
issue = real[0]
lines = issue["body"].splitlines()

print(f"#{issue['number']}  {issue['title']}")
print(f"  opened {issue['created_at'][:10]} by {issue['user']['login']}, state {issue['state']}")
print(f"  {issue['comments']} comments, labels {[l['name'] for l in issue['labels']]}")
print()
print(" ", lines[2].strip())
print(" ", lines[4].strip())

#%% md
No code, no branch, no labels, no reply, and a parenthesis apologising for possible error.
Issue #279 is a user reporting to a charity that its chatbot is down, and it remains open
because the project was archived around it.

`open_issues_count` reads 55, which suggests 55 bug reports. Exactly one item on this page is a
bug report.

#%% md
## Stars, watchers and subscribers

A star is GitHub's bookmark, introduced as "a new way to keep track of repositories that you
find interesting" [16]. Watching is GitHub's notification subscription: unwatching a repository
means "you unsubscribe from future updates from that repository unless you participate in a
conversation or are @mentioned" [13]. The two are separate actions with separate controls.

little-window has 39 stars. Predict its subscriber count, and predict whether `watchers_count`
reports the starrers or the subscribers, before running the next cell.

#%% code
for field in ["stargazers_count", "watchers_count", "watchers", "subscribers_count"]:
    print(f"{field:<18} {repo[field]}")

#%% md
Three values of 39 and one value of 1.

`watchers_count` is not the count of watchers. It is a second name for the star count, as is the
bare `watchers` field. The number of accounts subscribed to notifications is
`subscribers_count`, which here is one.

GitHub documents the aliasing: "In responses from the REST API, `subscribers_count` corresponds
to the number of watchers, whereas `watchers`, `watchers_count`, and `stargazers_count`
correspond to the number of users that have starred a repository" [14]. The reference page for
the endpoint that serves these fields describes none of them [15].

In August 2012 GitHub split one button into two and directed existing users to their migrated
data: "Any repositories you were previously watching can now be found on your stars page" [16].
A GitHub engineer recorded the consequence a month later: "This works well on GitHub.com, but
poses a problem for the GitHub API" [17]. The plan was to keep the old field name pointing at
star data for backward compatibility and retire it in later phases. Those phases were cancelled
in 2013, and the name has meant the wrong thing ever since.

Four repositories are cached here, so the alias is checkable. Two of them, `oppia/oppia` and
`philc/vimium`, are the pair the paper puts side by side as its OSS4SG and conventional OSS
examples [1]. Expect `watchers_count` to equal `stargazers_count` on every row, and
`subscribers_count` to be far smaller on every row.

#%% code
names = ["chaynHQ/little-window", "oppia/oppia", "philc/vimium", "OpenRefine/OpenRefine"]
repos = {n: get(f"/repos/{n}", token=None)[0] for n in names}

print(f"{'repository':<24}{'stars':>9}{'watchers':>10}{'subscribers':>13}")
for n, r in repos.items():
    print(f"{n:<24}{r['stargazers_count']:>9,}{r['watchers_count']:>10,}"
          f"{r['subscribers_count']:>13,}")

#%% md
26,712 accounts have starred vimium. 271 have subscribed to its notifications. The two columns
that agree are the two with the same underlying meaning, and the column with the distinct
meaning is the one whose name implies agreement.

The paper reports Subscriber Count, the unambiguous field, which notebook 04 collects live.

### Exercise 2

Read the three headline counts off the cached repository object for little-window. The assertion
identifies which wrong answer comes from which field.

#%% code
stars = repo["stargazers_count"]
forks = repo["forks_count"]
subscribers = repo["subscribers_count"]

check(
    (stars, forks, subscribers) == (39, 6, 1),
    "little-window has 39 stars, 6 forks and 1 subscriber in the cached object. If "
    "subscribers came back 39 you read watchers_count, which is the star count under another "
    "name. If forks came back 55 you read open_issues_count. If stars came back 6 you have "
    "the first two swapped.",
)

#%% md
<details><summary>Solution</summary>

```python
stars = repo["stargazers_count"]
forks = repo["forks_count"]
subscribers = repo["subscribers_count"]
```

`stargazers_count` rather than `watchers_count` for stars, and `subscribers_count` rather than
`watchers_count` for watchers. `watchers_count` is never the right answer to any question.

</details>

### Exercise 3

Establish whether the alias holds beyond this one repository. Collect the names of any repository
where `watchers_count` differs from `stargazers_count` into `mismatches`. An empty list is the
expected result across all four.

#%% code
mismatches = [n for n, r in repos.items() if r["watchers_count"] != r["stargazers_count"]]

check(
    mismatches == [],
    f"watchers_count and stargazers_count disagree for {mismatches}. That is a legacy alias "
    "in GitHub's API, not a bug in your code and not a discovery about those projects: the "
    "two fields have carried the same value since 2012. If they disagree in a cache you "
    "refreshed yourself, the two objects were captured at different moments.",
)
print("the field that does not agree with them:")
for n, r in repos.items():
    print(f"  {n:<24}{r['subscribers_count']:>6,}")

#%% md
<details><summary>Solution</summary>

```python
mismatches = [n for n, r in repos.items() if r["watchers_count"] != r["stargazers_count"]]
```

Four repositories is not a proof, and the honest claim is narrower than the rule: the alias
held on every repository this notebook could check. GitHub's documentation states it as
policy [14], which is the stronger evidence; the four rows are what makes it yours.

</details>

### If you see this

```
requests.exceptions.HTTPError: 404 Client Error: Not Found for url: https://api.github.com/repos/chaynHQ/little-windo
```

A repository name in a `get()` call was changed and the cache holds nothing under that path, so
`get` fell through to the network and GitHub reported no such repository. Check the spelling
against `../data/cache/`. The cache covers four repositories and no others.

```
TypeError: list indices must be integers or slices, not str
```

A list was asked for a field. `get()` returns a list for `/commits`, `/pulls` and `/issues`, and
a dict for `/repos/{owner}/{repo}`. Index the list first, then read the field. Reversing the
order changes the message rather than removing it: `commits[0]['watchers_count']` raises
`KeyError: 'watchers_count'`, because a commit is a dict and carries no repository field.

## Where this goes

The rest of the series assumes the vocabulary above and one practice: a field name is a claim,
and a claim can be checked. `watchers_count` states what it counts and is wrong.
`open_issues_count` counts pull requests as well. `files` on a commit is computed rather than
stored.

Notebook 02 makes the first live request and meets the rate limit. Notebook 04 collects stars,
forks and subscribers for the paper's corpus, where each of the three names above is attached to
a decision.

## References

[1] M. Ouf, S. Noei, Z. Van Iterson, M. Guizani, and Y. Zou, "An Empirical Analysis of
Community and Coding Patterns in OSS4SG vs. Conventional OSS," in *Proc. 48th Int. Conf.
Software Engineering (ICSE)*, 2026. Replication package:
https://doi.org/10.5281/zenodo.16337983

[2] Git project, "gitglossary: A Git Glossary." [Online]. Available:
https://git-scm.com/docs/gitglossary

[3] GitHub, "github/renaming." [Online]. Available: https://github.com/github/renaming

[4] S. Chacon and B. Straub, "Git Branching: Branches in a Nutshell," *Pro Git*, 2nd ed.
[Online]. Available: https://git-scm.com/book/en/v2/Git-Branching-Branches-in-a-Nutshell

[5] S. Chacon and B. Straub, *Pro Git*, 2nd ed. Licence statement. [Online]. Available:
https://git-scm.com/book/en/v2

[6] S. Chacon and B. Straub, "Getting Started: What is Git?," *Pro Git*, 2nd ed. [Online].
Available: https://git-scm.com/book/en/v2/Getting-Started-What-is-Git%3F

[7] S. Chacon and B. Straub, "Git Internals: Git Objects," *Pro Git*, 2nd ed. [Online].
Available: https://git-scm.com/book/en/v2/Git-Internals-Git-Objects

[8] Git project, "git-clone: Clone a repository into a new directory." [Online]. Available:
https://git-scm.com/docs/git-clone

[9] S. Chacon and B. Straub, "GitHub: Contributing to a Project," *Pro Git*, 2nd ed. [Online].
Available: https://git-scm.com/book/en/v2/GitHub-Contributing-to-a-Project

[10] GitHub Docs, "Forks." [Online]. Available:
https://docs.github.com/en/pull-requests/reference/forks

[11] GitHub Docs, "Pull requests." [Online]. Available:
https://docs.github.com/en/pull-requests/reference/pull-requests

[12] GitHub Docs, "About issues." [Online]. Available:
https://docs.github.com/en/issues/tracking-your-work-with-issues/learning-about-issues/about-issues

[13] GitHub Docs, "Managing your subscriptions." [Online]. Available:
https://docs.github.com/en/subscriptions-and-notifications/how-tos/managing-subscriptions-for-activity-on-github/managing-your-subscriptions

[14] GitHub Docs, "Watching versus starring," *REST API: Watching*. [Online]. Available:
https://docs.github.com/en/rest/activity/watching#watching-versus-starring

[15] GitHub Docs, "Get a repository," *REST API: Repositories*. [Online]. Available:
https://docs.github.com/en/rest/repos/repos#get-a-repository

[16] K. Neath, "Notifications & Stars," GitHub Blog, Aug. 6, 2012. [Online]. Available:
https://github.blog/2012-08-06-notifications-stars/

[17] R. Olson, "Watcher API," GitHub Developer Changes, Sep. 5, 2012. [Online]. Available:
https://developer.github.com/changes/2012-09-05-watcher-api/
