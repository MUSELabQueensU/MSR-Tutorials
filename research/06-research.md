# Research Pack 06 — Cloning and Reading History

For `06-cloning-and-reading-history.ipynb`. This is the learner's first terminal exposure: `git clone`, `git log` with format strings, `--numstat`/`--shortstat`, why merge commits are treated specially, and how to parse `git log` output without it breaking on a commit message that contains a comma or a blank line. Audience: someone who has never opened a terminal.

## How this pack was built

Two sources, cross-checked against each other:

1. Official Git documentation (`git-scm.com/docs/...`), fetched and grepped directly in this session — independently, once by me and once by a research agent, on overlapping pages. Every quote below that carries an HTTP status was checked with `curl` this session; both passes agree on every quote in common.
2. The project's own reference pipeline on the T7 drive, `/Volumes/T7/Toturials/Replication pkg/RQ 2/experiment_commit_analysis.py`, read directly (not imitated — GOAL.md marks it reference-only). This is what the paper's own extraction script actually does, and it disagrees with the official docs' guidance in three separate places, which are flagged inline below rather than smoothed over. Also read: `/Volumes/T7/MSR-Tutorials/data/sample/RQ2_commits_with_core.csv` (the shipped 19,468-row sample) and the beginner error text, which I captured by actually running the commands in a scratch directory this session rather than quoting from memory.

---

## 1. `git clone`

**Official description**, `https://git-scm.com/docs/git-clone`, HTTP 200:

> "Clones a repository into a newly created directory, creates remote-tracking branches for each branch in the cloned repository (visible using `git branch --remotes`), and creates and checks out an initial branch that is forked from the cloned repository's currently active branch."

### `--depth` and what a shallow clone loses

`--depth` itself, same page:

> "Create a shallow clone with a history truncated to the specified number of commits. Implies `--single-branch` unless `--no-single-branch` is given to fetch the histories near the tips of all branches. If you want to clone submodules shallowly, also pass `--shallow-submodules`."

There is no warning section on the `git-clone` page itself (confirmed by grepping the raw HTML for note/warning anchors — none exist). The warning lives on the dedicated glossary/reference page, `https://git-scm.com/docs/shallow`, HTTP 200:

> "Shallow commits do have parents, but not in the shallow repo, and therefore grafts are introduced pretending that these commits have no parents. `$GIT_DIR/shallow` lists commit object names and tells Git to pretend as if they are root commits (e.g. "git log" traversal stops after showing them; "git fsck" does not complain saying the commits listed on their "parent" lines do not exist)."

And the `gitglossary` entry, `https://git-scm.com/docs/gitglossary`, HTTP 200:

> "A shallow repository has an incomplete history some of whose commits have parents cauterized away (in other words, Git is told to pretend that these commits do not have the parents, even though they are recorded in the commit object)."

This is the load-bearing sentence for the notebook: **"git log" traversal stops** at the shallow boundary. A `--depth 1` clone doesn't give you a smaller version of the same history — it gives you a repository where `git log` shows exactly the commits you asked for and then simply ends, with no way to tell from `git log` alone whether that's the true start of the project or an artificial cliff edge (`--reject-shallow` exists specifically because shallow repos are considered untrustworthy sources: "Fail if the source repository is a shallow repository").

### `--bare`

> "Make a bare Git repository. That is, instead of creating <directory> and placing the administrative files in <directory>/.git, make the <directory> itself the $GIT_DIR. This obviously implies the --no-checkout because there is nowhere to check out the working tree. Also the branch heads at the remote are copied directly to corresponding local branch heads, without mapping them to `refs/remotes/origin/`. When this option is used, neither remote-tracking branches nor the related configuration variables are created."

A bare clone skips the working tree (no checked-out files on disk to browse), but it does **not** truncate history and does **not** filter blobs — everything `git log`, `git show`, and `git diff` need is still there. It saves the disk space of one working-tree copy, not the space of the object database.

### `--filter=blob:none` (partial clone)

Same page, HTTP 200:

> "Use the partial clone feature and request that the server sends a subset of reachable objects according to a given object filter. When using `--filter`, the supplied <filter-spec> is used for the partial clone filter."
>
> "For example, `--filter=blob:none` will filter out all blobs (file contents) until needed by Git. Also, `--filter=blob:limit=<size>` will filter out all blobs of size at least <size>."

There is a dedicated page, `https://git-scm.com/docs/partial-clone`, HTTP 200, and its "Non-Goals" section is the sentence that settles the "which one for mining" question:

