#%% md
# 01. What is a repository

Open a second window and put `https://github.com/chaynHQ/little-window` in it, side by side
with this one. Every section below names something visible on that page, says what it counts,
and says whether git invented it or GitHub did.

Little Window was a chatbot that pointed women experiencing abuse towards the help they were
looking for. The paper this series rebuilds cites it by name in its introduction as the
worked example of what open source for social good means [1]. It is also small: 39 stars, 6
forks, and a commit history short enough to read to the bottom.

Five ideas, and no Python here beyond reading files off your own disk. A commit, with its SHA
and its parent. A branch and HEAD, both of them pointers. Fork against clone. A pull request
against an issue. A star against a watch.

Nothing in this notebook touches the network. Every GitHub response it reads was saved into
`../data/cache/` on 27 July 2026, so your browser window and this notebook are two views of
one repository taken at two moments. The repository is archived, which freezes its commits,
its issues and its pull requests. The star count can still move. If the two disagree there,
the browser is right and the cache is old.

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

`get()` from `tutorial/github_api.py` takes a path such as `/repos/chaynHQ/little-window`,
looks for a matching file under `../data/cache/`, and hands back the response it finds there.
It returns two things: the parsed JSON, and the word `cache` or `network` so you always know
which one you got. Passing `token=None` is what keeps this notebook offline, and it is why no
credential appears anywhere in this file.

The cache holds twelve JSON responses, and beside them a `repos/` directory holding a full
git clone of little-window that notebook 06 reads. Each JSON name is the API path with the
slashes replaced by `_`, and six of the twelve go on to spell out the request's query
parameters after a `__`. Worth a glance, because between them those two halves of a filename
tell you exactly which request produced it.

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

Git is a program that runs on your machine and manages a directory of files and their
history. GitHub is a company that stores copies of git repositories on its servers and wraps
them in a website. The distinction is not pedantry: it decides where a thing lives, who can
change it, and whether it survives if GitHub goes away.

The next two cells split a handful of the 87 fields down that line. The first three are
things git itself deals in: a branch name, and two addresses `git clone` will accept. Expect
`master`, an `https://` URL and a `git@github.com:` one.

#%% code
for field in ["default_branch", "clone_url", "ssh_url"]:
    print(f"{field:<16} {repo[field]}")

#%% code
for field in ["stargazers_count", "forks_count", "open_issues_count",
              "has_issues", "has_wiki", "archived"]:
    print(f"{field:<20} {repo[field]}")

#%% md
Nothing in the second list exists inside git. Clone this repository to your laptop and you get
the commits, the branches and the files. You do not get the 39 stars, the 55 open issues or
the archived flag, because those live in GitHub's database and never travelled.

That is the sentence to carry into the rest of the series. When notebook 04 starts pulling
counts out of the API, it is pulling GitHub's bookkeeping, not git's history, and the two have
different failure modes.

#%% md
Now the top of the page you have open in the other window. The identity block GitHub prints
under the repository name comes from these fields. Expect JavaScript, 7,110 KB, an MIT
licence, created in January 2018, last pushed in June 2023, and archived.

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
Your browser shows a grey banner across the top of the page: this repository has been
archived. The maintainers stopped it in 2020 and wrote up why, and the repository's `homepage`
field points at that write-up rather than at a live site.

For a first read that is an advantage. An archived repository does not move, so the commit
list you are about to load will look the same next year, and so will the screenshot in your
head. The cost is honest and worth stating: there are no releases here, no tags, no running
GitHub Actions, and the answer to "is this project still active" is no.

#%% md
## A commit

Git's own glossary defines a commit twice over. As a noun, "a single point in the Git
history"; as a verb, "the action of storing a new snapshot of the project's state in the Git
history" [2]. Both senses matter and beginners tend to hold only the verb.

Every commit is named by a SHA: "the unique identifier of an object", "usually represented by
a 40 character hexadecimal string" [2]. All forty come back in the response. The first seven
are what people quote to each other, and what this notebook prints.

And every commit "contains a (possibly empty) list of the logical predecessor(s) in the line
of development, i.e. its parents" [2]. That list is the entire structure of git history. There
is no separate index of what came before what.

The next cell loads the first page of the commit list. Expect 30 commits, the newest first,
and a lot of dependabot.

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
Four `True`s. The API returned these in list order and the parent links happen to run down the
same order, because this stretch of history is a straight line with no merges in it.

Do not read that as a rule. The list order is GitHub sorting by date for your convenience; the
parent links are the repository's actual structure. When a branch is merged the two disagree,
and the parent links are the ones that mean something.

