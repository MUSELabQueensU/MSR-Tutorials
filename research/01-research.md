# Research pack: `01-what-is-a-repository.ipynb`

Audience: undergrad who has never used git or GitHub. This notebook makes **no API calls** — the
learner browses one real repository on github.com in a browser and connects each concept to
something visible on screen.

All URLs below were fetched this session (2026-07-27) and returned HTTP 200 unless flagged
otherwise. Verbatim quotes are marked with `>` or quotation marks and are copy-pasted from fetched
page text (re-verified with raw `curl` + tag-stripping against the live page for every quote in
§1 and §2, and by the researching subagent's own raw-HTML grep for the rest of §1) — not
paraphrased, not from memory.

---

## 1. Git core concepts, from git-scm.com and the Pro Git book

Primary source for definitions 1–10: the official Git glossary, `https://git-scm.com/docs/gitglossary`
(HTTP 200). Every quote below was independently re-verified this session against the raw fetched
HTML of that page (tags stripped, entities unescaped) — not accepted on trust from a summarizer.

### Repository
> "A collection of refs together with an object database containing all objects which are
> reachable from the refs, possibly accompanied by meta data from one or more porcelains."
— https://git-scm.com/docs/gitglossary#def_repository

### Commit
> "As a noun: A single point in the Git history; the entire history of a project is represented as
> a set of interrelated commits. The word 'commit' is often used by Git in the same places other
> revision control systems use the words 'revision' or 'version'. ... As a verb: The action of
> storing a new snapshot of the project's state in the Git history, by creating a new commit
> representing the current state of the index and advancing HEAD to point at the new commit."
— https://git-scm.com/docs/gitglossary#def_commit (re-verified verbatim by direct fetch this session)

Command-level framing: "git-commit - Record changes to the repository" — "Create a new commit
containing the current contents of the index and the given log message describing the changes."
— https://git-scm.com/docs/git-commit

### Commit SHA (the hash / object name)
> "The unique identifier of an object. The object name is usually represented by a 40 character
> hexadecimal string. Also colloquially called SHA-1."
— https://git-scm.com/docs/gitglossary#def_object_name

> "'Secure Hash Algorithm 1'; a cryptographic hash function. In the context of Git used as a synonym
> for object name."
— https://git-scm.com/docs/gitglossary#def_SHA1

Pro Git, "Git Has Integrity": "Everything in Git is checksummed before it is stored and is then
referred to by that checksum. ... The mechanism that Git uses for this checksumming is called a
SHA-1 hash. This is a 40-character string composed of hexadecimal characters (0–9 and a–f) and
calculated based on the contents of a file or directory structure in Git." (worked example hash:
`24b9da6552252987aa493b52f8696cd6d3b00373`)
— https://git-scm.com/book/en/v2/Getting-Started-What-is-Git%3F

### Parent commit
> "A commit object contains a (possibly empty) list of the logical predecessor(s) in the line of
> development, i.e. its parents."
— https://git-scm.com/docs/gitglossary#def_parent

### Branch
> "A 'branch' is a line of development. The most recent commit on a branch is referred to as the
> tip of that branch. The tip of the branch is referenced by a branch head, which moves forward as
> additional development is done on the branch. ... your working tree is associated with just one
> of them (the 'current' or 'checked out' branch), and HEAD points to that branch."
— https://git-scm.com/docs/gitglossary#def_branch

Pro Git, "Branches in a Nutshell": "A branch in Git is simply a lightweight movable pointer to one
of these commits." and "Because a branch in Git is actually a simple file that contains the 40
character SHA-1 checksum of the commit it points to, branches are cheap to create and destroy."
— https://git-scm.com/book/en/v2/Git-Branching-Branches-in-a-Nutshell

**URL correction:** the intuitive guess `.../Git-Branching-What-a-Branch-Is` **404s** (independently
confirmed by two different subagents this session, one researching git concepts and one researching
diagrams). The live chapter is titled "Branches in a Nutshell," at the URL above.

### HEAD
> "The current branch. ... Your working tree is normally derived from the state of the tree
> referred to by HEAD. HEAD is a reference to one of the heads in your repository, except when
> using a detached HEAD, in which case it directly references an arbitrary commit."
— https://git-scm.com/docs/gitglossary#def_HEAD

Pro Git, same chapter: "How does Git know what branch you're currently on? It keeps a special
pointer called HEAD. ... In Git, this is a pointer to the local branch you're currently on."
— https://git-scm.com/book/en/v2/Git-Branching-Branches-in-a-Nutshell

### Merge
> "As a verb: To bring the contents of another branch (possibly from an external repository) into
> the current branch. ... Merging is performed by an automatic process that identifies changes made
> since the branches diverged, and then applies all those changes together. In cases where changes
> conflict, manual intervention may be required to complete the merge."
— https://git-scm.com/docs/gitglossary#def_merge

Command-level: "git-merge - Join two or more development histories together" — "Incorporates
changes from the named commits (since the time their histories diverged from the current branch)
into the current branch." — https://git-scm.com/docs/git-merge

### Merge commit
> "As a noun: unless it is a fast-forward, a successful merge results in the creation of a new
> commit representing the result of the merge, and having as parents the tips of the merged
> branches. This commit is referred to as a 'merge commit', or sometimes just a 'merge'."
— https://git-scm.com/docs/gitglossary#def_merge (git's glossary defines "merge commit" inline
inside the "merge" entry, not as its own heading)

### Tag
> "A ref under refs/tags/ namespace that points to an object of an arbitrary type (typically a tag
> points to either a tag object or a commit object). In contrast to a head, a tag is not updated by
> the commit command. ... A tag is most typically used to mark a particular point in the commit
> ancestry chain."
— https://git-scm.com/docs/gitglossary#def_tag

Command-level: "git-tag - Create, list, delete or verify tags" — "Add a tag reference in
refs/tags/, unless -d/-l/-v is given to delete, list or verify tags."
— https://git-scm.com/docs/git-tag

### Remote
> "A repository which is used to track the same project but resides somewhere else. To communicate
> with remotes, see fetch or push."
— https://git-scm.com/docs/gitglossary#def_remote (glossary heading is "remote repository")

Command-level: "git-remote - Manage set of tracked repositories" — "Manage the set of repositories
('remotes') whose branches you track." — https://git-scm.com/docs/git-remote

