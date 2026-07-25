#%% md
# 06. Cloning and reading history

Notebook 03 left a question open. The GitHub commit list endpoint hands back a commit's hash,
author and message but no `stats` block, so the lines added and deleted have to be fetched one
commit at a time. This notebook works out what that costs at the scale the paper works at [1],
then does the thing the paper does instead: copies a repository onto the disk and reads its
history locally.

That means a terminal. If you have never opened one, nothing here assumes you have. Every
command in this notebook is shown with the output it produces before you run it, and the four
errors that catch everyone have a box each with the literal text git prints.

The repository is `chaynHQ/little-window`, a small public project on GitHub. It has 497 commits
on `master`. By the end you will have read every one of them into a table, and you will know why
some of them report zero lines changed even though they are not empty.

#%% code
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, "..")

import pandas as pd
import matplotlib.pyplot as plt

from tutorial.style import OSS4SG, OSS, apply_style, label_bars, finish, savefig
from tutorial.checks import check, close_to
from scripts.extract_commits import LOG_FORMAT, RECORD_SEP, FIELD_SEP, FIELDS

apply_style()
print("imports fine")

#%% md
## Running a shell command

A shell command is a line of text handed to the operating system rather than to Python. The
operating system runs a program, the program writes some text back, and that is the whole
contract. `git` is one such program. So are `ls` and `pwd`. `cd` is not: changing directory is
something a shell does to itself, so a `cd` run through `subprocess.run` changes nothing the
notebook can afterwards see.

There are two ways to send one from a notebook. A cell line starting with `!` is passed
verbatim, minus the `!`, to the underlying operating system [7]. That is short to type and
awkward to work with, because the output arrives as printed text rather than as a Python value.
The other way is `subprocess.run`, which runs the command, waits for it to finish, and returns
a `CompletedProcess` object [8] carrying three things worth having: the exit status, whatever
the program wrote to standard output, and whatever it wrote to standard error.

This notebook uses `subprocess.run` throughout, because every command here produces output that
later cells need to parse.

The cell below asks git to identify itself. Expect one line beginning `git version`, and a
`returncode` of 0. Zero means success; every other number means failure.

#%% code
result = subprocess.run(["git", "--version"], capture_output=True, text=True)

print("returncode:", result.returncode)
print("stdout:    ", result.stdout.strip())
print("stderr:    ", repr(result.stderr))

#%% md
The command arrived as a list of strings, not as one string with spaces in it. That matters. A
list keeps the argument boundaries explicit, so a filename containing a space stays one
argument instead of silently becoming two. Handing `subprocess.run` a single string works on
some platforms and fails on others, and the failure is confusing when it comes.

`stderr` came back as an empty string rather than as an error. A program writes its normal
output to standard output and its complaints to standard error, and git uses both, so a cell
that captures only `stdout` will show you nothing at all when something goes wrong.

## Where the kernel thinks it is

Every relative path in this notebook resolves against the kernel's working directory, and that
directory is fixed when the notebook server starts rather than when you open a file [10]. If
the next cell prints anything other than `notebooks`, the `../` at the front of every path here
is pointing somewhere you did not intend.

`pwd` prints the full path of the current directory [9], and `Path.cwd()` is the Python
equivalent. The cell below asks for only the last component of that path, which is what `.name`
returns, because the last component is the part worth checking.

#%% code
print("working directory:", Path.cwd().name)
print("repository root reachable:", Path("../data/sample").is_dir())
print("clone folder:", Path("../data/cache/repos").resolve().name)

#%% md
## Predict before you run: what does the API cost here

The paper's initial catalogue is 1,039 projects [1]. Those projects hold millions of commits
between them, and the churn of a commit, meaning its lines added plus its lines deleted, is
only available from the single-commit endpoint. One request per commit.

GitHub documents a primary rate limit of 5,000 requests an hour for authenticated requests to
the REST API [11]. Notebook 02 read that same figure off a live response; here it is an input to
the arithmetic rather than something this notebook measures.

Predict the answer before you compute it. How long does it take to fetch churn for three
million commits at 5,000 requests an hour? Write down a number and a unit before running the
next cell. The unit is the part people get wrong.

#%% code
commits = 3_000_000
requests_per_hour = 5_000

hours = commits / requests_per_hour
print(f"{commits:,} commits / {requests_per_hour:,} per hour = {hours:,.0f} hours")

check(
    hours == 600,
    "Three million divided by five thousand is 600, and the unit is hours. If you wrote a "
    "number near 25 you already converted to days, which is the next line. If you wrote a "
    "number near 25 with the word years attached, the conversion was off by a factor of 365: "
    "600 hours is 25 days, and 25 years would be 219,000 hours.",
)