## Branch and HEAD

A branch is "a line of development", and its tip "is referenced by a branch head, which moves
forward as additional development is done" [2]. Pro Git puts it in the form worth memorising:
a branch is "a lightweight movable pointer to one of these commits", cheap to make because it
is "a simple file that contains the 40 character SHA-1 checksum of the commit it points to"
[4].

HEAD is one more step of indirection. It is "the current branch" [2], a pointer at a pointer.
Pro Git: "How does Git know what branch you're currently on? It keeps a special pointer called
HEAD" [4]. Nothing is copied when you switch branches; a name starts pointing somewhere else.

The repository object carries the branch name. Its tip is the newest commit in the list you
loaded.

#%% code
print("default branch:    ", repo["default_branch"])
print("tip of that branch:", commits[0]["sha"])
print("short form:        ", commits[0]["sha"][:7])

#%% md
`master`, not `main`. GitHub switched the default for new repositories in 2020 and this one
was created in 2018 [3]. Git has no privileged branch name; either string behaves identically
to git, and code that hard-codes `main` will miss every repository older than the change
without telling you it missed anything.

## Drawing it

The next three figures are drawn here rather than borrowed. Pro Git's diagrams are the obvious
ones to reach for, and they are licensed CC BY-NC-SA 3.0 [5], whose NonCommercial clause rules
them out for material whose distribution terms are not settled. Redrawing costs about twenty
lines each and settles the question.

These three carry a title and no axes, because there is no measured quantity on either axis to
label. The zero-based-axis and labelled-value rules this series applies elsewhere are rules
about charts of data, and none of what follows is a chart of data.

Three helpers first, so the figure cells stay about the drawing.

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
Figure one is the commit graph. Five real commits from the list you loaded, oldest on the
left, each arrow running from a commit back to the commit it names as its parent. The
rightmost SHA should read `6f41059`, the same one the previous cell printed as the tip.

Two cells build it, because the figure object survives between them. The first draws the
commits. The second puts `master` and `HEAD` on top and saves the file.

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
Read the arrows again. They run right to left, from newer to older, and that is the direction
people draw wrong. A commit knows its parent. A commit has no idea what came after it, because
whatever came after did not exist when the SHA was computed.

The two boxes above the chain are the whole of branching. `master` is a file holding one SHA.
`HEAD` is a file holding the word `master`. Make a commit and `master` moves one step right;
nothing else in the picture changes.

#%% md
### Exercise 1

A merge commit is what git records when two lines of development come back together: "a
successful merge results in the creation of a new commit ... having as parents the tips of the
merged branches" [2]. So a merge commit is detectable from the `parents` array alone, with no
knowledge of what was merged.

Put every merge commit on this page into `merge_commits`. Predict how many there will be
before you run it. Thirty commits, mostly dependabot bumps.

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

This is the misconception that costs the most later, so predict before you look.

The cell below asks the API for one commit, `6f41059`, in full. Predict what it will show you.
A list of changed lines? A pointer to a complete copy of the project? Write down which, then
run it.

#%% code
detail, _ = get(f"/repos/chaynHQ/little-window/commits/{commits[0]['sha']}", token=None)

print("commit  ", detail["sha"][:7])
print("tree    ", detail["commit"]["tree"]["sha"][:7])
print("parents ", [p["sha"][:7] for p in detail["parents"]])
print("stats   ", detail["stats"])
for f in detail["files"]:
    print(f"  {f['filename']}  +{f['additions']} -{f['deletions']}  ({f['status']})")

#%% md
Both answers were on the screen, which is exactly why the misconception survives.

`stats` and `files` are a diff: three lines added, three removed, one file touched. Read that
and you would conclude a commit stores changes.

Pro Git is unusually direct about which of the two the commit actually is: "Git thinks of its
data more like a series of snapshots of a miniature filesystem. With Git, every time you
commit ... Git basically takes a picture of what all your files look like at that moment and
stores a reference to that snapshot" [6]. Other systems, it says, are "delta-based version
control". Git is not.

`tree` is the commit. A commit object "specifies the top-level tree for the snapshot of the
project at that point; the parent commits if any ...; the author/committer information" [7].
`289e8be` names the entire directory listing of little-window as it stood when that commit was
made on 24 November 2020, every file, changed or not.

