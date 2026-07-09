# Spec — `03-commits-through-the-api.ipynb`

## Job

Explain every field of a commit response. This is the exhaustive one, and
exhaustiveness is the point: the learner should finish able to say what each
key means and which ones the paper's metrics consume.

## Learning objectives

1. Name every field of a commit response and say what it holds.
2. Distinguish `commit.author` from the top-level `author`, and say what
   breaks if you count contributors by the wrong one.
3. Explain why the author date and the committer date differ, and when.
4. Follow pagination by the `Link` header rather than by constructing URLs.

## New concepts, maximum five

1. The commit object's three levels: top-level, `commit.*`, and the account
   objects.
2. Git identity against GitHub account identity.
3. Author date against committer date.
4. Pagination and the `Link` header.
5. Endpoint asymmetry: what the list gives you and what only the single-commit
   endpoint gives you.

## The two centrepieces, both confirmed live this session

**One, identity.** `commit.author` is a name and email string baked into the
commit by whoever ran `git commit`. It is unverified and can say anything. The
top-level `author` is GitHub's attempt to match that email to an account, and
it is `null` when no match exists. GitHub's own words, from the research pack:
"GitHub links a commit to a user by matching the email address in the commit
header to an email address on a GitHub account."

**Two, `stats` is missing from the list.** Confirmed live: the commit list
endpoint returns no `stats` key, while the single-commit endpoint returns
`{'total': 6, 'additions': 3, 'deletions': 3}` for `little-window`'s newest
commit and `{'total': 38, 'additions': 23, 'deletions': 15}` for `vimium`'s.
Both cached in `data/cache/`.

That asymmetry is the paper's whole reason for cloning. Churn from the API
costs one request per commit; the study covers more than three million
commits. At 5,000 requests an hour that is 600 hours, 25 days of continuous
polling, against a clone that takes seconds. The notebook computes that number
rather than asserting it, and it is the bridge into notebook 06.

## Field table

Built from the research pack's schema extraction, which came from GitHub's
embedded OpenAPI payload rather than from rendered prose. Every field gets
its type and its nullability. The `verification` object gets all thirteen
`reason` values.

## Mapping to the paper

A table with one row per metric the paper computes from commits: commit count,
commit message length, code churn, dates, contributor identity. Each row names
the field that supplies it, or says the API cannot supply it at scale.

The research pack flags that `paper.txt` never states whether the study uses
author date or committer date; only the code does, and it pulls `%ad`, the
author date. The notebook reports it that way and does not attribute the
choice to the paper.

## Exercises, minimum three

1. From a cached commit, extract `commit.author.name` and the top-level
   `author.login`, and assert whether they differ. Failure message explains
   the two are different objects with different guarantees.
2. Count how many cached commits have a null top-level `author` and assert the
   count. Failure message explains an unmatched email produces null.
3. Parse a `Link` header and assert the extracted `rel="next"` URL. Failure
   message says to follow the header rather than incrementing a page number.

## Predict-before-run, minimum two

1. "Predict whether the commit list endpoint returns line counts for each
   commit."
2. "Three million commits, one request each, 5,000 requests an hour. Predict
   how long that takes before you compute it."

## Definition of done

Runs clean from a fresh kernel, no token, entirely from cache, under 30
seconds. Field table rendered as a DataFrame. References cite the GitHub REST
documentation, git-scm, and Flint et al. 2021 on commit timestamps.
