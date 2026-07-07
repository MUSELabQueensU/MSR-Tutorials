# Spec — `01-what-is-a-repository.ipynb`

## Job

Give the learner the vocabulary the rest of the series assumes. No API, no
mining. They browse one real repository on github.com and connect every term
to something visible on the screen in front of them.

The demo repository is `chaynHQ/little-window`, cited in the paper itself as
an OSS4SG example (`paper.txt:24`, reference [2]). Live values verified this
session: 39 stars, 6 forks, 1 subscriber, 55 open issues, JavaScript, 7,110 KB.
It is small enough to browse whole.

## Learning objectives

1. State what git is, what GitHub is, and which of the two owns each concept.
2. Describe a commit as a snapshot with a parent, not a diff.
3. Distinguish a pull request from an issue, and a fork from a clone.
4. Read a repository's front page and name what each number counts.

## New concepts, maximum five

1. Repository and commit, with the SHA and the parent link.
2. Branch and HEAD as moving pointers.
3. Fork and clone, and why only one of them is a git operation.
4. Pull request and issue, both GitHub inventions.
5. Star, watch and subscriber, and why the API's names disagree with the UI's.

## The centrepiece: watchers against subscribers

Confirmed live this session on four repositories. `watchers_count` equals
`stargazers_count` exactly, every time, while `subscribers_count` is a
different and much smaller number:

| Repository | stars | watchers | subscribers |
|---|---|---|---|
| `chaynHQ/little-window` | 39 | 39 | 1 |
| `oppia/oppia` | 6,747 | 6,747 | 246 |
| `philc/vimium` | 26,712 | 26,712 | 271 |
| `OpenRefine/OpenRefine` | 11,925 | 11,925 | 448 |

GitHub separated starring from watching in 2012 and the API field names never
caught up. The paper reports Subscriber Count, which is the unambiguous field,
and the notebook says so. These four rows are read from `data/cache/`, so the
lesson runs offline.

## Structure

Guided browsing, cell by cell. Each section names what to click, what they
will see, and what it means. Screenshots are not embedded: the learner looks
at the real page, and the notebook reads the cached JSON beside it so the two
views can be compared. Diagrams are drawn in matplotlib, never hotlinked:
Pro Git's figures are CC BY-NC-SA and the NC clause rules them out.

## Figures, all matplotlib

1. A commit graph: five commits on a line with SHAs and parent arrows, then a
   branch pointer and HEAD drawn on top.
2. Snapshot against diff, side by side, to kill the commonest misconception.
3. Fork and clone as two arrows from one origin, one staying on GitHub and one
   landing on the learner's disk.

## Exercises, minimum three

1. Read the cached `little-window` repository object and assert stars, forks
   and subscribers are 39, 6 and 1. Failure message names which field is which.
2. Assert `watchers_count == stargazers_count` across all four cached
   repositories. Failure message states this is a legacy alias, not a bug in
   the learner's code.
3. Given a commit's `parents` array, assert whether it is a merge commit.
   Failure message explains that a merge commit has two parents.

## Predict-before-run, minimum two

1. "Before looking: `little-window` has 39 stars. Predict its subscriber
   count."
2. "Predict whether `watchers_count` counts the same people as
   `subscribers_count`."

## Definition of done

Runs clean from a fresh kernel, no token, no network, under 20 seconds.
Three matplotlib diagrams saved to `figures/`. References cite the paper, the
git glossary, Pro Git, and the GitHub REST documentation.