So nothing in the commit holds `+3 -3`. Given a tree and a parent tree, that line follows by
comparison, and GitHub computed it before answering because a human asking about a commit
almost always wants to see what moved. The convenience is real. The mental model it plants is
wrong, and it is wrong in a way that matters the moment you start counting.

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
alternatives [6]. Ask that model for version 3 of file A and it has to walk back to the base
and replay.

The right panel is git. Every commit names all three files. The word "link" in the caption is
Pro Git's own hedge and it is doing real work: where a file has not changed, git stores "a
link to the previous identical file it has already stored" rather than the file again [6].
Git is not wasteful, it is only conceptually complete. What a commit *means* is the whole
tree, even where what it *costs* is one pointer.

### If you see this

```
NameError: name 'Rectangle' is not defined
```

You ran a figure cell before the import cell at the top. Every figure in this notebook uses
`Rectangle` through the `box` helper. Run the import cell, then the helper cell, then come
back.

## Fork and clone

Cloning is git's. `git clone` "clones a repository into a newly created directory, creates
remote-tracking branches for each branch in the cloned repository ... and creates and checks
out an initial branch" [8]. It is a command you type, it produces a folder, and GitHub is not
required to be involved at all.

Forking is GitHub's. Search git's official glossary for the word "fork" and there are no
hits; Pro Git only reaches for it inside the chapter about GitHub, and attributes it plainly:
"When you 'fork' a project, GitHub will make a copy of the project that is entirely yours; it
lives in your namespace, and you can push to it" [9]. GitHub's own documentation adds the part
git could never store: "A fork has its own settings and permissions but stays connected to the
upstream repository" [10]. That connection is a row in GitHub's database.

Two fields in the repository object are about forking. Expect `False` and 6.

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
The dashed line is the whole distinction. A fork never leaves GitHub. A clone never stays.

Six forks are six copies GitHub made and recorded, and it can list them for you because it
wrote them down. How many people have cloned little-window is not a number anyone has, because
a clone is a conversation between a laptop and a server that leaves no row anywhere you can
read. Any study that treats fork count as a proxy for use is choosing that proxy for lack of
the other one, and should say so.

One trap on the way past. The `git clone` documentation says the new branch is "forked from"
the cloned repository's active branch [8]. That is the ordinary English "branched off from",
written years before GitHub existed. It is not the Fork button.

## Pull requests and issues

Both are GitHub's, and neither leaves a trace in git.

A pull request is a proposal: "proposals to merge code changes into a project ... letting you
discuss and review changes before merging them" [11]. Git has a plumbing command,
`git request-pull`, that formats a summary for a human to send by email, but there is no
object in git's model, no blob, tree, commit or tag, that represents a reviewable proposal
with comments attached.

An issue is a conversation: "quick to create, flexible ... issues can track bug reports, new
features and ideas, and anything else you need to write down or discuss with your team" [12].

Expect 50 pull requests on the first cached page, 47 of them open, and the newest one asking
to merge a Snyk branch into `master`.

#%% code
pulls, _ = get("/repos/chaynHQ/little-window/pulls", token=None,
               params={"page": 1, "per_page": 50, "state": "all"})

open_pulls = [p for p in pulls if p["state"] == "open"]
print(f"{len(pulls)} pull requests on page 1, {len(open_pulls)} of them open")

newest = pulls[0]
print(f"#{newest['number']}  {newest['title']}")
print(f"  merge {newest['head']['ref']} into {newest['base']['ref']}")

#%% md
A pull request names two branches and asks for one to go into the other. That is all the
git-shaped content there is in it. Everything else, the number, the title, the review
comments, the merge button, is GitHub's.

Now the issues. The repository object said `open_issues_count` is 55, and this repository is
archived, so nobody has opened one since 2023.

Predict how many of the 50 items the issues endpoint returns are actually issues, in the sense
a person means the word. Write the number down before you run the cell.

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

Forty-nine of the fifty items GitHub returned from an endpoint called `issues` are pull
requests. They arrive with a `pull_request` key that the others lack, and that key is the only
thing distinguishing them in the response. Count the length of this list and call it the issue
count and you are wrong by a factor of fifty on this repository.

Forty-three of the forty-nine were opened by `dependabot[bot]` or `snyk-bot`. Robots file a
great deal of what GitHub records, and any count that does not separate them is measuring
automation as though it were community.

The single survivor is worth reading, because it is what an issue looks like when a person
files one.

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
No code, no branch, no labels, no reply, and a parenthesis apologising for possibly doing it
wrong. Issue #279 is a user telling a charity that its chatbot is down, and it is still open,
because the project was archived around it.