> "Partial clone is a mechanism to limit the number of blobs and trees downloaded within a given range of commits — and is therefore independent of and not intended to conflict with existing DAG-level mechanisms to limit the set of requested commits (i.e. shallow clone, single branch, or fetch <refspec>)."

In plain terms: blob filtering and commit-history truncation are two independent knobs. `--filter=blob:none` turns off the first one only. Commit history — the thing `git log` walks — stays complete.

### Which one should a mining study use, and why

Grounded strictly in the quotes above: a study that needs every commit's hash, author, date, and message, but not necessarily the full file contents at every point in history, should use **`--filter=blob:none`**. The `partial-clone` page states blob filtering is independent of history-truncating mechanisms like shallow clone; a GitHub Engineering blog post (flagged below as non-official) confirms this operationally: "These clones download all reachable commits and trees while fetching blobs on-demand." `--depth` is disqualified by its own docs: "history truncated," and `git log` traversal "stops" at the shallow boundary (`shallow` doc page, above) — exactly what a mining study cannot afford, since it needs to count *all* commits. `--bare` is safe (full history, full blobs) but doesn't buy the size reduction blob filtering does, since it never discards file contents — it only skips the working-tree checkout.

### Size numbers

Nothing with concrete numbers appears in the official Git 2.19.0 release notes (checked `https://raw.githubusercontent.com/git/git/v2.19.0/Documentation/RelNotes/2.19.0.txt`, HTTP 200, grepped for percentages — none found). The concrete numbers come from a **non-official** source, GitHub's engineering blog, `https://github.blog/open-source/git/git-clone-a-data-driven-study-on-cloning-behaviors/`, HTTP 200, quoted verbatim and clearly flagged as not part of the official docs:

| Repo | blobs | trees | commits | size (MB) |
|---|---|---|---|---|
| jquery/jquery | 14,779 | 22,579 | 7,873 | 40 |
| apple/swift | 390,116 | 649,322 | 132,316 | 750 |
| torvalds/linux | 2,174,798 | 4,619,864 | 968,500 | 4,000 |

For `jquery/jquery`, the post's own clone-time table (verbatim): shallow clone is "6x faster than T1 [full clone]"; treeless partial clone is "2.5x faster than T1"; blobless partial clone (`--filter=blob:none`) is "2.5x faster than T1." The post's own headline finding, quoted: "The biggest finding is that shallow fetches are the worst possible options, in particular from full clones" — because "the existence of a 'shallow boundary' disables an important performance optimization on the server." A second GitHub post, `https://github.blog/open-source/git/get-up-to-speed-with-partial-clone-and-shallow-clone/`, HTTP 200, states shallow clones "put undue stress on later fetches, so they are strongly discouraged for developer use" — and separately confirms blobless clones "download all reachable commits and trees while fetching blobs on-demand," which is exactly what a full-history, no-file-contents mining collector needs.

### A real, paper-specific contradiction of this exact guidance

The paper's own reference extraction script does the opposite of what the docs above recommend. `/Volumes/T7/Toturials/Replication pkg/RQ 2/experiment_commit_analysis.py:129-133`:

```python
subprocess.run([
    "git", "clone", "--depth", "1",
    f"https://github.com/{repo_name}.git",
    str(clone_path)
], check=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
```

It clones with `--depth 1` — the exact option the `shallow` docs page says makes "git log" traversal stop after showing the truncation boundary — and then, seven lines later (`experiment_commit_analysis.py:74`), runs `git log --pretty=format:...` expecting to walk the *full* commit history. Taken at face value, a `--depth 1` clone would hand that `git log` call exactly one commit. This is a genuine, citable tension between what the script does and what a full-history mining pass needs; it is not resolved further here, and it's worth presenting to the notebook's reader as a real bug-hunting moment rather than glossing over it.

---

## 2. `git log` format placeholders

Full table, `https://git-scm.com/docs/pretty-formats`, HTTP 200, quoted verbatim:

| Placeholder | Meaning (verbatim) |
|---|---|
| `%H` | "commit hash" |
| `%h` | "abbreviated commit hash" |
| `%an` | "author name" |
| `%ae` | "author email" |
| `%aI` | "author date, strict ISO 8601 format" |
| `%ad` | "author date (format respects --date= option)" |
| `%cn` | "committer name" |
| `%ce` | "committer email" |
| `%cI` | "committer date, strict ISO 8601 format" |
| `%cd` | "committer date (format respects --date= option)" |
| `%s` | "subject" |
| `%b` | "body" |
| `%P` | "parent hashes" |
| `%D` | "ref names without the " (", ")" wrapping." |
| `%f` | "sanitized subject line, suitable for a filename" |
| `%x00` | "`%x` followed by two hexadecimal digits is replaced with a byte with the hexadecimal digits' value (we will call this "literal formatting code" in the rest of this document)." |

### `%aI` vs `%ad` — why the notebook should use `%aI`

The distinction is right there in the docs' own wording: `%ad` "respects `--date=` option" — meaning its output format is *not fixed*, it depends on how the command was invoked or on `log.date` configuration — while `%aI` is "strict ISO 8601 format," always. A mining pipeline that stores dates as text and later calls `pd.to_datetime()` on them needs a format that doesn't silently change between machines or `git config` setups. `%aI` guarantees that; `%ad` does not.

### A real, paper-specific instance of exactly this problem

The reference script uses `%ad`, not `%aI` (`experiment_commit_analysis.py:74`: `"date": "%ad"`). Git's own docs say `%ad`'s format "respects `--date=` option" and is therefore not fixed. Yet the shipped sample data, `/Volumes/T7/MSR-Tutorials/data/sample/RQ2_commits_with_core.csv`, row 2, shows:

```
d053593b46358a59e43fa33167b8dcaa21a27d5b,Alifa Ara <alifaaraheya@gmail.com>,2025-06-01T15:20:36-04:00,...
```

`2025-06-01T15:20:36-04:00` is strict-ISO-8601-with-offset — the `%aI` format, not `%ad`'s undecorated default (which normally looks like `Thu Jan 1 00:00:00 1970 +0000`). Either the machine that produced this CSV had `log.date` (or an equivalent `--date=` setting) configured globally to `iso-strict`, or a different extraction path than the one shown in this script actually produced the shipped file. This is flagged as an open discrepancy, not resolved further — exactly the kind of thing worth showing a beginner as a real "the docs and the data don't match, go find out why" exercise rather than a tidy worked example.

---

## 3. `--numstat` and `--shortstat`

Identical verbatim text on both `https://git-scm.com/docs/git-log` and `https://git-scm.com/docs/git-diff`, both HTTP 200 (git-log inherits diff options from git-diff):

> "`--numstat` Similar to `--stat`, but shows number of added and deleted lines in decimal notation and pathname without abbreviation, to make it more machine friendly. For binary files, outputs two `-` instead of saying `0` `0`."

> "`--shortstat` Output only the last line of the `--stat` format containing total number of modified files, as well as number of added and deleted lines."

The exact output layout for `--numstat`, quoted from `git-diff`'s "other diff formats" section, HTTP 200:

> "An entry in `--numstat` output looks like this:
> ```
> 1	2	README
> 3	1	arch/{i386 => x86}/Makefile
> ```
> That is, from left to right: 1. the number of added lines; 2. a tab; 3. the number of deleted lines; 4. a tab; 5. pathname (possibly with rename/copy information); 6. a newline."

Constructed examples (not quoted from the docs — the docs give the format above but not a full worked example including binary and shortstat together):

```
3	1	src/main.py
-	-	assets/logo.png
 2 files changed, 3 insertions(+), 1 deletion(-)
```

The `-\t-` line is how a binary file (e.g. `logo.png`) shows up in `--numstat` output, per the verbatim "outputs two `-` instead of saying `0` `0`" rule above — this matters for a churn pipeline: a naive `int()` cast on the numstat columns will crash on a binary file's `-`, and a script needs to check for it explicitly rather than assume every row is numeric.

---

## 4. Merge commits and `--no-merges`

`https://git-scm.com/docs/git-log`, HTTP 200:

> "`--no-merges` Do not print commits with more than one parent. This is exactly the same as `--max-parents=1`."

Default merge-diff behavior, same page:

> "`--diff-merges=<format>` Specify diff format to be used for merge commits. Default is `off` unless `--first-parent` is in use..."
> "`combined` `c` Show differences from each of the parents to the merge result simultaneously instead of showing pairwise diff between a parent and the result one at a time. Furthermore, it lists only files which were modified from all parents."

Why this makes a merge commit's numstat misleading for mining, from a maintainer of PyDriller (a well-known Python MSR mining library) explaining the exact same behavior on a GitHub issue thread, `https://github.com/ishepard/pydriller/issues/89`, HTTP 200:

> "In a merge commit, the files are not actually modified... What you see in GitHub is not what changed in the merge commit, but just the diffs between all the files that were modified in the right branch against the left branch. But if you take the single commit, nothing changed there."
> "This is because when using `git show`, git is using a combined diff. A combined diff lists only files which were modified from all parents."

That maintainer's plain-English account and git's own official "combined" description above say almost the same sentence independently ("lists only files which were modified from all parents"), which cross-confirms both. PyDriller's own docs expose the same filter as a first-class option, `https://pydriller.readthedocs.io/en/latest/repository.html`, HTTP 200: `only_no_merge` (bool): "only analyses commits that are not merge commits." The teaching point for the notebook: a merge commit's numstat doesn't describe code the merging developer personally wrote — it's a diff artifact of reconciling two branches — so churn totals computed per-author will overcount or misattribute activity if merge commits aren't excluded (or handled with `--first-parent` explicitly).

### A real, paper-specific instance of exactly this problem

The reference script never passes `--no-merges`, `-m`, `--first-parent`, or any merge-related flag anywhere (confirmed by grepping the full file for "merge" — the only hits are unrelated: `pd.merge()` calls combining two DataFrames later in the pipeline, not a git-level merge-commit filter). Merge commits are included in the paper's own commit counts and churn totals as shipped, exactly the situation the docs and PyDriller quote above warn about.

---

## 5. The separator problem

`-z`, `https://git-scm.com/docs/git-log`, HTTP 200:

> "Separate the commits with NULs instead of newlines. Also, when `--raw` or `--numstat` has been given, do not munge pathnames and use NULs as output field terminators. Without this option, pathnames with "unusual" characters are quoted as explained for the configuration variable `core.quotePath` (see git-config[1])."

`%x00`, `https://git-scm.com/docs/pretty-formats`, HTTP 200 (repeated from §2 for context):

> "`%x` followed by two hexadecimal digits is replaced with a byte with the hexadecimal digits' value."

### The recipe, grounded strictly in the two quotes above

`-z` makes git separate whole commit *records* with NUL bytes instead of newlines, and — when combined with `--numstat` — also makes it terminate *fields within* the numstat output with NUL instead of the usual newline/quoting behavior. Separately, `%x00` inside a `--pretty=format:` string inserts a literal NUL byte anywhere you place it, which lets you delimit the individual fields of your own format string (hash, author, email, date, subject) with a byte that cannot legally appear inside a commit message, author name, or email address. A commit message can contain newlines, commas, tabs, and quotes — all of the characters a naive `.split(",")` or `.split("\n")` parser would choke on — but it cannot contain a raw NUL byte, since Git commit messages are UTF-8 text. Concretely: a format string like `%H%x00%an%x00%ae%x00%aI%x00%s` run under `git log -z` gives one record per commit (terminated by NUL, not newline) with five NUL-separated fields inside it — split each record on `\x00` in Python and every field, including a subject line with commas in it, comes out intact.

### A real, paper-specific instance of a fragile alternative

The reference script does not use `-z` or NUL separation anywhere. Instead it wraps `git log --pretty=format:...` output in a hand-rolled Perl one-liner (`experiment_commit_analysis.py:74-88`) that reconstructs JSON by watching for a sentinel string `:FILES:` and blank lines to detect record boundaries. This is a working but fragile alternative to the documented `-z`/`%x00` approach — it depends on no commit message ever containing the literal text `:FILES:` and on blank-line detection lining up correctly with where `--numstat` output ends. It's a useful contrast for the notebook: here is the robust, documented way, and here is what a real research pipeline actually shipped with instead.

---

## 6. Terminal basics, for someone who has never opened one

**`pwd`** — GNU Coreutils manual, `https://www.gnu.org/software/coreutils/manual/html_node/pwd-invocation.html`, HTTP 200:

> "`pwd` prints the name of the current directory."

Corroborating, Software Carpentry's "The Unix Shell," `https://swcarpentry.github.io/shell-novice/02-filedir.html`, HTTP 200:

> "...let's find out where we are by running a command called `pwd` (which stands for 'print working directory')."

**`cd`** — same Software Carpentry page:

> "One example is the `cd` (change directory) command."

**`ls`** — GNU Coreutils manual, `https://www.gnu.org/software/coreutils/manual/html_node/ls-invocation.html`, HTTP 200:

> "The `ls` program lists information about files (of any type, including directories)."