### Clone
"Clone" is **not** a standalone gitglossary heading (confirmed this session: zero matches for a
`def_clone`-style anchor; only "shallow clone" exists). The closest official one-sentence
definition is the command doc:
> "git-clone - Clone a repository into a new directory" — "Clones a repository into a newly created
> directory, creates remote-tracking branches for each branch in the cloned repository (visible
> using git branch --remotes), and creates and checks out an initial branch that is forked from the
> cloned repository's currently active branch."
— https://git-scm.com/docs/git-clone

Note the doc's own use of "forked" here means plain-English "branched off from" — **not** GitHub's
Fork feature (see below). Worth a one-line warning in the notebook so learners don't conflate the
two the moment they meet the word.

### Fork
**Git itself has no "fork" concept.** Confirmed this session two ways: (1) the official gitglossary
page contains zero occurrences of the string "fork" anywhere (verified via a direct case-insensitive
count on the raw fetched page); (2) Pro Git only discusses "fork" inside its GitHub-specific
chapter, explicitly attributing the action to GitHub, not to git:
> "If you want to contribute to an existing project to which you don't have push access, you can
> 'fork' the project. When you 'fork' a project, GitHub will make a copy of the project that is
> entirely yours; it lives in your namespace, and you can push to it."
— https://git-scm.com/book/en/v2/GitHub-Contributing-to-a-Project

This is the correct citation for the notebook, but label it precisely: *Pro Git's GitHub chapter,
describing a platform feature — not an entry in git's own glossary or command set.*

### "A commit is a snapshot, not a diff" — the load-bearing quote

**Source:** Pro Git, Part 1 "Getting Started," §1.3 "What is Git?", subsection "Snapshots, Not
Differences." **Re-verified verbatim by direct fetch this session** (raw HTML pulled, tags
stripped):

> "The major difference between Git and any other VCS (Subversion and friends included) is the way
> Git thinks about its data. Conceptually, most other systems store information as a list of
> file-based changes. These other systems (CVS, Subversion, Perforce, and so on) think of the
> information they store as a set of files and the changes made to each file over time (this is
> commonly described as delta-based version control).
>
> Git doesn't think of or store its data this way. Instead, Git thinks of its data more like a
> series of snapshots of a miniature filesystem. With Git, every time you commit, or save the state
> of your project, Git basically takes a picture of what all your files look like at that moment
> and stores a reference to that snapshot. To be efficient, if files have not changed, Git doesn't
> store the file again, just a link to the previous identical file it has already stored. Git
> thinks about its data more like a stream of snapshots.
>
> This is an important distinction between Git and nearly all other VCSs."

— https://git-scm.com/book/en/v2/Getting-Started-What-is-Git%3F (HTTP 200; the guessable URL
`Git-Basics-What-is-Git%3F` **404s** — flagged and corrected, same two-subagent cross-check as the
branch chapter above)

Supporting passage confirming the commit *object* literally stores a snapshot pointer, not a diff:
> "The format for a commit object is simple: it specifies the top-level tree for the snapshot of
> the project at that point; the parent commits if any ...; the author/committer information ...; a
> blank line, and then the commit message."
— https://git-scm.com/book/en/v2/Git-Internals-Git-Objects

**Why beginners get this wrong:** most beginners' only prior mental model of "saving changes" is
autosave or a diff-based tool (or word-processor "track changes"), so they import a diff-shaped
mental model. Pro Git's own contrast — CVS/Subversion/Perforce as literally "delta-based," git as
literally not — is written as a direct correction of that expectation, which is exactly why this
notebook should lead with it rather than assume it.

---

## 2. GitHub-specific concepts (NOT git) — from docs.github.com

Every quote below is verbatim, verified this session by direct `curl` + tag-stripping against the
**final, redirect-resolved** URL (docs.github.com restructured several paths recently; original
guesses 301-redirected, both old and new URLs are given).

### Pull request
> "Pull requests are proposals to merge code changes into a project. A pull request is GitHub's key
> collaboration feature, letting you discuss and review changes before merging them. This helps
> teams work together, catch issues early, and maintain code quality."
— https://docs.github.com/en/pull-requests/reference/pull-requests (redirected from
`.../proposing-changes-to-your-work-with-pull-requests/about-pull-requests`, HTTP 301 → 200)

**Git-native or GitHub invention:** GitHub invention. Git has a `git request-pull` plumbing command
that formats a summary of unpulled commits into text for a human to send (e.g., by email) — but
that is not a persistent, discussable, reviewable object. A GitHub pull request is a database
record GitHub itself maintains (with comments, reviews, status checks, a merge button); nothing in
git's own object model (blobs/trees/commits/tags) represents one.

### Issue
> "Issues are quick to create, flexible, and can be used in many ways. Issues can track bug reports,
> new features and ideas, and anything else you need to write down or discuss with your team."
— https://docs.github.com/en/issues/tracking-your-work-with-issues/learning-about-issues/about-issues
(redirected from `.../about-issues`, HTTP 301 → 200)

**Git-native or GitHub invention:** Pure GitHub invention. There is no "issue" object anywhere in
git; this is entirely a GitHub platform/database feature.

### Star
> "Starring makes it easy to find a repository or topic again later. ... You can star repositories
> and topics to discover similar projects on GitHub. ... Starring a repository also shows
> appreciation to the repository maintainer for their work. Many of GitHub's repository rankings
> [use star counts]."
— https://docs.github.com/en/get-started/exploring-projects-on-github/saving-repositories-with-stars

**Git-native or GitHub invention:** Pure GitHub invention — a bookmark/appreciation feature with no
git equivalent at all.

### Fork
> "Forks are repositories that start as copies of another repository, called the upstream
> repository. A fork has its own settings and permissions but stays connected to the upstream
> repository. ... A branch is part of one repository. A fork is a separate repository with its own
> settings and collaboration space."
— https://docs.github.com/en/pull-requests/reference/forks (redirected from
`.../working-with-forks/about-forks`, HTTP 301 → 200)

**Git-native or GitHub invention:** GitHub invention layered on top of a git primitive. The
mechanical act is an ordinary `git clone` of the original repo into a new GitHub-hosted repo under
your account — that copying is git-level — but the *relationship* GitHub then tracks and displays
("this repo is a fork of that repo," the "compare across forks" UI, the network graph) is GitHub's
own bookkeeping, not anything git itself records. This maps directly onto misconception #4 in §6.