This is the kind of row that makes issue counts hard to interpret. `open_issues_count` reads
55, and a reader who has not looked will picture 55 bug reports. Exactly one item on this page
is a bug report, and you are reading it.

#%% md
## Stars, watchers and subscribers

Starring is GitHub's bookmark. The announcement that introduced it called stars "a new way to
keep track of repositories that you find interesting" [16]. Watching is GitHub's notification
subscription: unwatch a repository and "you unsubscribe from future updates from that
repository unless you participate in a conversation or are @mentioned" [13]. Different
actions, different buttons, both on the page in your other window.

little-window has 39 stars. Predict its subscriber count before you run the next cell, and
predict whether `watchers_count` counts the starrers or the subscribers.

#%% code
for field in ["stargazers_count", "watchers_count", "watchers", "subscribers_count"]:
    print(f"{field:<18} {repo[field]}")

#%% md
Three 39s and a 1.

`watchers_count` is not the count of watchers. It is a second name for the star count, and so
is the bare `watchers` field. The number of people actually subscribed to notifications is
`subscribers_count`, and here it is one.

GitHub says so itself, on a documentation page nobody finds by accident: "In responses from
the REST API, `subscribers_count` corresponds to the number of watchers, whereas `watchers`,
`watchers_count`, and `stargazers_count` correspond to the number of users that have starred a
repository" [14]. The reference page for the endpoint that serves these fields describes none
of them [15].

The history is short and explains everything. In August 2012 GitHub split one button into two,
and told existing users where their old data had gone: "Any repositories you were previously
watching can now be found on your stars page" [16]. A GitHub engineer wrote up the consequence
a month later: "This works well on GitHub.com, but poses a problem for the GitHub API" [17].
The plan was to keep the old field name pointing at star data for backward compatibility and
retire it in later phases. Those phases were cancelled in 2013 and the name has meant the
wrong thing ever since.

Four repositories are cached here, so this is checkable rather than believable. Two of them,
`oppia/oppia` and `philc/vimium`, are the pair the paper puts side by side as its OSS4SG and
conventional OSS examples [1]. Expect `watchers_count` to equal `stargazers_count` on every
row, and `subscribers_count` to be far smaller on every row.

#%% code
names = ["chaynHQ/little-window", "oppia/oppia", "philc/vimium", "OpenRefine/OpenRefine"]
repos = {n: get(f"/repos/{n}", token=None)[0] for n in names}

print(f"{'repository':<24}{'stars':>9}{'watchers':>10}{'subscribers':>13}")
for n, r in repos.items():
    print(f"{n:<24}{r['stargazers_count']:>9,}{r['watchers_count']:>10,}"
          f"{r['subscribers_count']:>13,}")

#%% md
26,712 people bookmarked vimium. 271 asked to be told when something happens in it. The two
columns that agree are the ones with the same underlying meaning, and the column with the
different meaning is the one whose name suggests it should agree.

The paper reports Subscriber Count, which is the unambiguous field. Notebook 04 collects it
live and this is the reason the name matters there.

### Exercise 2

Read the three headline counts off the cached repository object for little-window. The
assertion knows which wrong answer comes from which field, so a mistake here tells you
something.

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

Now prove the alias holds generally, or find out that it does not. Put the names of any
repositories where `watchers_count` differs from `stargazers_count` into `mismatches`. An
empty list is the expected result across all four.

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

You changed a repository name in a `get()` call and the cache has nothing under that path, so
`get` went to the network after all and GitHub said no such repository. Check the spelling
against `../data/cache/`. The cache covers four repositories and no others, and reaching past
them is the one way this notebook can make a request.

```
TypeError: list indices must be integers or slices, not str
```

You asked a list for a field. `get()` returns a list for `/commits`, `/pulls` and `/issues`,
and a dict for `/repos/{owner}/{repo}`. Index the list first, then read the field. Do both in
the wrong order and the message changes rather than going away: `commits[0]['watchers_count']`
raises `KeyError: 'watchers_count'`, because a commit is a dict and no commit carries a
repository field.

## Where this goes

You now have the vocabulary the rest of the series assumes, and one habit that matters more
than the vocabulary: a field name is a claim, and a claim can be checked. `watchers_count`
told you what it counted and was wrong. `open_issues_count` counts pull requests too. `files`
on a commit is computed rather than stored.

Notebook 02 makes the first live request and meets the rate limit. Notebook 04 collects stars,
forks and subscribers for the paper's corpus, and every one of the three names above turns up
there again attached to a decision.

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