#%% md
600 hours. Divide by 24 and it is 25 days of continuous polling, assuming nothing fails, no
request is retried, and the quota is never shared with anything else.

Twenty five days, not twenty five years. The factor between those two answers is 365 and it is
worth stating out loud, because a wrong unit here is the difference between "impractical" and
"impossible", and only one of those two claims is true.

Now the real figure rather than the round one. The catalogue ships as four CSV files, and
`numCommits` is one of its columns, so the total is a sum rather than an estimate.

#%% code
from scripts.filter_projects import load_catalogue

catalogue = load_catalogue()
total_commits = int(catalogue["numCommits"].sum())
polling_hours = total_commits / requests_per_hour

print(f"{len(catalogue):,} projects in the catalogue")
print(f"{total_commits:,} commits between them")
print(f"{polling_hours:,.1f} hours = {polling_hours / 24:,.1f} days of polling")

#%% md
3,545,046 commits, 709.0 hours, 29.5 days.

A clone gives you every commit's churn offline, computed locally, with no quota attached. What
a clone costs is the next question, and it is the one the paper answered in its favour.

## Predict before you run: how long does a clone take

`git clone` copies a repository into a newly created directory, creates remote-tracking
branches for each branch in the cloned repository, and checks out an initial branch forked from
the repository's currently active branch [2].

`chaynHQ/little-window` has 497 commits on `master`. Predict how long the clone takes, in
seconds, and how much disk it uses, in megabytes. Write both numbers down. The next cell times
the clone and prints the elapsed seconds, so the first prediction gets settled immediately and
the second two cells later.

The cell clones into `data/cache/repos/`, which `.gitignore` excludes, so nothing here ends up
in your own git history. If that folder already holds the repository, git has nothing to fetch,
so the timer runs against a copy made from the cached clone instead and the printed line says
which of the two it measured. If the clone cannot be made at all the cell prints one calm line
and carries on, because everything after this point also runs from a log transcript committed
under `data/sample/`.

#%% code
clone_path = Path("../data/cache/repos/chaynHQ__little-window")
url = "https://github.com/chaynHQ/little-window.git"

start = time.perf_counter()
if clone_path.exists():
    label = "copying the cached clone, no network involved"
    with tempfile.TemporaryDirectory() as tmp:
        clone = subprocess.run(["git", "clone", "--quiet", str(clone_path), f"{tmp}/lw"],
                               capture_output=True, text=True)
else:
    label = "fetching over the network"
    clone = subprocess.run(["git", "clone", "--quiet", url, str(clone_path)],
                           capture_output=True, text=True)
elapsed = time.perf_counter() - start

print(f"{elapsed:.1f} seconds, {label}")
if clone.returncode != 0:
    print("the clone did not complete, so the rest of this notebook reads the transcript")

HAVE_CLONE = clone_path.exists()
print("clone available:", HAVE_CLONE)

#%% md
### If you see this

```
fatal: destination path '../data/cache/repos/chaynHQ__little-window' already exists and is not an empty directory.
```

git refuses to clone into a folder that already holds files. It does not merge, and it does not
ask. Either delete the folder or clone somewhere else. The guard above exists to make this
error impossible here, but you will meet it the first time you run a clone twice by hand.

```
fatal: repository 'https://github.com/chaynHQ/little-windwo.git/' not found
```

A typo in the owner or the repository name. git does not guess at the nearest match. This
wording was captured by running the failing command; it is not recalled from memory.

```
fatal: unable to access 'https://github.com/chaynHQ/little-window.git/': Failed to connect to 127.0.0.1 port 9 after 0 ms: Couldn't connect to server
```

The network, not the repository. Everything up to the second colon is fixed; everything after it
names the particular failure, and it varies. The line above came from running the clone through
a dead proxy. Point git at a host that does not resolve and the tail reads
`Could not resolve host:` followed by the host you named. Either way git never reached the
server, so nothing was downloaded and no half-written folder is left behind.

```
fatal: not a git repository (or any of the parent directories): .git
```

This one is not about cloning. It appears when you run `git log`, `git status` or any other
repository command from a folder that is not inside a repository. git walks up the directory
tree looking for a `.git` folder and gives up at the root. The fix is to run the command inside
the clone, which is what `git -C <path>` does for every git call in this notebook.

## What arrived on disk

A clone is two things sitting next to each other: a working tree, which is the project's files
as you would edit them, and a `.git` folder, which is the entire history in compressed form.
The working tree is the part you can read. The `.git` folder is the part the rest of this
notebook queries.

Expect 19 entries at the top level, one of which is `.git`, and expect three quarters of the
5.6 MB to be inside it.

#%% code
if HAVE_CLONE:
    entries = sorted(p.name for p in clone_path.iterdir())
    print(f"{len(entries)} entries at the top level")
    print(", ".join(entries[:8]), "...")
