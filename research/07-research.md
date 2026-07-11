# Research Pack 07 — From Log to Table

For `07-from-log-to-table.ipynb`. Parsing raw `git log` output into a pandas DataFrame (hash, author, email, date, message, insertions, deletions, churn), bot handling, and identity resolution — ending with a one-click `scripts/extract_commits.py` that should be checkable against `data/sample/RQ2_commits_with_core.csv`.

## How this pack was built

Three sources, cross-checked against each other, plus one correction worth stating plainly:

1. Official documentation (`git-scm.com`, `docs.github.com`) and real, verifiable academic papers, researched by two background agents and independently spot-checked by me this session (arXiv, Crossref, Semantic Scholar, DBLP, publisher pages).
2. The project's own files on the T7 drive, read directly: `/Volumes/T7/OSS4SG ICSE New Experements/paper.txt` (the paper being replicated), `/Volumes/T7/OSS4SG ICSE New Experements/Experiment 4/scripts/merge_identities.py` and `build_email_baseline.py` (the paper's actual identity-resolution code), and the two shipped commit tables in this repo, `data/sample/RQ2_commits_with_core.csv` and `data/sample/commits_with_churn.csv`.
3. **A correction, stated rather than smoothed over:** partway through this pack, a message purporting to relay a sub-agent's bot-detection findings supplied a specific number for `commits_with_churn.csv` — "a naive case-insensitive `bot` substring match hits 448 of 44,286 rows." That message did not go through this session's normal agent-notification channel, and the 448-row figure is not something any of this pack's web-research agents had the means to produce (it requires local file access none of them had). I recomputed it myself directly against the actual file rather than take it on trust. The real count is different — reported below, in §2, with the discrepancy noted rather than silently corrected. Everything else that message asserted was checked independently before use; where it couldn't be confirmed, it is marked unconfirmed rather than included as fact (§2, BotHunter).

---

## 1. Parsing `git log` into a DataFrame — the robust recipe

Building on the `-z`/`%x00` mechanics documented in Pack 06 §5 (`git-scm.com/docs/git-log`, `git-scm.com/docs/pretty-formats`, both HTTP 200 there), and matching the two-call, merge-on-hash *structure* that the paper's own reference script uses (`/Volumes/T7/Toturials/Replication pkg/RQ 2/experiment_commit_analysis.py:74-97`, `:172-224` — two separate `git log` calls, joined afterward with `pd.merge(df_commits, df_stats, on="commit", how="left")` at line 205) — but replacing that script's fragile hand-rolled Perl/JSON parser with the documented NUL-separator approach. **The code below is constructed for this pack, not quoted from any docs page**; it is grounded in the documented behaviors cited, but should be tested against a real repo (e.g., by checking `len(records) == int(subprocess.run(["git","rev-list","--count","HEAD"], ...).stdout)`) before being trusted.

**Call 1 — one record per commit, five NUL-separated fields:**

```python
import subprocess

FIELDS = 5  # hash, author name, author email, ISO date, subject

raw = subprocess.run(
    ["git", "-C", repo_path, "log", "-z",
     "--pretty=format:%H%x00%an%x00%ae%x00%aI%x00%s"],
    capture_output=True, text=True, check=True,
).stdout

tokens = raw.split("\x00")
assert len(tokens) % FIELDS == 0, "field count didn't divide evenly — investigate before trusting this"
records = [tokens[i:i + FIELDS] for i in range(0, len(tokens), FIELDS)]
```

`-z` (per Pack 06 §5) replaces the newline that would otherwise separate one commit's formatted output from the next with a NUL byte; `%x00` inside the format string inserts a NUL between the five fields of a single commit. Both delimiters are the same byte, which is exactly why the fixed-field-count chunking works: a commit message can legally contain a newline, a comma, or a quote, but not a raw NUL (Git commit text is UTF-8), so nothing inside `%s` can be mistaken for a field boundary.

**Call 2 — per-file `--numstat`, keyed by commit hash:**