### Watch / Subscribe
> "When you unwatch a repository, you unsubscribe from future updates from that repository unless
> you participate in a conversation or are @mentioned."
— https://docs.github.com/en/subscriptions-and-notifications/how-tos/managing-subscriptions-for-activity-on-github/managing-your-subscriptions

Same page: you can "customize the types of event you receive notifications for (issues, pull
requests, releases, security alerts, or discussions)" per watched repository.

Older but substantively identical phrasing, confirmed still live (GitHub Enterprise Server 2.20
archived docs, HTTP 200 — cited for a cleaner one-line definition, flagged as an older doc version
rather than current Cloud docs): "You can watch a repository to receive notifications for new pull
requests and issues that are created."
— https://docs.github.com/en/enterprise-server@2.20/github/receiving-notifications-about-activity-on-github/watching-and-unwatching-repositories

The authoritative current-Cloud-docs statement of what the API field actually measures (full
context and history in §3): "In responses from the REST API, `subscribers_count` corresponds to the
number of watchers, whereas `watchers`, `watchers_count`, and `stargazers_count` correspond to the
number of users that have starred a repository."
— https://docs.github.com/en/rest/activity/watching#watching-versus-starring

**Git-native or GitHub invention:** Pure GitHub invention — a notification-subscription feature
with no git equivalent.

### Release
> "Releases are deployable software iterations you can package and make available for a wider
> audience to download and use. Releases are based on Git tags, which mark a specific point in your
> repository's history. A tag date may be different than a release date since they can be created
> at different times."
— https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases

**Git-native or GitHub invention:** A genuine hybrid, and the clearest teaching example of the
git/GitHub distinction. The **tag** underneath is a real git object (see §1). The **Release** — the
wrapper with a title, changelog notes, uploaded binary assets, and a "Latest" badge — is entirely a
GitHub database record layered on top of that tag; git itself has no concept of a "release."

### GitHub Actions
> "GitHub Actions is a continuous integration and continuous delivery (CI/CD) platform that allows
> you to automate your build, test, and deployment pipeline. You can create workflows that build and
> test every pull request to your repository, or deploy merged pull requests to production. GitHub
> Actions goes beyond just DevOps and lets you run workflows when other events happen in your
> repository."
— https://docs.github.com/en/actions/get-started/understand-github-actions (redirected from
`.../understanding-github-actions`, HTTP 301 → 200)