else:
    print("no clone on disk; this cell needs one and the rest of the notebook does not")

#%% code
def folder_bytes(path):
    return sum(p.stat().st_size for p in path.rglob("*") if p.is_file())

if HAVE_CLONE:
    whole = folder_bytes(clone_path)
    history = folder_bytes(clone_path / ".git")
    print(f"whole clone   {whole / 1e6:>6.1f} MB")
    print(f"of which .git {history / 1e6:>6.1f} MB  ({history / whole * 100:.0f}%)")
else:
    print("no clone to measure; the numbers quoted below came from one that was measured")

#%% md
Three quarters of the clone is history, and only the remaining quarter is files you could open
in an editor. That ratio is the argument against `--depth 1`, the shallow clone option, which
truncates history to the number of commits you ask for. The truncated commits
have their parent links, in git's own wording, cauterized away, and `git log` traversal
stops at the boundary with nothing in the output to say that it did [3]. A shallow clone of
this repository would hand `git log` one commit and look entirely normal doing it.

The paper's own extraction script clones with `--depth 1` and then reads the full log. That
tension is real and it is written up in `BUILD_LOG.md`; this notebook takes the full clone.

## What `git log` prints by default

Run with no options, `git log` writes a paragraph per commit: the hash, the author line, the
date, then the message indented by four spaces. Readable by a person, painful for a parser.

Expect a commit by `dependabot[bot]` dated `Tue Nov 24 14:05:03 2020 +0000`, with a message that
runs to several lines. Without a clone the same commit comes back with its date written
`2020-11-24T14:05:03Z` and its message cut to one line, for a reason two sections below.

`record_for` in the same cell is the notebook's offline path. Every cell below that would
otherwise need the clone falls through to it, so the notebook produces the same findings on a
machine with no network as on one with.

#%% code
TRANSCRIPT = Path("../data/sample/little-window-git-log.txt")

def git_log(*args):
    # errors="replace" rather than the default: git stores commit data as bytes and
    # enforces no encoding, so a name from some other repository can be undecodable.
    # little-window happens to be clean UTF-8 throughout; the guard is for the next one.
    return subprocess.run(["git", "-C", str(clone_path), "log", *args],
                          capture_output=True, text=True, errors="replace").stdout

def record_for(prefix=None):
    """One commit from the committed transcript: its nine fields and its --numstat block."""
    for record in TRANSCRIPT.read_text(encoding="utf-8").split(RECORD_SEP):
        head, _, numstat = record.strip("\n").partition("\n")
        fields = head.split(FIELD_SEP)
        if len(fields) == len(FIELDS) and (prefix is None or fields[0].startswith(prefix)):
            return dict(zip(FIELDS, fields)), numstat
    raise LookupError(prefix)

#%% md
`git log -1` asks for one commit, the newest on the current branch. Run with no format option it
prints the paragraph form: a `commit` line, an `Author` line, a `Date` line, then the message
indented by four spaces.

#%% code
if HAVE_CLONE:
    print(git_log("-1"))
else:
    f, _ = record_for()
    print("no clone on disk, rebuilding the newest commit from the transcript\n")
    print(f"commit {f['commit_sha']}\nAuthor: {f['author_name']} <{f['author_email']}>\n"
          f"Date:   {f['author_date']}\n\n    {f['subject']}")

#%% md
Two things in that output matter later.

The message is multi-line, and the blank line inside it is not decoration. Git commit messages
have a subject, then a blank line, then a body. The pipeline this notebook is heading towards
keeps `%s`, the subject, and throws the body away, which is why the offline rebuild above stops
after one line where the clone shows several.

The author is `dependabot[bot]`, an automated dependency updater rather than a person. The
paper's contributor counts have to decide what to do about accounts like that one, and
`scripts/extract_commits.py` flags them with a pattern list you can read.

## Choosing what git prints

`--pretty=format:` replaces the default paragraph with a template of your own. Anything that is
not a placeholder is printed literally; every placeholder is a percent sign and one or two
letters [4]. The pipeline in `scripts/extract_commits.py` uses nine of them.

#%% code
placeholders = pd.DataFrame([
    ("%H", "commit hash", "full 40 characters"),
    ("%h", "abbreviated commit hash", "not used by the pipeline"),
    ("%an", "author name", "who wrote the change"),
    ("%ae", "author email", "used for identity matching"),
    ("%aI", "author date, strict ISO 8601", "the date the pipeline stores"),
    ("%ad", "author date, respects --date=", "format varies by machine"),
    ("%cn", "committer name", "who applied the change"),
    ("%ce", "committer email", ""),
    ("%cI", "committer date, strict ISO 8601", ""),
    ("%s", "subject", "first line of the message only"),
    ("%P", "parent hashes", "two or more means a merge"),
], columns=["placeholder", "meaning", "note"])