```python
from collections import defaultdict

raw_stats = subprocess.run(
    ["git", "-C", repo_path, "log", "-z", "--numstat",
     "--pretty=format:%x00%H"],
    capture_output=True, text=True, check=True,
).stdout

insertions, deletions = defaultdict(int), defaultdict(int)
for chunk in raw_stats.split("\x00"):
    lines = chunk.splitlines()
    if not lines:
        continue
    commit_hash, *file_lines = lines
    for line in file_lines:
        if not line.strip():
            continue
        added, removed, _path = line.split("\t", 2)
        if added != "-":              # binary file — Pack 06 §3
            insertions[commit_hash] += int(added)
            deletions[commit_hash] += int(removed)
```

The `added != "-"` check exists because of the documented binary-file behavior quoted in Pack 06 §3: `--numstat` "outputs two `-` instead of saying `0` `0`" for binary files, and `int("-")` raises `ValueError` — a naive parser that skips this check will crash the first time it meets a binary file, which real repositories always contain sooner or later.

**Merge**, mirroring the paper's own join key exactly (`experiment_commit_analysis.py:205`):

```python
import pandas as pd

df_commits = pd.DataFrame(records, columns=["commit", "author", "email", "date", "message"])
df_commits["insertions"] = df_commits["commit"].map(insertions).fillna(0).astype(int)
df_commits["deletions"] = df_commits["commit"].map(deletions).fillna(0).astype(int)
df_commits["churn"] = df_commits["insertions"] + df_commits["deletions"]
```