**Running a shell command from inside Jupyter with `!`** — IPython's official reference, `https://ipython.readthedocs.io/en/stable/interactive/reference.html`, HTTP 200:

> "System shell access. Any input line beginning with a `!` character is passed verbatim (minus the `!`, of course) to the underlying operating system. For example, typing `!ls` will run 'ls' in the current directory."

**`subprocess.run`** — Python's official docs, `https://docs.python.org/3/library/subprocess.html`, HTTP 200:

> "Run the command described by args. Wait for command to complete, then return a `CompletedProcess` instance."

**What is "the working directory" of a notebook** — Jupyter's official docs, `https://docs.jupyter.org/en/latest/running.html`, HTTP 200:

> "When the notebook opens in your browser, you will see the Notebook Dashboard, which will show a list of the notebooks, files, and subdirectories in the directory where the notebook server was started."

In practice: `!pwd` (or `subprocess.run(["pwd"], ...)`) run in the first cell of a fresh notebook tells you exactly which directory relative paths like `git clone` targets or `data/sample/...` will resolve against — this is worth running as the very first command of the notebook, before anything else, since every subsequent `!git ...` call depends on it.

---

## 7. Beginner misconceptions

Ten, each with the literal terminal output where one exists — captured by actually running the command in a scratch directory this session, not recalled from memory.

1. **"`git status` or `git log` will work in any folder, since Git is installed on my computer."** No. Running `git status` outside a repository (tested directly):
   ```
   fatal: not a git repository (or any of the parent directories): .git
   ```
   Git only works inside a folder that has a `.git` subfolder somewhere in it or one of its parents.

2. **"If I type the URL slightly wrong, `git clone` will just clone the closest match, or warn me and ask."** No — it fails outright. Tested against a URL for a repository that doesn't exist:
   ```
   Cloning into 'this-repo-does-not-exist-abc456'...
   remote: Repository not found.
   fatal: repository 'https://github.com/this-user-does-not-exist-xyz123/this-repo-does-not-exist-abc456.git/' not found
   ```

3. **"I can clone into a folder that already has files in it — Git will just add to it."** No, if the folder is non-empty. Tested by creating a folder with one file in it first, then cloning into it:
   ```
   fatal: destination path 'already-exists-dir' already exists and is not an empty directory.
   ```

4. **"Right after `git init`, `git log` will at least print something, even if it's empty."** No — an empty repository has no commits to log at all. Tested directly after `git init` with zero commits:
   ```
   fatal: your current branch 'main' does not have any commits yet
   ```

5. **"I can just start committing — Git doesn't need to know who I am."** No. Tested with `user.name`/`user.email` unset:
   ```
   Author identity unknown

   *** Please tell me who you are.

   Run

     git config --global user.email "you@example.com"
     git config --global user.name "Your Name"

   to set your account's default identity.
   Omit --global to set the identity only in this repository.

   fatal: empty ident name (for <>) not allowed
   ```
   This is exactly why `%an`/`%ae` (author name/email, §2) exist as separate, always-populated fields in `git log` output — every commit is required to carry an identity before Git will even create it.

6. **"A `--depth 1` shallow clone is basically the same as a full clone, just faster — the history is all still there, just compressed."** No. Per the official `shallow` docs (§1): the truncated commits have their parent links "cauterized away," and `"git log" traversal stops after showing them.` A shallow clone doesn't compress history, it deletes it below a cutoff — with no built-in signal in `git log`'s output that anything was cut off.

7. **"`%ad` and `%aI` print the date the same way — they're basically interchangeable."** No. Per the docs (§2), `%ad`'s format "respects `--date=` option," meaning it can vary by machine or config; `%aI` is always "strict ISO 8601 format." Use `%aI` in any pipeline that will later parse the date programmatically.

8. **"The file list `git log --numstat` shows for a merge commit tells you what the person who did the merge actually wrote."** No — per §4, a merge commit's diff is a "combined diff" that "lists only files which were modified from all parents," which is an artifact of reconciling two branches, not a record of code the merging developer personally authored. This is why mining studies typically pass `--no-merges`.

9. **"Typing `!ls` in a Jupyter cell is just a cute trick, like a comment — it doesn't really do anything the notebook understands."** No — per IPython's own docs (§6), a leading `!` sends the rest of the line "verbatim... to the underlying operating system." It is a real shell command, not decoration, and it runs in whatever the notebook's actual working directory is.