placeholders

#%% md
## Author and committer are two different people

Every commit carries both. The author wrote the change; the committer put it into this history.
They are the same person most of the time and different whenever a patch is rebased, applied
from an email, or merged through a web interface. The dates differ too, and they can differ by
months.

A study that counts contributions has to pick one and say which. The paper counts authors, and
so does `scripts/extract_commits.py`, which stores both and derives `identity` from `%an` and
`%ae`.

Expect the author and committer to differ on the commit below, because it arrived through
GitHub's merge button.

#%% code
if HAVE_CLONE:
    out = git_log("-1", "--pretty=format:%an <%ae>%n%cn <%ce>%n%aI%n%cI")
    author, committer, adate, cdate = out.splitlines()
else:
    f, _ = record_for()
    author = f"{f['author_name']} <{f['author_email']}>"
    committer = f"{f['committer_name']} <{f['committer_email']}>"
    adate, cdate = f["author_date"], f["committer_date"]

print(f"author    {author}\n          {adate}")
print(f"committer {committer}\n          {cdate}")

#%% md
## Why `%aI` and not `%ad`

`%ad` prints the author date in a format that respects the `--date=` option, which means it
also respects whatever `log.date` happens to be set to in the git configuration of the machine
running the command [4]. `%aI` is strict ISO 8601, always, everywhere.

A pipeline that stores dates as text and later calls `pd.to_datetime` on them needs the second
guarantee. The difference is visible in one line.

#%% code
if HAVE_CLONE:
    print(git_log("-1", "--pretty=format:%%ad gives %ad%n%%aI gives %aI"))
else:
    print("%ad needs the clone: the pipeline never stored it, so the transcript has no copy")
    print("%aI gives", record_for()[0]["author_date"])

#%% md
`Tue Nov 24 14:05:03 2020 +0000` against `2020-11-24T14:05:03Z`. The second one sorts correctly
as a string, parses without a format argument, and cannot be misread as a different date by
someone in another locale.

That the offline path cannot show you the first of those two is the argument made twice. `%ad`
is absent from the transcript because the pipeline declined to store a value whose meaning
depends on the machine that produced it.

## One log, whether or not you have a clone

From here the notebook works on a single block of text: the full history of `little-window` in
the exact format `scripts/extract_commits.py` requests. If the clone is on disk the cell below
asks git for it. If not, it reads the same text from `data/sample/little-window-git-log.txt`,
which was captured from that clone and committed so the notebook runs offline.

The two paths were checked against each other and produce byte-identical text.

Expect 163,637 characters and 497 records either way.

#%% code
if HAVE_CLONE:
    log_text = git_log(f"--pretty=format:{LOG_FORMAT}", "--numstat")
    print("read from the clone")
else:
    log_text = TRANSCRIPT.read_text(encoding="utf-8")
    print("no clone on disk, reading the committed transcript instead")

print(f"{len(log_text):,} characters")

#%% md
## The separator problem

Here is the most practical thing in this notebook.

A commit message is free text. It can contain commas, quotation marks, tab characters and
newlines, because nothing stops an author from typing them. So the obvious idea, asking git for
`%H,%an,%s` and splitting each line on commas, breaks the moment somebody writes a subject with
a comma in it.

Predict what happens to a comma-separated parse when a commit message contains a comma. Does
the parser crash, drop the row, or silently return the wrong values? Write down which one
before running the next cell.

The next cell rebuilds exactly the lines `git log --pretty=format:'%H,%an,%s'` would print,
from the log you already have, and counts how many fail to split into three fields.

#%% code
records = [r for r in log_text.split(RECORD_SEP) if r.strip()]
heads = [r.strip("\n").partition("\n")[0].split(FIELD_SEP) for r in records]

# h[7] is the subject: FIELDS lists %s eighth, after the three committer fields.
naive_lines = [f"{h[0]},{h[1]},{h[7]}" for h in heads]
broken = [line for line in naive_lines if len(line.split(",")) != 3]

print(f"{len(naive_lines)} commits, {len(broken)} of them split into the wrong number of fields")
print("first one:", broken[0].split(",", 2)[2])

#%% md
Eight commits out of 497, and the parser does not crash. That is the answer to the prediction,
and it is the bad one.

`Redux, Conversation container component` splits into four fields instead of three. A parser
that takes the third field as the subject gets `Redux` and throws the rest away. A parser that
takes the last field gets `Conversation container component` and throws away the beginning.
Neither raises an error, so eight rows of your dataset are quietly wrong and nothing in the run
tells you.

Line-based parsing fails harder, and for a reason that has nothing to do with messages.
`--numstat` prints one extra line per file changed, after the header line. Count lines and you
count files, not commits.

