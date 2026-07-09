# Spec — `06-cloning-and-reading-history.ipynb`

## Job

The learner's first terminal exposure, handled gently. They clone one small
repository and read its history with `git log`. The notebook answers the
question notebook 03 set up: why does the paper clone instead of using the API?

## Learning objectives

1. Run a shell command from a notebook and read its output.
2. Clone a repository and say what arrived on disk.
3. Read `git log` with a format string, and name each placeholder.
4. Explain why churn at scale needs a clone rather than the API.

## The motivating arithmetic, carried over from notebook 03

The commit list endpoint returns no `stats`. Only the single-commit endpoint
does, so churn costs one request per commit. The paper covers more than three
million commits. At 5,000 requests an hour that is 600 hours, 25 days of
continuous polling, against a shallow clone that takes seconds.

The learner computes it themselves before the answer is stated.

## New concepts, maximum five

1. A shell command, and `!` or `subprocess.run` from a notebook.
2. The working directory, and why it is not always where you think.
3. `git clone`, and what a shallow clone costs you.
4. `git log --pretty=format:` and its placeholders.
5. `--numstat`, which is where churn actually comes from.

## The demo repository

`chaynHQ/little-window`. Small, real, cited in the paper. The notebook clones
it into `data/cache/repos/`, which `.gitignore` excludes, and deletes nothing:
the learner should be able to poke at it afterwards.

Guard the clone: if the folder already exists, skip and say so. If there is no
network, say so calmly and fall back to a git log transcript committed under
`data/sample/`. The notebook must run offline.

## The format-string table

Every placeholder the pipeline uses, as a DataFrame: `%H`, `%h`, `%an`, `%ae`,
`%aI`, `%ad`, `%cn`, `%ce`, `%cI`, `%cd`, `%s`, `%P`. Author against committer
gets its own short section, and `%aI` is preferred over `%ad` because it is
strict ISO 8601 and parses without a format string.

## The separator problem

Commit messages contain newlines, commas and quotes, so a naive
comma-separated `git log` cannot be parsed. The notebook shows a message that
breaks a naive parse, then fixes it with a NUL or custom record separator.
This is the single most practical thing in the notebook.

## Exercises, minimum three

1. Compute the hours of API polling needed for three million commits at 5,000
   per hour and assert 600. Failure message names the arithmetic and warns
   that the natural unit here is days, not years.
2. Run `git log` with a format string and assert the field count per record.
   Failure message points at the separator.
3. Find a commit whose message contains a newline and assert a naive
   line-count parse gives the wrong number of commits. Failure message
   explains why the count is inflated.

## Predict-before-run, minimum two

1. "Predict how long it takes to clone a repository with 700 commits."
2. "Predict what happens to a comma-separated parse when a commit message
   contains a comma."

## Error-recovery boxes

- `fatal: not a git repository (or any of the parent directories): .git`
- `fatal: destination path 'little-window' already exists and is not an empty directory`
- `fatal: repository '...' does not exist`

## Definition of done

Runs clean from a fresh kernel, offline, under 90 seconds including the clone
when the network is present. References cite git-scm, Pro Git, and the paper.