10. **"The notebook's working directory is wherever I dragged the data files."** No — per Jupyter's docs (§6), it's fixed at server-start time: "the directory where the notebook server was started." Moving a CSV next to the `.ipynb` file doesn't change what `pwd` reports; only starting Jupyter from a different folder does.

---

## Facts this notebook may assert

1. `git clone`'s official description: "Clones a repository into a newly created directory, creates remote-tracking branches for each branch in the cloned repository..., and creates and checks out an initial branch that is forked from the cloned repository's currently active branch." Source: `https://git-scm.com/docs/git-clone`.
2. A shallow clone (`--depth`) truncates history such that "git log" traversal stops at the boundary, and the truncated commits' parent links are described as "cauterized away." Source: `https://git-scm.com/docs/shallow` and `https://git-scm.com/docs/gitglossary`.
3. `--filter=blob:none` (partial/blobless clone) is documented as independent of commit-history-limiting mechanisms like shallow clone — full commit history is preserved, only file contents (blobs) are deferred. Source: `https://git-scm.com/docs/partial-clone` ("Non-Goals" section) and `https://git-scm.com/docs/git-clone`.
4. `--bare` relocates `$GIT_DIR` and skips the working-tree checkout, but does not truncate history or filter blobs. Source: `https://git-scm.com/docs/git-clone`.
5. `%aI`/`%cI` are strict ISO 8601 timestamps, fixed format; `%ad`/`%cd` "respect the `--date=` option" and are not a fixed format. A mining pipeline should prefer `%aI`. Source: `https://git-scm.com/docs/pretty-formats`.
6. `--numstat` shows added/deleted line counts and full pathnames, machine-friendly; binary files show `-` instead of `0` `0` in both count columns. Source: `https://git-scm.com/docs/git-log` and `https://git-scm.com/docs/git-diff`.
7. `--shortstat` outputs only the summary line: files changed, insertions, deletions. Source: same as above.
8. `--no-merges` excludes commits with more than one parent; a merge commit's default diff is a "combined diff" listing only files modified relative to all parents, not a record of what the merging developer personally wrote. Source: `https://git-scm.com/docs/git-log` and PyDriller maintainer explanation, `https://github.com/ishepard/pydriller/issues/89`.
9. `-z` separates commit records with NUL bytes instead of newlines and (with `--numstat`) NUL-terminates fields instead of quoting unusual characters; `%x00` inserts a literal NUL byte into a `--pretty=format:` string. Together these let a parser split git log output reliably even when commit messages contain newlines, commas, or quotes. Source: `https://git-scm.com/docs/git-log` and `https://git-scm.com/docs/pretty-formats`.
10. The paper's own reference extraction script clones with `git clone --depth 1` (`experiment_commit_analysis.py:129-133`) while immediately relying on `git log --pretty=format:...` for full commit history (`experiment_commit_analysis.py:74`) — a real tension with the shallow-clone docs above, not resolved in this pack.
11. The same reference script never passes `--no-merges` or any merge-filtering flag (confirmed by exhaustive grep of the file), so merge commits are included in the paper's shipped commit counts and churn totals.
12. The same reference script formats commit dates with `%ad` (`experiment_commit_analysis.py:74`), yet the shipped sample `data/sample/RQ2_commits_with_core.csv` shows strict-ISO-8601-with-offset dates (e.g. `2025-06-01T15:20:36-04:00`, row 2) — inconsistent with `%ad`'s documented variable format, and not resolved in this pack.
13. Literal Git error text, captured by running the commands directly this session: `fatal: not a git repository (or any of the parent directories): .git`; `fatal: repository '<url>' not found`; `fatal: destination path '<dir>' already exists and is not an empty directory.`; `fatal: your current branch 'main' does not have any commits yet`; `fatal: empty ident name (for <>) not allowed`.
14. `pwd` "prints the name of the current directory." Source: `https://www.gnu.org/software/coreutils/manual/html_node/pwd-invocation.html`.
15. `ls` "lists information about files (of any type, including directories)." Source: `https://www.gnu.org/software/coreutils/manual/html_node/ls-invocation.html`.
16. A leading `!` in a Jupyter/IPython cell passes the rest of the line "verbatim... to the underlying operating system." Source: `https://ipython.readthedocs.io/en/stable/interactive/reference.html`.
17. A notebook's working directory is "the directory where the notebook server was started," fixed at server-start time. Source: `https://docs.jupyter.org/en/latest/running.html`.