#%% code
print(f"lines in the log text: {len(log_text.splitlines()):,}")
print(f"actual commits:            {len(records)}")
print(f"inflation factor:          {len(log_text.splitlines()) / len(records):.1f}x")

#%% md
### Exercise 1

1,988 lines, 497 commits. A line-count parse reports four times too many.

Put the true commit count in `commit_count` by splitting `log_text` on the record separator
rather than on newlines, and discarding empty pieces. The variable `records` above already did
this, so write the expression yourself first and then compare.

#%% code
commit_count = len([r for r in log_text.split(RECORD_SEP) if r.strip()])

check(
    commit_count == 497,
    "little-window has 497 commits on master. If you got 1,988 you split on newlines, and the "
    "extra 1,491 lines are the per-file counts --numstat prints after each header. If you got "
    "498 you kept an empty leading piece: the format string starts with the record separator, "
    "so the split produces one empty string before the first real commit.",
)

#%% md
<details><summary>Solution</summary>

```python
commit_count = len([r for r in log_text.split(RECORD_SEP) if r.strip()])
```

`RECORD_SEP` is two NUL bytes, `"\x00\x00"`. `log_text.split(RECORD_SEP)` returns 498 pieces
because the format string leads with the separator, and the first piece is the empty string
before the first commit. Filtering on `r.strip()` removes it.

</details>

### The fix

One byte does the whole job, and it is not the one that looks purpose-built.

ASCII reserves `\x1e` for a record separator and `\x1f` for a unit separator. They are the
obvious choice and they are the wrong one. Git stores both verbatim inside a commit message: a
commit made for this notebook with a subject reading `fix` then `\x1e` then `logging` then
`\x1f` then `and cache` carries both bytes in its object, confirmed with `od -c`, and `%s`
prints them back. A parser that splits on `\x1f` then reads that commit truncates the subject at
`fix`, silently, and the row it writes looks fine.

NUL is different. Ask git to put one in a commit message and it refuses:

```
error: a NUL byte in commit log message not allowed.
fatal: failed to write commit object
```

So NUL is the byte a commit object genuinely cannot carry, which makes it the one safe
separator. `%x00` emits it inside a `--pretty=format:` string, and
`scripts/extract_commits.py` is built on that:

```python
FIELD_SEP  = "\x00"
RECORD_SEP = "\x00\x00"
LOG_FORMAT = "%x00%x00" + "%x00".join(
    ["%H", "%an", "%ae", "%aI", "%cn", "%ce", "%cI", "%s", "%P"])
```

The lesson worth keeping is the one that replaced the wrong one: a character being unprintable
is not evidence that git will not store it. The only bytes safe to use as separators are the
bytes git refuses to accept, and there is exactly one of those.

Splitting on NUL recovers every field intact, including the subject with the comma in it. Expect
497 records, 9 fields each.

#%% code
parsed = pd.DataFrame([dict(zip(FIELDS, h)) for h in heads if len(h) == len(FIELDS)])

print("records parsed:", len(parsed))
print("fields per record:", len(FIELDS))
print("\nthe subject that broke the comma parse:")
print(parsed.loc[parsed.subject.str.startswith("Redux,"), "subject"].iloc[0])

#%% md
### Exercise 2

Assert that every one of the 497 records split into exactly nine fields. A record that came
back with a different count is a record whose subject swallowed a separator, and the assertion
message should point you at the separator rather than at the data.

Put the number of records with the wrong field count in `wrong_field_count`.

#%% code
wrong_field_count = sum(1 for h in heads if len(h) != len(FIELDS))

check(
    wrong_field_count == 0,
    "Every record should split into 9 fields. A non-zero count means the separator you split on "
    "appears inside somebody's commit message, author name or email. Commas, tabs, semicolons "
    "and pipe characters all appear in real messages, and so does \\x1f: git stores that byte "
    "verbatim and hands it back through %s. NUL is the byte git will not store, which is why "
    "FIELD_SEP is \\x00 and the format string joins the nine placeholders with %x00.",
)

#%% md
<details><summary>Solution</summary>

```python
wrong_field_count = sum(1 for h in heads if len(h) != len(FIELDS))
```

Zero, on 497 records, on a repository whose subject lines carry 8 commas between them and one
subject wrapped in a pair of double quotes, `Revert "fix: package.json ..." (#271)`. That is
what the one byte git refuses to store buys.

</details>

### The trap: leading separator, not trailing

Putting the record separator at the end of the format string looks equivalent and is not. With
`--numstat`, git prints the per-file counts after the header line, so a trailing separator cuts
the record between the header and the counts that belong to it. Every commit's file counts get
attached to the next commit, and the arithmetic collapses.