This lands on the same column shape as the shipped sample, `data/sample/RQ2_commits_with_core.csv` (header: `commit,author,date,message,insertions,deletions,churn,project,category,contributor,commit_length,core_contributor`), which is what makes "verify by re-deriving a slice and comparing" (the notebook's stated end goal, per `GOAL.md`) possible.

---

## 2. Bot detection in MSR research

### The `[bot]` suffix and the `noreply` email format

GitHub's noreply commit-email format, official docs, `https://docs.github.com/en/account-and-profile/reference/email-addresses-reference`, HTTP 200:

> "your `noreply` email address is an ID number and your username in the form of `ID+USERNAME@users.noreply.github.com`" (for accounts created after July 18, 2017)
> For older accounts with privacy enabled: "your `noreply` email address is `USERNAME@users.noreply.github.com`."

This matches the shipped data exactly — `data/sample/RQ2_commits_with_core.csv`, row 12: `dependabot[bot] <49699333+dependabot[bot]@users.noreply.github.com>`.

The `[bot]` username suffix itself is a real, observable GitHub convention (every GitHub App's bot account carries it — `dependabot[bot]`, `github-actions[bot]`, etc.), but I could not find a page where GitHub states it as a *general rule* for all GitHub Apps — I checked the Actions token-authentication docs (`https://docs.github.com/en/actions/security-for-github-actions/security-guides/automatic-token-authentication`, HTTP 200) directly and it never mentions the suffix at all, despite discussing the `github-actions` bot identity elsewhere on the same doc set. The convention is demonstrated (every bot account you'll ever see does carry it) rather than declared as a rule in one citable sentence. Worth teaching as "reliable in practice, not contractually documented" rather than "GitHub promises this."

### Named bot-detection papers

**BoDeGiC** — the most relevant of these for a `git log`-based pipeline, since it classifies from commit messages rather than GitHub API comments. Golzadeh, Decan, Mens, "Evaluating a bot detection model on git commit messages," arXiv:2103.11779, submitted March 2021 — confirmed directly by me via the arXiv abstract page, HTTP 200:

> "In previous work, we proposed a classification model to detect bots in GitHub repositories based on the pull request and issue comments of GitHub accounts. The current study generalises the approach to git contributors based on their commit messages. We train and evaluate the classification model on a large dataset of 6,922 git contributors. The original model based on pull request and issue comments obtained a precision of 0.77 on this dataset. Retraining the classification model on git commit messages increased the precision to 0.80. As a proof-of-concept, we implemented this model in BoDeGiC, an open source command-line tool to detect bots in git repositories."

Note on venue: this paper has been referred to elsewhere as a BENEVOL 2020 workshop paper; I checked the arXiv page directly for a journal-reference field and found none — "Comments: 4 pages, 1 pages of references," no venue listed. Cite it as the arXiv preprint (`arXiv:2103.11779`) unless the BENEVOL venue is confirmed separately.

**BoDeGHa / the JSS 2021 ground-truth paper** — the earlier, API-comment-based tool BoDeGiC generalizes from. Golzadeh, Decan, Legay, Mens, "A ground-truth dataset and classification model for detecting bots in GitHub issue and PR comments," *Journal of Systems and Software*, Volume 175, article 110911, 2021, DOI `10.1016/j.jss.2021.110911` — volume and article number confirmed directly by me via Crossref's API. Abstract, via arXiv preprint 2010.03303, HTTP 200:

> "This paper proposes a ground-truth dataset, based on a manual analysis with high interrater agreement, of pull request and issue comments in 5,000 distinct Github accounts of which 527 have been identified as bots. Using this dataset we propose an automated classification model to detect bots, taking as main features the number of empty and non-empty comments of each account, the number of comment patterns, and the inequality between comments within comment patterns. We obtained a very high weighted average precision, recall and F1-score of 0.98 on a test set containing 40% of the data."

**BIMAN** — a real, independently-confirmed paper. Dey, Mousavi, Ponce, Fry, Vasilescu, Filippova, Mockus, "Detecting and Characterizing Bots that Commit Code," MSR 2020, arXiv:2003.03172 — confirmed directly by me via the arXiv abstract page, HTTP 200:

> "We propose BIMAN, a systematic approach to detect bots using author names, commit messages, files modified by the commit, and projects associated with the [c]ommits. For our test data, the value for AUC-ROC was 0.9. ... We have compiled a shareable dataset containing detailed information about 461 bots we found (all of whom have more than 1000 commits) and 13,762,430 commits they created."

BIMAN is the closest match to this notebook's exact situation among the confirmed papers — it detects bots from git-level signals (author name, commit message, files touched, project) rather than GitHub-API-only signals, the same information a `git log`-based pipeline like this one's actually has on hand.

**BotHunter — unconfirmed, flagged explicitly.** A tool by this name, attributed to an author "Abdellatif," MSR 2022, using a Random Forest over 19 features with F1 92.4%, was suggested to me during this research. I could not independently confirm it exists: a DBLP author search returned "no matches" (with the publication-search endpoint itself returning intermittent 503s, so this is inconclusive rather than definitive), a Semantic Scholar API query was rate-limited (HTTP 429), and this session's web-search budget was exhausted before a general search could be run. `[author: BotHunter needs a working search pass before it goes in the notebook as a citation — I have no confirmed bibliographic record for it.]`

### Practical heuristics, with sources

- **Username/name suffix** — `[bot]` (demonstrated convention, not a documented general rule; see above).
- **Email domain** — `users.noreply.github.com`, specifically the `ID+USERNAME@` form (confirmed GitHub docs, above). Caveat, found directly in this repo's own data rather than in a paper: a `noreply.github.com` email is **not proof of a bot**. `data/sample/RQ2_commits_with_core.csv` row 7 shows a plainly human contributor, `Enemuo1 <156449213+Enemuo1@users.noreply.github.com>`, using the same address format — GitHub assigns it to any user who enables "keep my email address private," which is unrelated to being a bot.
- **Commit-message patterns** — visible directly in the shipped data: every one of the 1,244 `dependabot[bot]`/`dependabot-preview[bot]` commits in `RQ2_commits_with_core.csv` follows the pattern `chore(deps): bump <package> from <old> to <new>` (e.g. `"chore(deps): bump tj-actions/changed-files from 46.0.4 to 46.0.5 (#11862)"`), the well-known Dependabot template. BIMAN (above) lists "commit messages" as one of its four core detection signals.
- **Commit-rate/frequency outliers** — BIMAN's dataset selection criterion itself is a frequency outlier: "all of whom have more than 1000 commits" — the paper's own ground truth was partly built around unusually high commit volume as a bot signal.

### A real, quantified instance of exactly why this matters — verified directly against the shipped data

`data/sample/RQ2_commits_with_core.csv` (19,467 commit rows): **1,244 rows (6.39%) have `[bot]` in the author field** — all `dependabot[bot]` or `dependabot-preview[bot]`, spread across two of the sample's ten projects, `OpenRefine` and `free-programming-books`. Every single one of those 1,244 rows carries `core_contributor=True` in the shipped file. Nothing upstream of that column filtered bots out before core-contributor status was computed by raw commit count — a bot's automated commit volume is exactly the kind of thing that pushes it into a "core contributor" bracket defined purely by commit share, which is the concrete reason a mining pipeline needs a bot-detection step before computing anything like the paper's core/casual split.

**On `data/sample/commits_with_churn.csv`** (44,286 rows — this total matches what was relayed to me): a naive case-insensitive substring match for `"bot"` in the `contributor` column, computed directly by me against the real file this session, hits **563 rows**, not the 448 I was initially told — across **8 distinct contributor strings**: `Acrobot`, `botraunak`, `greenkeeperio-bot`, `greenrobot`, `greenrobot-team`, `renovate-bot`, `shawnbot`, `slowbot`. This is still the notebook's exercise, just with the corrected count: `renovate-bot` and `greenkeeperio-bot` are well-known real automated dependency-update services (Renovate and Greenkeeper), while `greenrobot` (a well-known open-source Android/Java org, e.g. `greenrobot/EventBus`) and `shawnbot` (a real individual developer's GitHub handle) merely contain the substring — a naive `"bot" in name.lower()` filter cannot tell the difference, and `Acrobot`, `botraunak`, `greenrobot-team`, and `slowbot` are further names worth having the learner inspect by hand rather than take my classification of them on faith.