**Git-native or GitHub invention:** Pure GitHub invention — a hosted automation/CI platform with no
git equivalent. (Workflow files live *in* the repo as ordinary tracked YAML files under
`.github/workflows/` — that storage is git-level — but the execution engine that reads and runs
them is entirely GitHub's.)

### Summary table

| Concept | Exists in git itself? | Notes |
|---|---|---|
| Pull request | No | GitHub's own reviewable-change object |
| Issue | No | GitHub's own tracker object |
| Star | No | GitHub's own bookmark feature |
| Fork | Partially | Copy mechanics are plain `git clone`; the tracked "fork of" relationship is GitHub's |
| Watch / Subscribe | No | GitHub's own notification feature |
| Release | Partially | The underlying tag is a real git object; the packaged Release wrapper is GitHub's |
| GitHub Actions | No | Workflow files are tracked in git; the CI engine is GitHub's |
| *(for contrast)* Branch, tag, commit, HEAD, merge | Yes | Native git objects/refs — see §1 |

---

## 3. The watchers vs. subscribers vs. stargazers confusion

### What the three count fields mean today

GitHub's machine-readable API spec is silent on this at the field level: the "Get a repository"
OpenAPI schema (`https://raw.githubusercontent.com/github/rest-api-description/main/descriptions/api.github.com/api.github.com.json`)
defines `stargazers_count`, `watchers_count`, and `subscribers_count` only as bare
`{"type":"integer"}` — **zero of those fields carry a `description` anywhere in the spec.** The
reference page itself (https://docs.github.com/en/rest/repos/repos#get-a-repository) inherits that
silence.

The actual explanation lives on a different docs page, under the heading "Watching versus
starring":
> "In August 2012, we changed the way watching works on GitHub. Some API client applications may
> still be using the original 'watcher' endpoints for accessing this data. You should now use the
> 'star' endpoints instead. ...
>
> In responses from the REST API, `subscribers_count` corresponds to the number of watchers,
> whereas `watchers`, `watchers_count`, and `stargazers_count` correspond to the number of users
> that have starred a repository."
— https://docs.github.com/en/rest/activity/watching#watching-versus-starring

**Live empirical proof, pulled from the real API this session** (`GET /repos/octocat/Hello-World`,
unauthenticated):
```
stargazers_count = 3732
watchers_count   = 3732
watchers         = 3732
subscribers_count = 1733
```
`stargazers_count`, `watchers_count`, and `watchers` are identical to each other; only
`subscribers_count` (the real "clicked Watch" count) differs.

### The 2012 history

GitHub's own announcement, byline Kyle Neath, dated 2012-08-06 (the original link GitHub's own docs
cite, `github.com/blog/1204-notifications-stars`, now 301-redirects here):
> "Stars are a new way to keep track of repositories that you find interesting. Any repositories
> you were previously watching can now be found on your stars page. ... Notifications are now
> powered by the repositories you are watching. If you are watching a repository, you will receive
> notifications for all discussions."
— https://github.blog/2012-08-06-notifications-stars/

Before this change, "Watch" *was* the bookmark/favorite action (what "Star" does now); this post
split it into Star (bookmark) and Watch (notification subscription).

The engineering side of why the API field is still wrong 14 years later — GitHub's own words, from
a GitHub engineer (byline technoweenie / Rick Olson), dated 2012-09-05, page marked as a preserved
historical archive but still live (HTTP 200):
> "We recently changed the Watcher behavior on GitHub. What used to be known as 'Watching' is now
> 'Starring'. ... This works well on GitHub.com, but poses a problem for the GitHub API."
— https://developer.github.com/changes/2012-09-05-watcher-api/

That post's Phase 1 plan kept the legacy `watchers`/`watchers_count` field name pointing at
*starrers* "indefinitely" for backward compatibility, while adding new `/subscribers` and
`/stargazers` endpoints for the real, split-apart concepts — and the later phases that would have
retired the misleading legacy name were never executed (per a November 2013 update on the same
page: "API v3 will *not* include Phases 2 and 3.").

**Corroboration this is genuinely notorious, not a one-off complaint:** GitHub's own first-party
Community Discussions forum has GitHub staff confirming "by design" repeatedly — e.g.
`https://github.com/orgs/community/discussions/24795` (staff reply: "this part of the API changed
when we moved 'watching' to mean 'starring'"), `https://github.com/github/feedback/discussions/8135`
("It's not a bug."). The same confusion has independently been filed and closed as "working as
intended" in third-party API library trackers, e.g. `PyGithub/PyGithub#367`,
`KnpLabs/php-github-api#182`. (Stack Overflow itself was not reachable to the researching subagent's
tooling this session — domain-blocked — so no specific SO thread/vote-count is cited here; the
GitHub-staff-authored Community Discussions above are used instead, and are arguably stronger
sources since they're first-party.)

**A live, dated caveat worth a footnote:** the same "Watching versus starring" docs page also
states, as of within the last month: "In July 2026, ... we are introducing new access restrictions
to several public API endpoints related to watching. Access to the subscribers and subscriptions
listing endpoints will be limited to admins and collaborators." Relevant if notebook 04 builds
tooling around `subscribers_count` for arbitrary public repos going forward.

### Plain-English summary for this notebook

`stargazers_count` = number of people who clicked Star (bookmark, no notifications).
`watchers_count` (and the bare `watchers` field) = **also** the star count — a legacy name kept
around since 2012 and never fixed. `subscribers_count` = the real number of people subscribed to
notifications ("watching" in today's sense). If you want star counts, use `stargazers_count`; if you
want real watchers, use `subscribers_count`; never trust `watchers_count` to mean what its name
says. Notebook 04 will apply this properly against live data; this notebook only needs the concept
seeded so the field names don't look self-explanatory.

---

## 4. Choosing the demo repository

All figures below pulled live from the GitHub REST API this session (`api.github.com`, unauthenticated,
2026-07-27) plus direct HTTP checks on the four `github.com/...` pages (all returned HTTP 200).

| Repo | Stars | Watchers/Subs | Forks | Commits (default branch) | Contributors | Archived? | Last push | Size |
|---|---|---|---|---|---|---|---|---|
| `chaynHQ/little-window` | 39 | subscribers 1 | 6 | 497 | ~10 | **Yes** (archived) | 2023-06-21 | 7.1 MB |
| `oppia/oppia` | 6,747 | subscribers 246 | 5,624 | 16,823 | ~904 | No | today | 421 MB |
| `philc/vimium` | 26,712 | subscribers 271 | 2,596 | 5,378 | ~208 | No | 2 days ago | 6.8 MB |
| `octocat/Hello-World` | 3,732 | subscribers 1,733 | 6,318 | 3 | ~3 | No | 2024-08-20 | 1 KB |

Commit and contributor counts derived from the `Link: rel="last"` pagination header on
`GET /repos/{owner}/{repo}/commits?per_page=1` and `GET /repos/{owner}/{repo}/contributors?per_page=1&anon=true`
respectively — the last page number equals the total count at `per_page=1`. [derived]

### The paper's own citations (verified against `paper.txt` this session)

All three non-octocat candidates are genuinely cited:

> "Open Source Software for Social Good (OSS4SG) projects, driven by a focus on societal impact
> rather than technical advancement or career growth [26], ... OSS4SG projects are designed to
> address critical societal issues such as healthcare access in remote areas or safety for
> marginalized groups. For example, CommCare [1] helps health workers track disease outbreaks in
> developing nations, and Little Window [2] provides resources to support domestic violence victims
> in escaping abusive relationships."
— `paper.txt:15-27`; reference [2]: "Little Window. https://github.com/chaynHQ/little-window.
Accessed: March 12, 2025." (`paper.txt:1096-1097`)

Separately, in the retention-rate discussion, the paper names a specific paired comparison — quoted
here exactly as extracted from the PDF, including a text-extraction artifact (a running header —
"and Mohamed Ouf, Shayan Noei, Zeph Van Iterson, Mariam Guizani, Ying Zou" — got interleaved
mid-sentence by the PDF text extractor, the same kind of scrambling already documented in
`research/paper-tables-verbatim.md`):

> "This pattern is further illustrated by examples such as oppia/oppia [53] OSS4SG project, where
> 25% of developers stop [running header interleaved here] contributing, compared to 62% in the
> philc/vimium [7] [O]SS project, demonstrating the higher turnover characteristic of conventional
> OSS."
— `paper.txt:561-566` (raw, garbled)

**My cleaned reading of the same sentence, marked explicitly as an interpretation, not a second
verbatim quote:** "This pattern is further illustrated by examples such as oppia/oppia [53] OSS4SG
project, where 25% of developers stop contributing, compared to 62% in the philc/vimium [7] OSS
project, demonstrating the higher turnover characteristic of conventional OSS." References confirm
the two repos: [53] "The Oppia team. 2013. ... https://github.com/oppia/oppia" (`paper.txt:1264-1265`);
[7] "Phil Crosby and Ilya Sukhar. 2010. Vimium: The hacker's browser. https://github.com/philc/vimium"
(`paper.txt:1112-1113`).

So the paper itself explicitly pairs `oppia/oppia` (its OSS4SG example) against `philc/vimium` (its
conventional-OSS example) with a concrete number contrast — a strong hook, but see the size problem
below.

### Evaluation

- **`oppia/oppia`** is the paper's actual named OSS4SG example in the quantitative comparison, but
  at 16,823 commits, ~904 contributors, and 421 MB it is exactly the kind of repo the task brief
  warns against — a beginner opening its file tree, PR list, or issue list for the first time would
  be overwhelmed, not oriented. **Disqualified on the "small enough to browse" criterion.**
- **`philc/vimium`** is well-populated and genuinely small in file footprint (6.8 MB single-purpose
  browser extension) despite its large history (5,378 commits, ~208 contributors) — it has real
  tags (`v2.4.2` etc.), one live GitHub Actions workflow ("Copilot code review"), 1,105 closed PRs
  (644 merged), and 2,807 closed issues, so almost every concept in §1–§2 has a concrete example to
  click on. But the paper explicitly labels it the **conventional OSS** comparator, not OSS4SG — using
  it as "the" OSS4SG-relevant demo repo would misrepresent the paper's own framing.
- **`chaynHQ/little-window`** is small on every axis that matters for a first browse: 497 commits,
  ~10 contributors, 7.1 MB. It is the repo the paper's own introduction uses as *the* concrete
  illustration of what OSS4SG means (domestic-violence support). It is genuinely small enough that
  a beginner can see the whole file tree, the whole (short) commit list, and a manageable contributor
  list without being lost. It has real history to point at: 148 closed PRs (139 merged), 125 closed
  issues, 30 branches (mostly dependabot). **Trade-off, stated plainly:** it is archived (pushed
  2023-06-21, no tags, no releases, no GitHub Actions workflows) — so "still active" is honestly
  **No**, and it cannot show a live Actions run or an open discussion. GitHub's archive banner
  itself explains why: "Little Window was a clever little cat chatbot that directed women
  experiencing abuse to the information they are looking for as quickly as possible. Learn why we
  archived this project..." (repo description, fetched via API this session, links to
  `https://blog.chayn.co/why-chayn-took-down-its-chatbot-in-2020-and-what-weve-learned-about-culturally-aware-chatbots-a9587cf80df8`).
- **`octocat/Hello-World`** is GitHub's own official demo repo and by far the smallest (3 commits,
  1 KB), but it has **no connection to the paper or to OSS4SG at all**, and its 6,749 open issues
  are famously polluted by newcomers testing GitHub for the first time — noisy, not instructive, and
  disqualifying on the "prefer a repo the paper cites" criterion.

### Recommendation

**Use `chaynHQ/little-window` as the primary demo repository.** It is the smallest genuinely
browsable option among the paper-cited candidates, it is literally the paper's own worked example of
what "OSS4SG" means in human terms, and being archived is arguably a pedagogical asset here, not
just a limitation: the repo is frozen, so every screenshot, commit count, and contributor list this
notebook references will look identical to a learner opening it next year — nothing will have
drifted. The honest cost to state in the notebook: no live Actions run, no tags/releases, and "is
this project still active?" has to be answered "no" with the archive notice shown as a real,
on-screen example of what an archived repo looks like (itself a useful thing for a beginner to
recognize).

**If the notebook wants to also gesture at the paper's own oppia-vs-vimium comparison** (the 25%
vs. 62% turnover contrast), the honest way to do it without abandoning the small-repo requirement is
a single linked screenshot of `philc/vimium`'s repository home page (not a full guided browse) —
vimium is small enough in file footprint to glance at safely, and pairing one still image of it
against the fully-browsed `little-window` lets the notebook say "here is the paper's OSS4SG example
you just explored, and here is its conventional-OSS comparator" without opening a second full
walkthrough. `oppia/oppia` itself should not be browsed live in this notebook at all — link to it in
passing only, with an explicit warning that it is too large for a first-time browse.

---

## 5. Existing beginner git explanations, evaluated

### A. The Carpentries — "Version Control with Git"
https://swcarpentry.github.io/git-novice/ (still hosted under the legacy `swcarpentry` org; the
lesson is maintained by The Carpentries, the umbrella org Software Carpentry merged into in 2018)