This one cost real time during the build of this series. The comparison below runs both.

#%% code
def parse_and_total(text, separator):
    total = kept = 0
    for record in text.split(separator):
        head, _, numstat = record.strip("\n").partition("\n")
        if len(head.split(FIELD_SEP)) != len(FIELDS):
            continue
        kept += 1
        for line in numstat.splitlines():
            bits = line.split("\t")
            # A binary file prints "-" in both count columns. int("-") raises,
            # so the row is skipped rather than counted as zero.
            if len(bits) == 3 and bits[0] != "-":
                total += int(bits[0]) + int(bits[1])
    return kept, total

if HAVE_CLONE:
    # %x00 rather than a literal NUL: a NUL byte cannot travel through argv at all.
    trailing_fmt = "%x00".join(["%H", "%an", "%ae", "%aI", "%cn", "%ce", "%cI", "%s", "%P"]) + "%x00%x00"
    trailing_text = git_log(f"--pretty=format:{trailing_fmt}", "--numstat")
    print("trailing separator:", parse_and_total(trailing_text, RECORD_SEP))
else:
    print("trailing separator: needs a clone to reproduce, expect (153, 0)")
print("leading separator: ", parse_and_total(log_text, RECORD_SEP))

#%% md
With the separator trailing: 153 records recovered out of 497, and a total churn of 0.

With the separator leading: 497 records and 101,009 lines changed.

Neither run raised an exception. The broken one produced a table, wrote a CSV, and reported a
churn column of zeroes for every project it touched.

That failure mode has a candidate in this repository. `data/sample/RQ2_commits_with_core.csv`
is a shipped file from the study's own pipeline, and its `insertions`, `deletions` and `churn`
columns are zero on every row.

#%% code
rq2 = pd.read_csv("../data/sample/RQ2_commits_with_core.csv")

print(f"{len(rq2):,} rows")
for column in ["insertions", "deletions", "churn"]:
    print(f"  {column:<11} non-zero on {int((rq2[column] != 0).sum())} rows, max {rq2[column].max()}")

#%% md
19,467 rows, zero on all of them.

The separator bug produces exactly this signature. That makes it a plausible cause and not a
demonstrated one: the script that wrote that CSV is not in this repository, so there is nothing
to read that would settle it. Both sentences are worth being able to tell apart, and the
difference between them is most of what empirical work consists of. `BUILD_LOG.md` records it
as X04, still open.

## Where churn actually comes from

`--numstat` prints, for every file a commit touched, the number of added lines, a tab, the
number of deleted lines, a tab, and the pathname [5]. Binary files print `-` in both count
columns instead of `0` and `0`, because counting lines in a PNG is not a meaningful operation.

Commit `e4b6b7d` touches six files, two of which are images. Expect two rows beginning with a
dash.

#%% code
if HAVE_CLONE:
    print(git_log("-1", "e4b6b7de5", "--numstat", "--pretty=format:%h %s"))
else:
    fields, numstat = record_for("e4b6b7de5")
    print(fields["commit_sha"][:7], fields["subject"])
    print(numstat)

#%% md
A parser that calls `int()` on those dashes raises `ValueError` and stops the run. The guard in
`scripts/extract_commits.py` is the test for a dash in the first count column that you saw in
`parse_and_total` above, which skips binary rows rather than crashing on them.

`--shortstat` prints the same information collapsed to one line, which is convenient to read
and useless to parse per file. Expect it to agree with the numeric rows above and to ignore the
two binary ones: 8 insertions and 11 deletions across 6 files.

Note what "6 files changed" counts. The two binary files are in that total even though neither
contributes a line to it, so the file count and the line counts are answering different
questions on the same row.

#%% code
if HAVE_CLONE:
    print(git_log("-1", "e4b6b7de5", "--shortstat", "--pretty=format:%h %s"))
else:
    fields, numstat = record_for("e4b6b7de5")
    rows = [line.split("\t") for line in numstat.splitlines() if line.strip()]
    ins = sum(int(r[0]) for r in rows if r[0] != "-")
    dele = sum(int(r[1]) for r in rows if r[1] != "-")
    print(fields["commit_sha"][:7], fields["subject"])
    print(f" {len(rows)} files changed, {ins} insertions(+), {dele} deletions(-)")

#%% md
## Splitting the history by parent count

Parse the whole log, compute churn per commit, and split by whether the commit has more than
one parent. A commit with two or more parents is a merge, and `%P` is where that information
lives.

Predict the median churn of a merge commit before you run this, and predict its maximum too.
Merges in this repository bring in real branches carrying real changes, some of them large.

#%% code
def churn_of(record):
    _, _, numstat = record.strip("\n").partition("\n")
    total = 0
    for line in numstat.splitlines():
        bits = line.split("\t")
        if len(bits) == 3 and bits[0] != "-":
            total += int(bits[0]) + int(bits[1])
    return total