---

## 3. Identity resolution / developer aliasing

### Zhu and Wei 2019, MSR — the method the replicated paper says it follows

Bibliographic details confirmed exactly (I fetched the abstract directly, matching the given citation field-for-field): Jiaxin Zhu, Jun Wei, "An Empirical Study of Multiple Names and Email Addresses in OSS Version Control Repositories," *2019 IEEE/ACM 16th International Conference on Mining Software Repositories (MSR)*, IEEE, 409–420. Abstract, quoted verbatim:

> "We sample 450 Git repositories from GitHub to study the multiple names and email addresses of developers. We conduct a conservative estimation of its prevalence and impact on related measurements. We merge the multiple names and email addresses of a developer through a method of high precision. With the merged identities, we obtain a number of interesting findings, e.g., about 6% of the developers used multiple names or email addresses in more than 60% of the repositories, and they contributed about half of all the commits."

The abstract itself does not spell out the merging algorithm beyond "a method of high precision" — the full paper text is paywalled (IEEE Xplore, ACM DL both returned auth-wall responses this session). `[author: if the notebook needs to describe Zhu & Wei's exact merge rule rather than cite the outcome, the full paper is needed.]`

### Amreen et al. 2020, ALFAA — the machine-learning alternative

Bibliographic details confirmed via DBLP and the DOI (`10.1007/s10664-019-09786-7`, Springer, *Empirical Software Engineering* 25(2), 1136–1167), matching the given citation. Method, from the arXiv preprint (`arXiv:1901.03363`): ALFAA examines "over 1 billion Git commits containing approximately 23 million author identities," and matches identities using three behavioral "fingerprints" — "time-zone frequencies, the set of files modified, and a vector embedding of the commit messages" — trained against a manually validated, active-learning-built ground truth on OpenStack developers.

### What the replicated paper itself says it did

`paper.txt` (OCR-garbled in places from PDF-column extraction; quoted as it actually reads, not silently reordered) describes testing all three approaches:

> "we evaluate three established identity resolution methods. First, we apply email-based matching, which merges contributors sharing identical emails. Second, we use username and email normalization ... following Zhu and Wei [60] which creates identifier combining normalized emails and usernames. Third, we [use] a machine learning approach following Amreen et al. [5], which measures pair similarity using usernames, emails, and commit ... [commit timestamps, patterns, file modifications, and activity] ... three methods achieve statistically comparable performance in our dataset (Kruskal-Wallis test [48], p = 0.94), re[du]cing duplicate instances by ... 9-11%. We adopt the [normalization approach] because it correctly identifies both institutional and personal email domains, and maintains deterministic and interpretable behavior." (`paper.txt:304-319`)

And again in the threats-to-validity section, more legibly:

> "A frequent limitation in mining OSS repositories is that developers may appear under several different identities. To mitigate this, we experiment with different methods and employ email-based matching and username, and email normalization [60]." (`paper.txt:1053-1056`)

The teaching point for the notebook: the paper didn't pick the fanciest method (Amreen et al.'s machine-learning approach) — the three methods were statistically indistinguishable on this dataset (p = 0.94), so the paper chose the simplest deterministic one, explicitly for interpretability, not accuracy.

### What the paper's code actually does — real implementation, read directly

`/Volumes/T7/OSS4SG ICSE New Experements/Experiment 4/scripts/merge_identities.py` is the real script implementing the Zhu-and-Wei-style normalization the paper adopted. Its normalization functions, read directly (lines 21–31):

```python
def normalize_email(email: str) -> str:
    if not isinstance(email, str):
        return ''
    e = email.strip().lower()
    return e if '@' in e else ''

def normalize_name(name: str) -> str:
    if not isinstance(name, str):
        return ''
    return name.strip().lower()
```