**Does well:** opens with a relatable two-people-editing-shared-documents narrative before any
jargon; has a genuinely reassuring line — "Nothing that is committed to version control is ever
lost, unless you work really, really hard at losing it." — that lowers fear of experimentation;
splits environment setup cleanly into its own episode.

**Does badly:** 14 episodes total, soft-assumes Unix shell familiarity; GitHub itself doesn't appear
until Episode 7 ("Remotes in GitHub") — six full episodes of local command-line git happen first, a
poor match for a browser-only notebook; before Episode 1's content even starts, the learner needs
git installed and a GitHub account with MFA set up.

**Fast payoff:** slow. Episode 2 is pure `git config` setup with no repo yet; a repo exists from
Episode 3 (`git init`); the first real commit doesn't land until Episode 4. Concretely: roughly 2
full episodes and 5–10 terminal commands before anything a beginner would call "a real result"
exists.

### B. Pro Git book, chapters 1–2
https://git-scm.com/book/en/v2/Getting-Started-About-Version-Control and
https://git-scm.com/book/en/v2/Git-Basics-Getting-a-Git-Repository

**Does well:** once reached, §2.1 is lean — one framing paragraph, then straight to `git init`/`git
clone`; technically precise (correctly contrasts RCS's patch-based storage against git's snapshot
model, the right foundation for §1's central point above); clean separation of `$` command blocks
from prose.

**Does badly:** Chapter 1 ("Getting Started") is **100% theory, zero commands** — Local VCS,
Centralized VCS, Distributed VCS, "What is Git," command-line basics, installation, first-time setup
— six full conceptual subsections before Chapter 2 even starts; assumes comfort evaluating abstract
CVCS-vs-DVCS trade-offs a novice has no context for; entirely command-line, no browser/GUI
component at all, a poor match for this notebook's method.

**Fast payoff:** worst of the three evaluated. A reader going in document order passes through all
six of §1.1–1.6 before typing a single git command in §2.1 — the textbook case of front-loaded
theory this notebook must avoid.

### C. GitHub's own "Hello World" guide (chosen as the third resource)
https://docs.github.com/en/get-started/start-your-journey/hello-world

**Why this one, in one sentence:** of the alternatives considered (Learn Git Branching, Atlassian's
tutorial), this is the only one requiring zero installation and zero command line — it mirrors this
notebook's own browser-only method exactly, walking the learner through a complete
repo→branch→commit→PR→merge cycle.

**Does well:** states explicitly "You don't need to know how to code, use the command line, or
install Git"; genuinely fast payoff (below); walks the *entire* real collaborative loop — create
repo, create branch, edit/commit, open PR, merge — in 5 short steps, giving an authentic end-to-end
mental model rather than isolated demos.

**Does badly:** never touches git itself, so a learner could finish with zero mental model of what's
happening underneath (snapshots, branch pointers) and walk away still conflating git and GitHub —
directly the failure mode misconception #1 in §6 describes; terms are introduced rapid-fire across 5
steps with minimal explanation of the underlying model; happy-path only, no conflicts, no
local/remote distinction.

**Fast payoff:** best of the three by far. After a ~2–3 minute intro/prerequisites read, Step 1 of 5
already produces a real, persistent, visible artifact — an actual GitHub repository under the
learner's own account — before any git concept has to be explained at all.

**Ranking for fast payoff:** GitHub Hello World (real artifact in step 1) > Pro Git §2 alone (lean
once reached, but buried after six theory subsections) > Carpentries git-novice (~2 episodes / 5–10
commands) > Pro Git read start-to-finish.

---

## 6. Beginner misconceptions about git and GitHub

1. **"Git and GitHub are the same thing."** → Git is the version-control tool that runs locally
   (created by Linus Torvalds in 2005); GitHub is one of several companies (GitLab and Bitbucket are
   others) that hosts git repositories online and layers social/collaboration features on top. You
   can use git fully without ever touching GitHub.
2. **"A commit is a diff."** → A commit is a full snapshot of the entire project at that point, not
   a delta. See §1's "Snapshots, Not Differences" quote — this is Pro Git's own explicit correction
   of exactly this misconception.
3. **"A branch is a copy of the files."** → A branch is just a movable pointer/label to a commit; no
   files are duplicated. (Well-known/consensus among git educators — not tied to one fetched source
   this session, but directly supported by Pro Git's own "lightweight movable pointer" language in
   §1.)
4. **"Forking and cloning are the same thing."** → Cloning copies a repo to your local machine (a
   git operation, `git clone`). Forking creates a new copy of a repo under your own account **on
   GitHub** (a GitHub platform operation) — confirmed by GitHub's own definition in §2: "Forks are
   repositories that start as copies of another repository... but stays connected to the upstream
   repository."
5. **"Stars mean the same as watchers."** → Stars are bookmarks/appreciation with no notifications;
   watching (subscribing) means you're notified of activity. Confusingly, GitHub's own API field
   `watchers_count` actually mirrors star count today, not watch count — full explanation in §3.
6. **"'main'/'master' is a special name git requires, and renaming it changes how git behaves."** →
   Git has no built-in concept of a privileged default-branch name; either name behaves identically
   to git. "main" is simply the convention GitHub switched new repos to on 2020-10-01. Source:
   GitHub's own rename-guidance repo — "'main' is the most popular replacement for 'master'... it's
   short, keeps your muscle memory intact" — https://github.com/github/renaming.
7. **"`git fetch` and `git pull` do the same thing."** → `git fetch` only downloads new
   commits/branches from the remote; it never touches your working files. `git pull` is fetch
   **plus** an automatic merge into your current branch. Source (verified): "git fetch really only
   downloads new data from a remote repository - but it doesn't integrate any of this new data into
   your working files" vs. pull, which "directly integrates it into your current working copy
   files" — https://www.git-tower.com/learn/git/faq/difference-between-git-fetch-git-pull.
8. **"A 'detached HEAD' message means something is broken."** → It's a normal, safe state — HEAD is
   pointing directly at a commit instead of at a branch. Nothing is corrupted; the only real risk is
   losing new commits made in this state if you switch branches without saving them onto one first.
   Source (verified): "This exact state - when a specific commit is checked out instead of a branch
   - is what's called a 'detached HEAD'" — https://www.git-tower.com/learn/git/faq/detached-head-when-checkout-commit.
9. **"Staging (`git add`) is a pointless extra step — you should be able to commit directly."** →
   Staging lets you deliberately choose exactly which changes go into your *next* commit, enabling
   clean, focused commits rather than an all-or-nothing dump of everything you've touched. Source
   (verified, and directly relevant to §1's commit definition): "you use `git add`... to stage
   files... It may be helpful to think of it more as 'add precisely this content to the next commit'
   rather than 'add this file to the project'" — https://git-scm.com/book/en/v2/Git-Basics-Recording-Changes-to-the-Repository.

---

## 7. Explanatory diagrams for the commit graph / branching model

### Pro Git's own diagrams (fetched and confirmed live this session)

| Diagram | Image URL | Host page | Shows |
|---|---|---|---|
| "Storing data as changes to a base version of each file" (Fig. 4) | https://git-scm.com/book/en/v2/images/deltas.png | https://git-scm.com/book/en/v2/Getting-Started-What-is-Git%3F | Delta/diff-based storage (the model git does *not* use) |
| "Git stores data as snapshots of the project over time" (Fig. 5) | https://git-scm.com/book/en/v2/images/snapshots.png | same page | Snapshot-based storage (git's actual model) — the direct visual pairing for §1's central quote |
| "Commits and their parents" (Fig. 10) | https://git-scm.com/book/en/v2/images/commits-and-parents.png | https://git-scm.com/book/en/v2/Git-Branching-Branches-in-a-Nutshell | Linear commit chain, each pointing to its parent |
| "HEAD pointing to a branch" (Fig. 13) | https://git-scm.com/book/en/v2/images/head-to-master.png | same page | HEAD → branch pointer → commit, two-hop indirection |
| "A merge commit" (Fig. 25) | https://git-scm.com/book/en/v2/images/basic-merging-2.png | https://git-scm.com/book/en/v2/Git-Branching-Basic-Branching-and-Merging | Two diverged branches joined into a commit with two parents |

All five image URLs return HTTP 200 (individually verified this session, including the two
delta/snapshot images found during this compilation pass).

### License — verified from two independent sources, quoted verbatim

Book front page, https://git-scm.com/book/en/v2:
> "All content is licensed under the Creative Commons Attribution Non Commercial Share Alike 3.0
> license."

Canonical source repo, `https://raw.githubusercontent.com/progit/progit2/main/LICENSE.asc`:
> "This work is licensed under the Creative Commons Attribution-NonCommercial-ShareAlike 3.0
> Unported License. To view a copy of this license, visit
> https://creativecommons.org/licenses/by-nc-sa/3.0"

Both agree precisely: **CC BY-NC-SA 3.0 Unported.** Practical implication: the NonCommercial clause
means these exact images should not be embedded in any material whose distribution terms are
commercial or unresolved. Given this tutorial series' final distribution terms aren't pinned down,
**the safe default is not to embed any Pro Git diagram.**

### More permissive alternatives found (none are drop-in replacements)

| Asset | File URL | License (verbatim from file page) |
|---|---|---|
| Git branches fork.svg | https://upload.wikimedia.org/wikipedia/commons/a/ae/Git_branches_fork.svg | CC BY-SA 4.0 International (Wikimedia Commons) |
| Git branches merge.svg | https://upload.wikimedia.org/wikipedia/commons/7/77/Git_branches_merge.svg | CC BY-SA 4.0 International (Wikimedia Commons) |
| "A successful Git branching model" (Driessen) | https://upload.wikimedia.org/wikipedia/commons/f/f1/Git-branching-model.pdf | CC BY-SA 3.0 Unported (Wikimedia Commons) |
| Octicons git-branch icon (icon only, not an explanatory diagram) | https://upload.wikimedia.org/wikipedia/commons/e/ed/Octicons-git-branch.svg | Expat/MIT License |

Caveat: CC BY-SA drops the NonCommercial bar but keeps ShareAlike — any derivative published must
itself be CC BY-SA with attribution, a different but real obligation. Separately, the git *logo*
itself (not a book diagram) is more permissive: "Git Logo by Jason Long is licensed under the
Creative Commons Attribution 3.0 Unported License" (CC BY, no NC, no SA) —
https://git-scm.com/community/logos — but it's a brand mark, not a concept diagram.

### Recommendation: redraw in matplotlib

Given the NC restriction on every Pro Git figure and the ShareAlike encumbrance on the best CC
alternatives, **redraw all diagrams from scratch**, matching the four core ideas this notebook and
§1 need:

1. **Snapshot vs. delta contrast** (replaces Figs. 4/5) — two small side-by-side panels: one showing
   a base file plus a stack of little "patch" arrows (delta model), one showing a stack of complete
   file-shaped boxes each labeled with a full snapshot (git's model).
2. **Linear commit chain with SHA-labeled boxes and backward parent arrows** (replaces Fig. 10) — 3–4
   boxes in a row, each with a short hex SHA, each arrow pointing *backward* to its parent — the
   direction people get wrong.
3. **Branch pointer / HEAD indirection** (replaces Fig. 13) — the same chain, plus a `main` label
   pointing at the tip commit, plus a `HEAD` label pointing at the `main` label, not directly at the
   commit — the two-hop indirection is the whole point.
4. **Two branches diverging and merging into a two-parent commit** (replaces Fig. 25) — a shared
   trunk, two diverging lines of commits, and a final commit box with two incoming arrows.

All four are simple boxes/arrows/labels, well within `matplotlib` `Rectangle`/`FancyArrow`/`annotate`
— and sidestep every licensing question above entirely.

---

## Facts this notebook may assert

1. A repository is a collection of refs plus an object database of everything reachable from them —
   git's own glossary definition (§1).
2. A commit is both a noun (a point in history) and a verb (the act of snapshotting); its noun
   sense is often used the way other tools use "revision" or "version" — git's own glossary (§1).
3. A commit's identifying SHA is a 40-character hexadecimal string computed by SHA-1 over the
   commit's contents — git's own glossary + Pro Git worked example (§1).
4. A commit stores a list of its logical predecessor commit(s) — its parents — git's own glossary
   (§1).
5. A branch is a lightweight, movable pointer to a commit, not a copy of files; branches are cheap
   to create and destroy because a branch is just a 40-character SHA stored in a small file — git's
   own glossary + Pro Git (§1).
6. HEAD is a pointer to whichever branch you currently have checked out (or, in a detached state,
   directly to a commit) — git's own glossary + Pro Git (§1).
7. Merging brings another branch's changes into the current branch via an automatic process that
   can require manual conflict resolution — git's own glossary (§1).
8. A merge commit (other than a fast-forward) is a commit with more than one parent, one per merged
   branch tip — git's own glossary (§1).
9. A tag is a fixed reference under `refs/tags/` that, unlike a branch, is not moved forward by
   later commits — git's own glossary (§1).
10. A remote is another copy of the same repository living somewhere else, tracked via fetch/push —
    git's own glossary (§1).
11. Cloning creates a full local copy of a repository plus remote-tracking branches for every branch
    it had — git's own command docs (§1).
12. Git itself has no "fork" concept — confirmed by a zero-hit search of the official glossary; what
    Pro Git calls "fork" is described only in its GitHub-specific chapter as a GitHub feature (§1).
13. A commit is a full snapshot of the project's state, not a diff/delta from the previous commit —
    Pro Git's own explicit "Snapshots, Not Differences" section, contrasting git against
    delta-based tools like CVS/Subversion/Perforce (§1).
14. A pull request is GitHub's own object for proposing and discussing a merge of code changes — not
    a git concept — GitHub's own docs (§2).
15. An issue is GitHub's own tracker object for bugs, features, and discussion — not a git concept —
    GitHub's own docs (§2).
16. Starring is GitHub's own bookmark/appreciation feature, with no git equivalent — GitHub's own
    docs (§2).
17. A GitHub fork is a GitHub-tracked copy-of-a-repository relationship; the underlying copy
    operation is an ordinary git clone, but the "fork of" relationship itself is GitHub bookkeeping,
    not a git concept — GitHub's own docs (§2).
18. Watching/subscribing is GitHub's own notification feature; unwatching means you stop receiving
    updates unless mentioned or participating — GitHub's own docs (§2).
19. A GitHub Release packages a real git tag with a title, notes, and downloadable assets; the tag
    is git-native, the Release wrapper is GitHub's — GitHub's own docs (§2).
20. GitHub Actions is GitHub's own CI/CD automation platform; the workflow YAML files it runs are
    ordinary tracked files in the repo, but the execution engine is not part of git — GitHub's own
    docs (§2).
21. In today's GitHub REST API, `watchers_count` (and the bare `watchers` field) is a legacy name
    that actually mirrors `stargazers_count` (star count); the real count of people watching for
    notifications is `subscribers_count` — GitHub's own docs, "Watching versus starring" (§3).
22. This mismatch traces to a specific 2012 GitHub product change that split what used to be called
    "Watch" into "Star" (bookmark) and "Watch" (notifications), after which the API kept the old
    field name pointing at star data for backward compatibility, by GitHub's own admission,
    "indefinitely" — GitHub's own 2012 blog and engineering-changelog posts (§3).
23. `chaynHQ/little-window` had, as of this session, 39 stars, 1 subscriber, 6 forks, 497 commits,
    and about 10 contributors, and is archived (last pushed 2023-06-21) — live GitHub API data
    pulled this session (§4). [derived: commit/contributor counts from pagination `Link` header
    arithmetic]
24. `chaynHQ/little-window` ("Little Window") is directly cited in the paper's introduction as its
    worked example of an OSS4SG project, described there as providing "resources to support
    domestic violence victims in escaping abusive relationships" — `paper.txt:24-25` (§4).
25. The paper separately names `oppia/oppia` as its OSS4SG example and `philc/vimium` as its
    conventional-OSS example in one direct quantitative comparison (25% vs. 62% contributor
    turnover) — `paper.txt:561-566`, cross-checked against references [53] and [7] (§4).

---

## Source list (all URLs, deduplicated)

- https://git-scm.com/docs/gitglossary
- https://git-scm.com/docs/gitglossary#def_repository
- https://git-scm.com/docs/gitglossary#def_commit
- https://git-scm.com/docs/git-commit
- https://git-scm.com/docs/gitglossary#def_object_name
- https://git-scm.com/docs/gitglossary#def_SHA1
- https://git-scm.com/book/en/v2/Getting-Started-What-is-Git%3F
- https://git-scm.com/docs/gitglossary#def_parent
- https://git-scm.com/docs/gitglossary#def_branch
- https://git-scm.com/book/en/v2/Git-Branching-Branches-in-a-Nutshell
- https://git-scm.com/docs/gitglossary#def_HEAD
- https://git-scm.com/docs/gitglossary#def_merge
- https://git-scm.com/docs/git-merge
- https://git-scm.com/docs/gitglossary#def_tag
- https://git-scm.com/docs/git-tag
- https://git-scm.com/docs/gitglossary#def_remote
- https://git-scm.com/docs/git-remote
- https://git-scm.com/docs/git-clone
- https://git-scm.com/book/en/v2/GitHub-Contributing-to-a-Project
- https://git-scm.com/book/en/v2/Git-Internals-Git-Objects
- https://git-scm.com/book/en/v2/Git-Basics-Recording-Changes-to-the-Repository
- https://git-scm.com/book/en/v2/Git-Branching-Basic-Branching-and-Merging
- https://git-scm.com/book/en/v2/images/deltas.png
- https://git-scm.com/book/en/v2/images/snapshots.png
- https://git-scm.com/book/en/v2/images/commits-and-parents.png
- https://git-scm.com/book/en/v2/images/head-to-master.png
- https://git-scm.com/book/en/v2/images/basic-merging-2.png
- https://git-scm.com/book/en/v2 (license statement)
- https://raw.githubusercontent.com/progit/progit2/main/LICENSE.asc
- https://git-scm.com/community/logos
- https://docs.github.com/en/pull-requests/reference/pull-requests
- https://docs.github.com/en/issues/tracking-your-work-with-issues/learning-about-issues/about-issues
- https://docs.github.com/en/get-started/exploring-projects-on-github/saving-repositories-with-stars
- https://docs.github.com/en/pull-requests/reference/forks
- https://docs.github.com/en/subscriptions-and-notifications/how-tos/managing-subscriptions-for-activity-on-github/managing-your-subscriptions
- https://docs.github.com/en/enterprise-server@2.20/github/receiving-notifications-about-activity-on-github/watching-and-unwatching-repositories
- https://docs.github.com/en/rest/activity/watching#watching-versus-starring
- https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases
- https://docs.github.com/en/actions/get-started/understand-github-actions
- https://docs.github.com/en/rest/repos/repos#get-a-repository
- https://raw.githubusercontent.com/github/rest-api-description/main/descriptions/api.github.com/api.github.com.json
- https://github.blog/2012-08-06-notifications-stars/
- https://developer.github.com/changes/2012-09-05-watcher-api/
- https://github.com/orgs/community/discussions/24795
- https://github.com/orgs/community/discussions/70980
- https://github.com/github/feedback/discussions/8135
- https://github.com/orgs/community/discussions/24500
- https://github.com/github/renaming
- https://www.git-tower.com/learn/git/faq/difference-between-git-fetch-git-pull
- https://www.git-tower.com/learn/git/faq/detached-head-when-checkout-commit
- https://swcarpentry.github.io/git-novice/
- https://git-scm.com/book/en/v2/Getting-Started-About-Version-Control
- https://git-scm.com/book/en/v2/Git-Basics-Getting-a-Git-Repository
- https://docs.github.com/en/get-started/start-your-journey/hello-world
- https://github.com/chaynHQ/little-window
- https://github.com/oppia/oppia
- https://github.com/philc/vimium
- https://github.com/octocat/Hello-World
- https://blog.chayn.co/why-chayn-took-down-its-chatbot-in-2020-and-what-weve-learned-about-culturally-aware-chatbots-a9587cf80df8
- https://upload.wikimedia.org/wikipedia/commons/a/ae/Git_branches_fork.svg
- https://upload.wikimedia.org/wikipedia/commons/7/77/Git_branches_merge.svg
- https://upload.wikimedia.org/wikipedia/commons/f/f1/Git-branching-model.pdf
- https://upload.wikimedia.org/wikipedia/commons/e/ed/Octicons-git-branch.svg

**404 check:** two guessable URLs were tried and found dead, both flagged and corrected inline where
used: `git-scm.com/book/en/v2/Git-Basics-What-is-Git%3F` (real page is under `Getting-Started-`, not
`Git-Basics-`) and `git-scm.com/book/en/v2/Git-Branching-What-a-Branch-Is` (real chapter is
"Branches in a Nutshell"). Several `docs.github.com` URLs 301-redirected to new paths after a recent
site restructure (about-pull-requests → reference/pull-requests; about-issues gained a
`learning-about-issues` segment; about-forks → reference/forks; understanding-github-actions →
get-started/understand-github-actions) — all four redirect targets were independently confirmed
HTTP 200 and are the URLs listed above and cited throughout. No URL in this document returned an
uncorrected 404.

**Sourcing note on §2/§3/§5/§6:** research for these sections was split across five parallel research
passes; four completed and are cited above with cross-verification. A fifth, independently
dispatched pass covering the same GitHub-specific concepts (§2) stalled mid-run without returning a
result; rather than wait indefinitely or risk an unverified late result, §2 was completed directly
by hand-fetching each `docs.github.com` page with `curl`, stripping HTML, and grepping for the exact
quoted sentences shown above — every §2 quote was verified against raw page text this session, not
taken from an AI summary.