commits_df = parsed.copy()
commits_df["churn"] = [churn_of(r) for r in records]
commits_df["is_merge"] = commits_df["parents"].str.split().str.len() > 1

print(commits_df.groupby("is_merge")["churn"].agg(["size", "median", "max"]))

#%% md
Every one of the 150 merge commits has churn 0. Not a low median: a maximum of zero.
The other 347 commits have a median of 17 and a maximum of 18,598.

This is documented behaviour, not a bug. A merge commit's diff is a combined diff, which git
defines as listing "only files which were modified from all parents", and `--diff-merges`
defaults to `off` [5]. A maintainer of PyDriller reaches the same description from the other
side, writing that in a merge commit "the files are not actually modified" and that what GitHub
shows you is the diff between the two branches rather than anything the merge commit itself
recorded [6]. Recovering merge churn needs `-m` or `--first-parent`, which changes what you are
measuring.

For a study counting how much code a person wrote, this is convenient rather than awkward. The
merging developer did not write those lines, so attributing them would inflate the wrong
person's total.

`scripts/extract_commits.py` drops merges by default. The paper's own extraction script does
not: it never passes `--no-merges`, `-m`, `--first-parent` or any other merge flag, so merge
commits sit in its shipped commit counts and churn totals. Notebook 07 measures what that costs
on the shipped table, where 22.7 percent of the rows are merges.

The non-merge side is where the real distribution lives.

#%% code
non_merge = commits_df[~commits_df.is_merge]

print(f"{len(non_merge)} non-merge commits")
print(f"  {(non_merge.churn > 0).sum()} with churn above zero")
print(f"  {(non_merge.churn == 0).sum()} with churn of exactly zero")
print(non_merge["churn"].describe().round(1).to_string())

#%% md
Six non-merge commits also report zero, and they do not get there the same way. Sort them by
what their `--numstat` block actually contains.

#%% code
def zero_shape(record):
    rows = [line.split("\t") for line in record.strip("\n").partition("\n")[2].splitlines()
            if line.strip()]
    if not rows:
        return "no file rows at all"
    if all(bits[0] == "-" for bits in rows):
        return "every row binary"
    return "every row reads 0 and 0"

zero_rows = [r for r, z in zip(records, commits_df.churn) if z == 0]
zero_non_merge = [r for r, m in zip(zero_rows, commits_df.loc[commits_df.churn == 0, "is_merge"])
                  if not m]
print(pd.Series([zero_shape(r) for r in zero_non_merge]).value_counts().to_string())

#%% md
Three, two, one. Three commits touched files whose rows read `0` and `0`, which is what git
prints for a file that had no lines in it to begin with. Two print no file rows at all. One,
`c139b4ac2`, touched six image files and nothing else, so every row reads `-` in both count
columns and the binary guard skips all of them. That is a different commit from the `e4b6b7de5`
shown earlier, which also touched six files but only two of them binary, and so reported a churn
of 19 rather than 0.

Zero churn is therefore not a reliable signal of "this is a merge", which is why the pipeline
tests `%P` rather than the churn column.

The maximum is 18,598 lines in a single commit against a median of 17, and the mean sits at
291.1. Any average taken over this column describes that one commit more than it describes the
project.

## The figure

Two bars, one per commit type, showing the share of commits reporting zero churn. Expect 100
percent for merges and 1.7 percent for everything else.

#%% code
shares = [
    (commits_df[commits_df.is_merge].churn == 0).mean() * 100,
    (non_merge.churn == 0).mean() * 100,
]
labels = [f"Merge ({int(commits_df.is_merge.sum())})", f"Non-merge ({len(non_merge)})"]

fig, ax = plt.subplots(figsize=(6, 4))
ax.bar(labels, shares, color=[OSS, OSS4SG], width=0.55)
label_bars(ax, fmt="{:.1f}%")
ax.set_ylim(0, 110)
finish(
    ax,
    title="Commits reporting zero churn under git log --numstat",
    xlabel="Commit type (chaynHQ/little-window, all 497 commits on master)",
    ylabel="Share reporting zero churn (%)",
)
_ = savefig(fig, "../figures/06-zero-churn-by-commit-type.png")

#%% md
## The whole thing in one call

`scripts/extract_commits.py` is the pipeline this notebook has been taking apart. It clones or
reuses a clone, reads the log with the leading separator, drops merges and bot accounts unless
told otherwise, normalises contributor identities, and returns one row per commit.

Run from a terminal it is one line:

```
python scripts/extract_commits.py chaynHQ/little-window --keep-merges
```

From here, import it. `keep_bots=True` holds the automated accounts in so the next exercise can
look at them. Expect 497 rows carrying 14 distinct identities, and 485 rows once the 12 bot
commits come out.