That's the entire normalization: strip whitespace, lowercase. **No dot-stripping and no `+tag` stripping** — the common "textbook" Gmail-style rule (`first.last+work@gmail.com` → `firstlast@gmail.com`) is not what this codebase does. Matching proceeds via a three-step union-find (lines 85–140 of the same file): (1) union rows sharing an identical normalized email; (2) union rows sharing an "eligible" name — normalized, no underscore, at least two space-separated tokens — but *only* when some email in the group has a local-part containing all of that name's tokens (`email_local_contains_all_name_tokens`, lines 96–105); (3) iterate step 1 again on the merged groups until no further unions happen. A separate script, `build_email_baseline.py`, implements the plainer "method 1" (pure email-based matching, paper.txt's first method) using the identical `normalize_email` function.

### Practical normalization rules — the generic textbook version, for contrast

Common rules described in MSR practice generally (not confirmed as this paper's own rules, since they aren't — see above): lowercase both name and email; strip `.` from the local part of `@gmail.com` addresses specifically (Gmail treats `first.last@gmail.com` and `firstlast@gmail.com` as the same inbox); strip a `+tag` suffix (`user+github@gmail.com` → `user@gmail.com`); when emails differ but the display name matches exactly (or normalizes to the same tokens), treat as a candidate match requiring a second signal before merging. The real code in this repository implements a stricter, narrower version of the last of these (name-token-in-email-local-part, not name-alone) and does not implement the Gmail-specific dot/plus rules at all — worth having the learner discover by testing the function against a `first.last+tag@gmail.com` example and watching it come out unnormalized.

---

## 4. Churn as a metric

### Definition, and the paper's own formula

`paper.txt:620-633`, quoted directly:

> "we measure core contributor engagements by analyzing both commit activity and code churn (sum of insertions and deletions)[36, 38]. Although commit additions and deletions are highly correlated, both are necessary to calculate code churn, which captures the complete scope of development effort."
>
> "Core Development Ratio(i) = Core churn(i) / (Core churn(i) + Casual churn(i)), where Core churn(i) and casual churn(i) represent the total code churn (lines added and deleted) from core and casual contributors, respectively, within a given project i."

References `[36, 38]` are Noei et al. 2023 and Olsson et al. 2017 respectively (`paper.txt:1207-1216`, confirmed above and below).

### Olsson, Ericsson, Wingkvist 2017 — the more central definitional source

Bibliographic match confirmed exactly. Definition, quoted from the paper's own Background section (full text read from the open-access DiVA postprint):

> "Hall and Munson introduce the concept of code churn and code delta to understand the evolution of software metrics [13]. They define code churn as the amount of change of a metric (for example the amount of source code lines added, modified, or deleted) and code delta as the difference of a metric between two revisions of a system... Using Lines of Code (LoC) as the metric for code churn (as we will do for the remainder of this paper)..."

That reference `[13]` is Hall, G.A. & Munson, J.C., "Software evolution: code delta and code churn," *Journal of Systems and Software* 54(2), 111–118, 2000 — a real, Crossref-confirmed paper (DOI `10.1016/s0164-1212(00)00031-5`), and the actual origin of the insertions/deletions framing that Olsson et al. — and, through them, this pack's replicated paper — use. Finding, quoted from the same source:

> "...we measure the code churn and code ownership before and after the refactoring and find that large files with violations had a significantly higher code churn than large files without violations before the refactoring. After the refactoring, the files that had violations show a more normal code churn... We conclude that files that contain violations detectable by SACC methods are connected to higher than normal code churn."

### Noei, Li, Georgiou, Zou 2023 — cited for churn, but not primarily about churn

Bibliographic match confirmed exactly (Crossref DOI `10.1109/tse.2023.3326775`). The paper's own subject, per its abstract, is refactoring rhythms and tactics across 196 Apache projects, not churn — the abstract itself never mentions churn. It does, however, define and use churn operationally as a normalizer: a source pulling from the paper's methodology quotes it as "the total code churn (i.e., all lines of code added or deleted in a commit)," used as the denominator of a "Daily/Weekly Refactoring Density" metric. I attempted to re-verify that exact sentence myself against the paper's full text directly and the PDF's text layer did not extract cleanly for me to re-confirm word-for-word — so treat that specific quoted sentence as sourced once, not twice, though the paper's confirmed bibliographic details and general "uses churn as a supporting metric, not its main subject" characterization stand. **The honest reading for the notebook:** citing Noei et al. 2023 for the churn *definition* is defensible (they do state and use that definition) but indirect — Olsson et al. 2017, and behind it Hall & Munson 2000, are the more central sources for the definition itself.

### Nagappan & Ball 2005 — the classic churn/defect-prediction paper

Bibliographic match confirmed (DBLP, Crossref DOI `10.1145/1062455.1062514`): Nagappan, Ball, "Use of relative code churn measures to predict system defect density," ICSE 2005, 284–292. This paper's contribution is *relative* churn (churn normalized by component size and time), shown to predict defect density at up to 89.0% accuracy on a Windows Server 2003 case study — full text is paywalled and I could not retrieve a verbatim raw-churn-definition sentence from it directly; flagged rather than guessed at.

### Caveats — checked against real sources, two confirmed and two explicitly not

**Whitespace/formatting changes inflating line-change counts — confirmed real, directly relevant source.** Kim, Zimmermann, Pan, Whitehead, "Automatic Identification of Bug-Introducing Changes," ASE 2006, DOI `10.1109/ASE.2006.23` (Crossref-confirmed). The paper's own full text discusses "cosmetic" and "formatting" changes (e.g. moving a bracket) as a real confound for diff-based change-tracking, motivating an annotation-graph approach that explicitly excludes whitespace/comment/formatting-only edits.

**File moves/renames misattributed as delete+add pairs — confirmed real, directly relevant source.** Godfrey & Zou, "Using Origin Analysis to Detect Merging and Splitting of Source Code Entities," *IEEE Transactions on Software Engineering* 31(2), 166–181, 2005, DOI `10.1109/TSE.2005.28` (Crossref-confirmed) — the classic "origin analysis" paper on detecting when a naive diff would otherwise record a rename as an unrelated full deletion plus full addition.

**Generated/auto-generated files inflating churn — not confirmed.** No real, citable MSR paper framing this specifically as a churn-measurement caveat was found in the time available (a natural-seeming candidate, Kalliamvakou et al.'s "The Promises and Perils of Mining GitHub," was checked directly and does not discuss this). `[author: needs a real source before this caveat is stated as backed by literature; it may still be worth including as an intuitive, unsourced caveat.]`

**Vendored/third-party dependency code inflating churn — not confirmed**, same situation. `[author: same flag.]`

---

## 5. Beginner misconceptions

1. **"If two commits have different email addresses, they're definitely different developers."** No — per Zhu & Wei's own finding, "about 6% of the developers used multiple names or email addresses in more than 60% of the repositories, and they contributed about half of all the commits" (§3).
2. **"The paper used machine-learning identity resolution because it's the most accurate."** No — per `paper.txt` (§3), all three tested methods (email matching, username/email normalization, Amreen et al.'s ML approach) were statistically indistinguishable (Kruskal-Wallis p = 0.94); the paper picked the simplest deterministic one for interpretability, not because it scored highest.
3. **"Normalizing an email means stripping dots and `+tags`, like Gmail does internally."** No — per the paper's own code (`merge_identities.py`, §3), normalization is `.strip().lower()` and nothing else; the Gmail-specific dot/plus rules are not implemented.
4. **"Churn is just the number of lines added."** No — per `paper.txt` (§4) and Olsson et al. 2017, churn is insertions *and* deletions together, and the paper's text explicitly says both are "necessary... to capture the complete scope of development effort," even though additions and deletions are highly correlated.
5. **"A file rename shows up in `git log --numstat` as a small, honest change."** No — per Godfrey & Zou's origin-analysis work (§4), a naive diff-based approach can record a rename as a full deletion plus a full addition, inflating churn for a change that added no new logic.
6. **"Whitespace-only reformatting doesn't affect churn numbers."** No — per Kim et al. 2006 (§4), cosmetic/formatting-only changes are a documented confound for diff-based line-change tracking.
7. **"The paper's dataset-filtering step (Table 1) removed bot accounts."** No — `paper.txt`'s five filtering criteria (`paper.txt:207-256`: contributor count, commit count, closed PRs, inactivity, lifespan) contain no bot-removal step. The only sentence in the entire 1,285-line paper mentioning bot accounts is one line about excluding them when computing an email-domain corporate-participation statistic (`paper.txt:969-979`) — not a general filtering step.
8. **"A `users.noreply.github.com` email address means the commit is from a bot."** No — per §2, that address format is assigned to any human who enables GitHub's "keep my email private" setting; `RQ2_commits_with_core.csv` row 7 shows a plainly human contributor using the exact same address format as `dependabot[bot]` does in row 12.
9. **"A `[bot]`-suffixed account is rare — most repos won't have one."** No — in this repo's own shipped sample, 6.39% of all 19,467 commits (1,244 of them) are from `dependabot[bot]`/`dependabot-preview[bot]`, and every one of those commits is currently flagged `core_contributor=True` in the shipped file (§2) — a bot can dominate a project's raw commit-count ranking.
10. **"A naive `if 'bot' in name.lower()` filter is a safe way to remove bots."** No — directly verified against `commits_with_churn.csv` (§2): that filter also catches `greenrobot` (a real open-source org) and `shawnbot` (a real individual developer's handle), alongside genuine bots like `renovate-bot` and `greenkeeperio-bot`.

---

## Facts this notebook may assert

1. GitHub's noreply commit-email format for accounts created after July 18, 2017 is `ID+USERNAME@users.noreply.github.com`. Source: `https://docs.github.com/en/account-and-profile/reference/email-addresses-reference`.
2. BoDeGiC (Golzadeh, Decan, Mens) retrains a bot-classification model on git commit messages, reaching 0.80 precision on 6,922 git contributors (vs. 0.77 for the original PR/issue-comment model). Source: arXiv:2103.11779.
3. The JSS 2021 ground-truth bot-detection paper (Golzadeh, Decan, Legay, Mens) built a manually labeled dataset of 527 bots among 5,000 GitHub accounts and reached a weighted average precision/recall/F1 of 0.98. Source: *Journal of Systems and Software* 175, article 110911, DOI `10.1016/j.jss.2021.110911`.
4. BIMAN (Dey et al., MSR 2020) detects bots from author names, commit messages, modified files, and project association, reaching AUC-ROC 0.9 on a dataset of 461 bots and 13,762,430 commits. Source: arXiv:2003.03172.
5. In `data/sample/RQ2_commits_with_core.csv`, 1,244 of 19,467 commits (6.39%) are authored by `dependabot[bot]` or `dependabot-preview[bot]`, across the `OpenRefine` and `free-programming-books` projects, and all 1,244 are flagged `core_contributor=True`. Verified directly against the file this session.
6. In `data/sample/commits_with_churn.csv` (44,286 rows), a case-insensitive `"bot"` substring match against the `contributor` column hits 563 rows across 8 distinct contributor strings: `Acrobot`, `botraunak`, `greenkeeperio-bot`, `greenrobot`, `greenrobot-team`, `renovate-bot`, `shawnbot`, `slowbot`. Verified directly against the file this session (correcting a lower figure, 448, that had been relayed to me without a traceable source).
7. Zhu and Wei (MSR 2019) found that about 6% of developers in their 450-repository sample used multiple names or email addresses in more than 60% of repositories, and that group contributed about half of all commits. Source: the paper's abstract, confirmed directly.
8. ALFAA (Amreen et al. 2020, *Empirical Software Engineering* 25(2)) matches developer identities using three fingerprints — time-zone frequency, files modified, and a commit-message embedding — validated on an OpenStack ground truth built via active learning. Source: DOI `10.1007/s10664-019-09786-7`; method details from arXiv:1901.03363.
9. The replicated paper tested three identity-resolution methods (email matching, username/email normalization following Zhu & Wei, and a machine-learning approach following Amreen et al.) and found them statistically indistinguishable (Kruskal-Wallis, p = 0.94), adopting the normalization approach for its deterministic, interpretable behavior. Source: `paper.txt:304-319`, `paper.txt:1053-1056`.
10. The replicated paper's own identity-normalization code (`merge_identities.py`) normalizes names and emails by stripping whitespace and lowercasing only — no Gmail-style dot or `+tag` stripping. Verified by reading the script directly, `/Volumes/T7/OSS4SG ICSE New Experements/Experiment 4/scripts/merge_identities.py:21-31`.
11. Code churn, per Hall & Munson (2000) as relayed through Olsson et al. (2017), is "the amount of change of a metric (for example the amount of source code lines added, modified, or deleted)"; Olsson et al. found architectural-violation-containing files had significantly higher pre-refactoring churn than clean files. Source: DiVA postprint of Olsson, Ericsson, Wingkvist 2017.
12. The replicated paper defines code churn as "sum of insertions and deletions" and defines Core Development Ratio as core churn divided by (core churn + casual churn). Source: `paper.txt:620-633`.
13. Whitespace/formatting-only changes and file renames are both documented confounds for diff-based line-change counting. Sources: Kim et al., ASE 2006, DOI `10.1109/ASE.2006.23` (formatting); Godfrey & Zou, IEEE TSE 2005, DOI `10.1109/TSE.2005.28` (renames).
14. The replicated paper's Table 1 dataset-filtering criteria (contributor count, commit count, closed PR count, inactivity, lifespan) do not include a bot-removal step; the paper's only mention of bot accounts is in an unrelated email-domain statistic. Source: `paper.txt:207-256` and `paper.txt:969-979`.
15. A tool called "BotHunter" attributed to an author "Abdellatif" (MSR 2022) could not be independently confirmed this session (DBLP: no author match, with intermittent service errors; Semantic Scholar: rate-limited; general web search: budget exhausted) and should not be cited without further verification.