#%% code
from scripts.extract_commits import extract, enrich

if HAVE_CLONE:
    extracted = extract(["chaynHQ/little-window"], keep_merges=True, keep_bots=True)
else:
    print("no clone on disk, enriching the parsed transcript instead")
    extracted = enrich(commits_df, "chaynHQ/little-window")

people = extracted[~extracted.is_bot]

print(f"\n{len(extracted)} rows, {extracted.identity.nunique()} distinct identities")
print(f"{len(people)} rows after bot removal, {people.identity.nunique()} identities")
close_to(
    people.churn.median(), 5.0, 0.01,
    "Median churn across the 485 non-bot rows is 5.0, held down by the 150 merges at zero. "
    "Drop the merges too and the median of the remaining 335 rows is 17.0. If you got 0.0, the "
    "record separator is trailing the format string rather than leading it.",
)

#%% md
### Exercise 3

The 12 bot commits came out of a pattern list, and a pattern list is a guess. `looks_like_a_bot`
in `scripts/extract_commits.py` matches names ending in `[bot]` and a handful of known
automation accounts, and it carries a `KNOWN_HUMANS` set for names like `greenrobot` and
`shawnbot` that a substring match would misread.

Count how many of `little-window`'s 13 distinct author names the heuristic flags, and check the
list by eye. Put the count in `bot_names`.

#%% code
from scripts.extract_commits import looks_like_a_bot

all_names = extracted.author_name.unique()
bot_names = sum(looks_like_a_bot(name) for name in all_names)

print("flagged:", [n for n in all_names if looks_like_a_bot(n)])
check(
    bot_names == 1,
    "The filter flags one name, dependabot[bot], covering the 12 commits it catches. "
    "If you got 0, check that you called the function rather than referencing it. If you got a "
    "larger number, you counted commits instead of distinct names. Note the wording: 12 is what "
    "the filter finds, not how many bot commits exist. Notebook 07 finds the one it misses.",
)

#%% md
<details><summary>Solution</summary>

```python
bot_names = sum(looks_like_a_bot(name) for name in all_names)
```

One name, twelve commits, out of thirteen distinct author names in a 497-commit repository.
Those thirteen names resolve to fourteen identities, because one person committed under two
email addresses and `normalise_identity` keeps them apart. Notebook 07 is about that gap.

On a larger project the bot ratio moves and so does the risk: every name the heuristic gets
wrong is a contributor added to or removed from a count that a table in the paper later reports.

</details>

## Where this goes

The clone is still on disk under `data/cache/repos/`, and nothing in this notebook deletes it.
Point `git log` at it with whatever format string you like; the placeholder table above is the
whole vocabulary.

Notebook 07 takes the commit table this notebook produced and turns it into contributors, which
means deciding when two email addresses belong to the same person. Notebook 09 separates core
contributors from casual ones by ranking people on how many commits they made rather than on
churn, which is worth knowing in advance: the column you watched come out of `--numstat` is not
the one the core cut reads.

## References

[1] M. Ouf, S. Noei, Z. Van Iterson, M. Guizani, and Y. Zou, "An Empirical Analysis of
Community and Coding Patterns in OSS4SG vs. Conventional OSS," in *Proc. 48th Int. Conf.
Software Engineering (ICSE)*, 2026. Replication package:
https://doi.org/10.5281/zenodo.16337983

[2] Git project, "git-clone." [Online]. Available: https://git-scm.com/docs/git-clone

[3] Git project, "shallow." [Online]. Available: https://git-scm.com/docs/shallow

[4] Git project, "pretty-formats." [Online]. Available: https://git-scm.com/docs/pretty-formats

[5] Git project, "git-log." [Online]. Available: https://git-scm.com/docs/git-log

[6] D. Spadini, "Comment on issue #89: commit.modifications is empty for merge commits,"
*PyDriller*, GitHub. [Online]. Available: https://github.com/ishepard/pydriller/issues/89

[7] IPython development team, "IPython Reference: System shell access." [Online]. Available:
https://ipython.readthedocs.io/en/stable/interactive/reference.html

[8] Python Software Foundation, "subprocess: Subprocess management." [Online]. Available:
https://docs.python.org/3/library/subprocess.html

[9] Free Software Foundation, "pwd invocation," *GNU Coreutils Manual*. [Online]. Available:
https://www.gnu.org/software/coreutils/manual/html_node/pwd-invocation.html

[10] Project Jupyter, "Running the Notebook." [Online]. Available:
https://docs.jupyter.org/en/latest/running.html

[11] GitHub, "Rate limits for the REST API," *GitHub Docs*. [Online]. Available:
https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api?apiVersion=2022-11-28
