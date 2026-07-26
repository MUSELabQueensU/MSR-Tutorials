#%% md
# 07. From log to table

In `data/sample/RQ2_commits_with_core.csv`, a table shipped by the study's own pipeline, 1,244
of 19,467 commits come from `dependabot[bot]` or `dependabot-preview[bot]`, and every one of
those 1,244 rows is flagged `core_contributor=True`. A dependency updater sits inside the
paper's core contributor population, and no step upstream of that column removed it.

A parsed log is not a dataset. It still holds automated accounts, the same person under three
names, and a churn column that counts changes no contributor wrote. This notebook builds the
filter that would have caught dependabot, measures how often that filter errs in each
direction, and identifies a bot the series' own script still misses.

#%% code
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, "..")

import pandas as pd
import matplotlib.pyplot as plt

from tutorial.style import OSS4SG, OSS, apply_style, label_bars, finish, savefig
from tutorial.checks import check, close_to, has_columns

apply_style()
print("imports fine")

#%% md
## The table this series works from

`data/sample/commits_with_churn.csv` is the widest commit table shipped here: one row per
commit, with insertions and deletions read off `--numstat` and the study's own `is_core` flag
already computed. Notebooks 09 and 10 build on it.

Expect 44,286 rows and 14 columns.

#%% code
churn_df = pd.read_csv("../data/sample/commits_with_churn.csv")

print(churn_df.shape)
print(f"{churn_df.project.nunique()} projects, {churn_df.contributor.nunique():,} contributors")
has_columns(
    churn_df, ["project", "contributor", "insertions", "deletions", "churn", "is_core"],
    "This notebook needs all six of those columns. If one is missing you are reading a "
    "different file: RQ2_commits_with_core.csv has a similar shape but names its author "
    "column 'author' and carries 'core_contributor' rather than 'is_core'.",
)

#%% md
Twenty one projects and 1,635 contributors. The selection procedure rules out generalising from
that corpus.

This series drew the sample to fill all four cells of ecosystem crossed with stability, six
projects per cell across the 500-to-6,000 commit range. Three cells reached six; conventional
OSS crossed with stable holds three. The design is 24, the file is 21, and the shortfall sits in
one corner. Two further exclusions were applied, and both bias what remains.

The first dropped any project whose share of commits from core contributors sat at or below 0.05
or at or above 0.99, which removes the degenerate cases: a project with no qualifying core, and
a project written by a single person.

The second dropped `scratchfoundation_scratch-blocks`, which appears in the master commit file
under both ecosystem labels at once, 1,969 commits marked conventional OSS and 1,968 marked
OSS4SG. It is the only project in the master file affected, it is recorded in `BUILD_LOG.md` as
X27, and this series excluded it rather than assign it a label.

The cell below shows what the first exclusion leaves. Expect a minimum of 0.4766 and a maximum
of 0.7992.

#%% code
core_share = churn_df.groupby("project")["is_core"].mean().sort_values()

print(f"lowest  {core_share.min():.4f}  {core_share.index[0]}")
print(f"highest {core_share.max():.4f}  {core_share.index[-1]}")
print(f"\n{(core_share <= 0.05).sum()} projects at or below 0.05, "
      f"{(core_share >= 0.99).sum()} at or above 0.99")

#%% md
The lowest core share in this file is 0.4766, nine and a half times the 0.05 threshold that did
the excluding. The whole lower half of the range, every project where the core is thin or
absent, was filtered out before the file was written. A statement such as "projects in this
corpus draw three quarters of their commits from core contributors" is true of the file and says
nothing about open source, because the file was selected on close to that quantity. Use this
sample to learn the mechanics and to check code against a known answer, not to support a claim
about a population.

## Predict before you run: how many contributors are bots

An automated account commits like a person and counts like a person. Dependabot opens a pull
request when a dependency has a new version, and a merged request lands in the log with an
author name, an email, and a churn figure, indistinguishable in structure from a human commit.

State two expected numbers before running the next cell: of the 1,635 contributors in this file,
how many carry the word "bot" in their name, and how many of those are bots.

#%% code
naive_hit = churn_df.contributor.str.contains("bot", case=False, na=False)
flagged_names = sorted(churn_df.loc[naive_hit, "contributor"].unique())

print(f"{naive_hit.sum()} of {len(churn_df):,} rows, {len(flagged_names)} distinct names")
print(churn_df.loc[naive_hit, "contributor"].value_counts().to_string())

#%% md
Eight names, 563 rows. The next cell shows what those eight accounts wrote. Read the
distinct-message count beside the commit count, then read the messages: on this list the two do
not agree.

#%% code
for name in flagged_names:
    rows = churn_df[churn_df.contributor == name]
    first = rows.commit_message.astype(str).str.replace("\n", " ").str.slice(0, 46).iloc[0]
    print(f"{name:<18}{len(rows):>4} commits {rows.commit_message.nunique():>4} distinct  {first}")

#%% md
Two of the eight are automation. All forty of `greenkeeperio-bot`'s messages take the form
`chore(package): update <package> to version <n>  http://greenkeeper.io/`, and `renovate-bot`
opens with `Add renovate.json` and then updates dependency versions. Both are dependency update
services.

The distinct column for the first of those two reads forty commits and forty distinct messages,
a ratio of exactly 1.00, the same score `greenrobot-team` earns for 87 hand-written ones. Every
greenkeeper message names a different package, so no two are byte-identical, and a rule that
counts repeats registers a person. The message-repetition rule introduced later is blind to this
account.

The other six are not automation. `greenrobot` wrote `initial EventBus commit :)` and 387 other
distinct messages. `greenrobot-team` is that project's shared account. `botraunak`, `Acrobot`,
`shawnbot` and `slowbot` are individual developers whose handles contain the three letters in
sequence.

The second error direction leaves no trace in the name. Three accounts in this same file commit
under templates without using the word.

#%% code
for name in ["weblate", "deploy-code-org", "puppetlabs-jenkins"]:
    rows = churn_df[churn_df.contributor == name]
    print(f"{name}  ({len(rows)} commits, {rows.commit_message.nunique()} distinct)")
    for message in rows.commit_message.astype(str).str.replace("\n", " ").str.slice(0, 56).head(2):
        print(f"    {message}")

#%% md
`weblate` posts 62 commits under six distinct messages, and four of those six, covering 41 of
the 62 commits, read `Added translation using Weblate (<language>)`. The other 21 are 20
identical merge messages and one translation progress note. `deploy-code-org` opens 224 of its
227 messages with `Automatically built.`; the remaining three are two merges and one line
reading `content changes (-trevor)`. `puppetlabs-jenkins` alternates two templates,
`(GEM) update beaker version to X` a hundred times and
`(HISTORY) update beaker history for gem release X` sixty seven times, which accounts for all
167 of its commits. None of the three contains the substring the filter looks for.

### Exercise 1

Eleven names, hand-labelled from the messages above: five automated, six human. A filter that
returns a yes or no on each one can be scored as any classifier is: precision penalises flagging
a person, recall penalises missing a bot, and a filter is described only by both.

Compute both for the plain substring rule. Expect a precision of 0.25 and a recall of 0.40.

#%% code
BOTS = ["greenkeeperio-bot", "renovate-bot", "weblate", "deploy-code-org", "puppetlabs-jenkins"]
HUMANS = ["greenrobot", "greenrobot-team", "botraunak", "Acrobot", "shawnbot", "slowbot"]
labelled = {name: True for name in BOTS}
labelled.update({name: False for name in HUMANS})

substring = {name: "bot" in name.lower() for name in labelled}
print(f"{len(labelled)} names labelled, {sum(labelled.values())} of them bots")
print("flagged by the substring rule:", sorted(n for n in substring if substring[n]))

#%% code
tp = sum(substring[n] and labelled[n] for n in labelled)
fp = sum(substring[n] and not labelled[n] for n in labelled)
fn = sum(not substring[n] and labelled[n] for n in labelled)
naive_precision, naive_recall = tp / (tp + fp), tp / (tp + fn)

print(f"caught {tp}, wrongly flagged {fp}, missed {fn}")
close_to(
    naive_precision, 0.25, 0.005,
    "Precision is true positives over everything you flagged: 2 real bots out of 8 names "
    "flagged is 0.25. If you got 0.4 you computed recall instead, which divides the same 2 by "
    "the 5 real bots rather than by the 8 names flagged. If you got 1.0 you divided the 2 by "
    "themselves, scoring the filter only on the names it got right, which cannot fail by "
    "construction: the 6 humans it wrongly flagged belong in precision's denominator and the 3 "
    "bots it missed belong in recall's, and a score that drops either one means nothing.",
)
print(f"recall {naive_recall:.2f}")

#%% md
<details><summary>Solution</summary>

```python
tp = sum(substring[n] and labelled[n] for n in labelled)
fp = sum(substring[n] and not labelled[n] for n in labelled)
fn = sum(not substring[n] and labelled[n] for n in labelled)
precision, recall = tp / (tp + fp), tp / (tp + fn)
```

Three quarters of what the substring rule flags is a person, and it finds two bots in five.
Neither half of that is close to usable.

</details>

Measure the same two errors in commit rows, which is what a table in the paper eventually
counts.

#%% code
sizes = churn_df.contributor.value_counts()
wrongly_removed = sum(sizes[n] for n in labelled if substring[n] and not labelled[n])
wrongly_kept = sum(sizes[n] for n in labelled if not substring[n] and labelled[n])

correctly_removed = sum(sizes[n] for n in labelled if substring[n] and labelled[n])

print(f"human commits deleted by the filter: {wrongly_removed}")
print(f"bot commits it left in the table:    {wrongly_kept}")
print(f"bot commits it correctly removed:    {correctly_removed}")

#%% md
519 commits by six real developers deleted, 456 commits by three real bots kept, and 44 bot
commits correctly removed. The filter did more damage than work.

The deletions are the worse half. `greenrobot` wrote 395 of the 537 commits in
`greenrobot_EventBus` that this file records. Removing them does not shave a percentage point
off a total; it deletes the project's main author, and any downstream core contributor
calculation hands his rank to another developer.

## What the series' own filter does

`scripts/extract_commits.py` carries a five-pattern list, and every pattern in it is anchored to
the start or the end of the name: `\[bot\]$`, `^dependabot`, `^renovate(-bot)?$`, `^greenkeeper`
and `^(travis|circleci|appveyor|semantic-release)`. A `KNOWN_HUMANS` set holding `greenrobot`,
`shawnbot`, `acrobot`, `slowbot` and `robot` is consulted before the patterns are tried and
returns a negative on any name it contains. Run `looks_like_a_bot` over the same eleven names
and expect precision to move to 1.00 while recall stays at 0.40.

#%% code
from scripts.extract_commits import looks_like_a_bot

pattern = {name: looks_like_a_bot(name) for name in labelled}
tp2 = sum(pattern[n] and labelled[n] for n in labelled)
fp2 = sum(pattern[n] and not labelled[n] for n in labelled)
fn2 = sum(not pattern[n] and labelled[n] for n in labelled)
shipped_precision, shipped_recall = tp2 / (tp2 + fp2), tp2 / (tp2 + fn2)

print(f"precision {shipped_precision:.2f}, recall {shipped_recall:.2f}")
print("still missed:", [n for n in labelled if labelled[n] and not pattern[n]])

#%% md
Read that 1.00 as narrowly as it deserves. The false positives are gone because the shipped rule
never tests for the letters `bot` at all. It tests for five vendor names and for a literal
`[bot]` suffix, and none of those strings occurs in `greenrobot`, `greenrobot-team`, `botraunak`,
`Acrobot`, `shawnbot` or `slowbot`, which are the six the substring rule flagged. The anchors are
not what does the work here: stripping every `^` and `$` from all five patterns and rerunning
this cell returns the same counts. Only `greenkeeperio-bot` and `renovate-bot` are flagged, one
pattern each, and the remaining three patterns match nothing on this list.

The `KNOWN_HUMANS` set contributes nothing to that result. Its five members match none of the
five patterns, so the guard that consults it cannot change the return value for any input, on
these eleven names or on any others: a name the patterns would have flagged is never a name the
set contains. Anchoring performs the work that the whitelist appears to be performing, which is
the general case for a lookup table bolted onto a rule that was tightened afterwards.

The circularity sits in the patterns rather than in the set. `^greenkeeper` and
`^renovate(-bot)?$` name the two accounts they are scored against here. The rule was fitted to
this test, and it will not travel to the next corpus.

Recall did not move. `weblate`, `deploy-code-org` and `puppetlabs-jenkins` are still in the
table, because no rule keyed on the name can find an account whose name carries no signal. The
signal is in the messages, which is the observation BIMAN is built on: it
detects bots from author name, commit message, files modified and project together, reaching an
AUC-ROC of 0.9 on a dataset of 461 bots and 13,762,430 commits [4]. BoDeGiC narrows to messages
alone and reports a precision of 0.80 on 6,922 git contributors [5], up from 0.77 for the
earlier model trained on issue and pull request comments [6].

A crude version of that signal is one line of pandas: the ratio of distinct messages to
commits. Expect five accounts under a threshold of 0.2.

#%% code
per_author = churn_df.groupby("contributor").agg(
    commits=("commit_sha", "size"), distinct=("commit_message", "nunique"))
per_author["ratio"] = per_author.distinct / per_author.commits
repetitive = per_author[(per_author.commits >= 20) & (per_author.ratio <= 0.2)]

print(repetitive.sort_values("commits", ascending=False).round(3).to_string())

#%% md
`translatewiki` pushed 689 commits under exactly one message,
`Localisation updates from https://translatewiki.net.` `weblate` appears as well, so the second
rule caught one of the three the first rule missed.

It also caught `siebrand`, `Nikerabbit` and `PerfectCarl`. The first two push localisation
updates under the same generated message as the bot does, because that is what the translation
workflow writes on their behalf.

The two are not equally defensible as false positives. `siebrand` has 95 commits under 10
distinct messages, and the messages that are not the generated one are ordinary prose:
`Use HTTPS for Wikipedia and capitalise page names`, `Update links to documentation`,
`Remove superfluous spaces`. `Nikerabbit` has 64 commits under 2 distinct messages, of which 63
are the generated localisation line and the sixty fourth is a revert of it. Nothing in this file
distinguishes that account from a bot on message evidence alone, so calling it a false positive
is a claim made from outside the data.

Every heuristic here has false positives in its own direction. The choice is between error
shapes rather than between error and no error, and the shape selected belongs in the paper.

## The finding that started this notebook

`RQ2_commits_with_core.csv` covers four projects and carries the study's `core_contributor`
flag. Expect 1,244 rows matching `[bot]`, 6.39 percent of the file, and expect the
`core_contributor` column to be `True` on all of them.

#%% code
rq2 = pd.read_csv("../data/sample/RQ2_commits_with_core.csv")
is_bot_account = rq2.author.str.contains(r"\[bot\]", na=False, regex=True)

print(f"{is_bot_account.sum():,} of {len(rq2):,} rows ({is_bot_account.mean() * 100:.2f}%)")
print("accounts:", sorted(rq2.loc[is_bot_account, "author"].str.split(" <").str[0].unique()))
print("core_contributor:", rq2.loc[is_bot_account, "core_contributor"].value_counts().to_dict())
print("projects:", sorted(rq2.loc[is_bot_account, "project"].unique()))

#%% md
All 1,244, all `True`, across `OpenRefine` and `free-programming-books`.

That is what a commit-share definition of core does when no step filters bots first. The study
labels the top 20 percent of contributors, and those responsible for 80 percent of commits, as
core [1]. Automated volume clears such a bar, so the definition promotes the bot rather than
merely tolerating it.

The word "bot" appears once in the paper's entire text, at `paper.txt:972`, in a Discussion
sentence on excluding known personal email providers and bot accounts when computing a corporate
participation statistic. The five filtering criteria the paper states for its dataset are
contributor count, commit count, closed pull requests, inactivity and lifespan, and none
mentions automated accounts [1]. The paper therefore reports a number a bot contributed to,
without a stated step that would have removed it: a missing description rather than a wrong
result.

A `users.noreply.github.com` address proves nothing on its own. GitHub documents that address,
in the form `ID+USERNAME@users.noreply.github.com` for accounts created after 18 July 2017, as
what any user receives on enabling private email [7], so `dependabot[bot]` and a human
contributor in this same file carry the identical address shape.

## The same person, three times

Bots are one way a contributor count goes wrong. Duplicate identities are the other, and they
push the count in the opposite direction.

`data/sample/little-window-git-log.txt` is the committed transcript of the `chaynHQ/little-window`
history that notebook 06 parsed, so this section runs without a clone on disk. Extract the
author name and email from every record and keep the distinct pairs. Expect 14 pairs.

#%% code
from scripts.extract_commits import RECORD_SEP, FIELD_SEP, FIELDS, normalise_identity

log_text = Path("../data/sample/little-window-git-log.txt").read_text(encoding="utf-8")
heads = [r.strip("\n").partition("\n")[0].split(FIELD_SEP)
         for r in log_text.split(RECORD_SEP) if r.strip()]
pairs = sorted({(h[1], h[2]) for h in heads if len(h) == len(FIELDS)})

for name, email in pairs:
    print(f"  {name:<18} {email}")
print(f"\n{len(pairs)} pairs, {len({n for n, _ in pairs})} names, "
      f"{len({e.lower() for _, e in pairs})} emails")

#%% md
Fourteen pairs, thirteen names, twelve emails. The list contains three different shapes of
duplicate.

`Sophie Hebdidge` and `sophieheb` share `sophie.hebdidge@gmail.com`. `Matt` and `matthewdking`
share `mattdking1@gmail.com`. Those two are reachable: the email is identical, so a rule that
groups on email finds them.

`Natalie` appears twice with two different emails, one a GitHub noreply address and one a
Gmail address. No rule keyed on email reaches that pair.

Group on the lowercased email. Expect 12 groups.

#%% code
by_email = defaultdict(list)
for name, email in pairs:
    by_email[email.strip().lower()].append(name)

print(f"{len(pairs)} pairs collapse to {len(by_email)} email groups")
for email, names in by_email.items():
    if len(names) > 1:
        print(f"  {email:<30} {names}")

#%% md
Twelve, and the two it merged are the two it could see. This is the paper's first method,
merging contributors who share an identical email, and on this repository it is also where the
paper's full pipeline lands: its second step merges only on a display name that has at least
two whitespace-separated tokens and whose tokens all appear in the email local part. `Natalie`
is one token, never eligible, and remains two contributors.

Merging changes the identity of the largest contributor. Count the commits behind each pair.

#%% code
per_pair = {}
for h in heads:
    per_pair[(h[1], h[2])] = per_pair.get((h[1], h[2]), 0) + 1

for name, email in sorted(per_pair, key=per_pair.get, reverse=True)[:5]:
    print(f"  {per_pair[(name, email)]:>3}  {name:<18}{email}")
sophie = [n for (_, email), n in per_pair.items() if email == "sophie.hebdidge@gmail.com"]
print(f"\nSophie's two accounts: {sophie[0]} + {sophie[1]} = {sum(sophie)}")

#%% md
`Sophie Hebdidge` sits third on the raw list with 59 commits, behind `Jamie Coe` at 82. Merging
her two accounts gives 94, which places her first. One normalisation rule reorders the top of
the contributor ranking in a repository with fourteen author rows, and a core contributor
definition that takes the top 20 percent by commits reads that ranking directly.

`Becky <rb50@users.noreply.github.com>` and `rb50 <rebecca-holmes@live.co.uk>` are a third
shape: the display name of one is the email local part of the other. That is suggestive rather
than conclusive, and no email rule reaches it.

### Exercise 2

Assign the number of distinct people the email rule produces to `merged_count`. Fourteen raw
pairs go in.

#%% code
merged_count = len({email.strip().lower() for _, email in pairs})

check(
    merged_count == 12,
    "Twelve. If you got 14 you keyed on the name and email together, which never merges two "
    "different display names and so merges nothing here. Dropping the .lower() will not change "
    "the answer on this repository, which is worth knowing rather than trusting: both shared "
    "addresses are already lowercase, and the one address carrying an uppercase letter, "
    "Johanna-hub@users.noreply.github.com, is unique either way. Keep the .lower(). It is free "
    "and the next repository will need it. If you got 11 you also "
    "unioned on the display name, which does merge Natalie correctly but would merge two "
    "unrelated people who both call themselves Alex.",
)

#%% md
<details><summary>Solution</summary>

```python
merged_count = len({email.strip().lower() for _, email in pairs})
```

Fourteen pairs, twelve groups, and `Natalie` occupies two of those twelve rather than one, so
the rule finds eleven people and calls them twelve. The rule that
would fix her is the rule that would also merge every `Alex` on GitHub, which is why the paper
requires two name tokens and a matching email local part before it merges on a name at all.

</details>

## What the study's normalisation actually is

The paper says it follows Zhu and Wei, who studied 450 repositories and found that about 6
percent of developers used multiple names or email addresses in more than 60 percent of them,
and that this group contributed about half of all commits [2].

The study's own code is thinner than that method. `merge_identities.py:21-31` normalises an
email by `strip()` and `lower()`, returning it unchanged if it contains an `@` and empty
otherwise, and normalises a name by `strip()` and `lower()`. There is no Gmail dot removal and
no `+tag` stripping. `scripts/extract_commits.py` in this series performs both, so the two rules
disagree. The cell below shows where.

#%% code
def study_rule(name, email):
    return f"{name.strip().lower()}|{email.strip().lower()}"

for name, email in [("Lucy King", "Lucy.M.King92@Gmail.com "),
                    ("lucy king", "lucymking92@gmail.com")]:
    print(f"{email!r}")
    print(f"   study rule   {study_rule(name, email)}")
    print(f"   series rule  {normalise_identity(name, email)}")

#%% md
Gmail delivers both of those addresses to one inbox. The series rule produces one key for the
pair and merges them; the study rule produces two keys and does not.

Which is correct depends on a fact about Gmail rather than about software engineering, and the
same rule applied to a non-Gmail domain would be wrong, because dots in a local part are
significant almost everywhere else. `normalise_identity` therefore gates the dot removal on the
domain, running it only for `gmail.com` and `googlemail.com`.

The `+tag` strip beside it is not gated: the function applies `local.split("+")[0]` to every
address, whatever the domain, and confines `local.replace(".", "")` to the Gmail test. Whether
that is defensible depends on how many mail providers treat `+` as an ordinary character in a
local part, a question this notebook does not answer and the function does not ask. Where it is
wrong, two people become one and nothing in the output records it.

## What p = 0.94 does and does not say

The paper evaluated three identity resolution methods: email matching, the username and email
normalisation following Zhu and Wei [2], and a machine learning approach following Amreen et
al., whose ALFAA matches identities by time zone frequency, the set of files modified, and an
embedding of the commit messages [3]. A Kruskal-Wallis test across the three returned p = 0.94,
and duplicate instances fell by 9 to 11 percent, both figures from one paragraph,
`paper.txt:296-317` [1]. The provenance of the 9-to-11 figure differs across the series: this
notebook's own research pack quotes the paragraph but does not carry the percentage forward as a
fact, and notebook 09's pack does, as its fact 9. The paper adopted the normalisation approach.

p = 0.94 means the test found no evidence that the three methods differ. It does not mean the
three are equivalent. A test can fail to detect a difference because there is none, because the
sample was too small, or because the outcome measured was insensitive to the thing that differs,
and p = 0.94 does not distinguish those cases. Reporting it as "the methods are the same"
converts an absence of evidence into a positive finding.

The paper's own stated reason for its choice is not accuracy. It is that the normalisation
approach handles institutional and personal email domains alike and behaves deterministically
and interpretably [1]. Those reasons are checkable and do not depend on the p-value.

Measure the reduction on the four-project table and place it beside the published 9 to 11
percent.

#%% code
split = rq2.author.dropna().str.extract(r"^(.*?)\s*<(.*)>\s*$")
raw_pairs = (split[0] + "|" + split[1]).nunique()
study_keys = (split[0].str.strip().str.lower() + "|" + split[1].str.strip().str.lower()).nunique()
email_keys = split[1].str.strip().str.lower().nunique()

print(f"raw name and email pairs {raw_pairs:,}")
print(f"lowercased pairs         {study_keys:,}   {(1 - study_keys / raw_pairs) * 100:.2f}% fewer")
print(f"email matching alone     {email_keys:,}   {(1 - email_keys / raw_pairs) * 100:.2f}% fewer")

#%% md
0.18 percent and 3.08 percent, against a published 9 to 11 percent.

Do not reconcile those. They measure different things on different data. The published figure
comes from the study's full corpus running its three-step union-find, which alternates email
grouping with a name-token rule and repeats until nothing more merges; this cell runs one pass
of one rule over four projects. The comparison still puts a floor under intuition: single-pass
email matching on a few thousand contributors recovers a third of what the full method reports,
and the remainder of the gap lies in the iteration.

## Churn, and what it counts

Churn is insertions plus deletions. The paper defines it as the sum of the two and builds its
Core Development Ratio from it, core churn over core plus casual churn [1]. The definition
predates the paper: Hall and Munson defined code churn as the amount of change in a metric,
typically lines added, modified or deleted, between revisions of a system [10].

Check the arithmetic on the shipped column before relying on it.

#%% code
recomputed = churn_df.insertions + churn_df.deletions

print("churn equals insertions plus deletions on every row:",
      bool((recomputed == churn_df.churn).all()))
print("rows with a missing churn value:", int(churn_df.churn.isna().sum()))
print(f"total churn across the sample: {churn_df.churn.sum():,.0f} lines")

#%% md
## Predict before you run: the cost of merges

Notebook 06 showed that a merge commit reports no `--numstat` output at all [8], so every merge
in that repository carried a churn of exactly zero. This file keeps its merges.

State two expected values before running the next cell, each to one decimal place: the
percentage of these 44,286 rows that are merge commits, and the percentage of the file's total
churn held in those rows.

This file ships no parent column, so the cell below infers merges from the message,
`str.startswith("Merge ")`. That third heuristic is weaker than the two already taken apart, and
it is used here only because `%P` is not available. It misses any merge whose message was
rewritten and catches any ordinary commit whose subject begins with the word. Read the result as
an estimate.

#%% code
is_merge = churn_df.commit_message.astype(str).str.startswith("Merge ")
merge_churn = churn_df.loc[is_merge, "churn"].sum()

print(f"{is_merge.sum():,} rows ({is_merge.mean() * 100:.1f}%) open with 'Merge '")
print(f"they hold {merge_churn:,.0f} of {churn_df.churn.sum():,.0f} lines "
      f"({merge_churn / churn_df.churn.sum() * 100:.2f}% of all churn)")
print(f"share of those rows with churn exactly zero: "
      f"{(churn_df.loc[is_merge, 'churn'] == 0).mean() * 100:.1f}%")

#%% md
22.7 percent of the rows, 0.02 percent of the churn.

Dropping merges is nearly free when the measurement is churn and expensive when it is commits.
A study that keeps them counts more than ten thousand commits that contributed almost nothing,
and any per-contributor commit count it reports credits whoever pressed the merge button.
`scripts/extract_commits.py` therefore tests the parent count in `%P` rather than the churn
value or the message: 99.8 percent of the rows this cell called merges have zero churn, but so
do 359 rows it did not, and zero churn is not the same question as two parents.

## Two things churn counts that no contributor wrote

Diff-based line counting has documented confounds, and two of them are large enough to measure
on a repository this small.

Formatting-only edits are the first. Kim et al. treat cosmetic and formatting changes as a real
problem for diff-based change tracking, enough to build an annotation graph that excludes them
[11]. Git can ignore whitespace with `-w` [9].

Renames are the second. A naive diff records a moved file as a full deletion plus a full
addition, the misattribution Godfrey and Zou's origin analysis was designed to detect [12]. Git
performs rename detection by default, so `--no-renames` shows what a tool without it would have
counted.

The cell below runs all three over the cached clone, and reports the absence of the clone if
there is none.

### If you see this

```
ValueError: embedded null byte
```

raised from inside `subprocess.run`. The record separator this series uses is two NUL bytes, and
a NUL cannot travel through an argument: the operating system ends every argument at the first
one, so Python refuses before the command is launched. Write `%x00` in the format string and let
git emit the byte. `RECORD_SEP` names a boundary in the output and cannot be put into the command
that produces it. `scripts/extract_commits.py` splits the result on `FIELD_SEP` at a fixed stride
rather than on `RECORD_SEP`, because a commit with an empty field puts two adjacent NULs inside
its own record and a split on the pair would take them for a boundary.

### If you see this

```
ValueError: invalid literal for int() with base 10: '-'
```

`--numstat` prints `-` in both count columns for a binary file, and `int("-")` raises. The
message names the offending string, which distinguishes this case from an empty field, which
raises `invalid literal for int() with base 10: ''`. The fix is the `bits[0] != "-"` guard in
every parser in this series.

#%% code
CLONE = Path("../data/cache/repos/chaynHQ__little-window")

def churn_by_commit(*flags):
    """Churn per commit hash under whichever diff flags you pass."""
    # "%x00%x00" rather than RECORD_SEP itself: a NUL byte cannot travel through argv.
    out = subprocess.run(
        ["git", "-C", str(CLONE), "log", *flags, "--numstat", "--pretty=format:%x00%x00%H"],
        capture_output=True, text=True, errors="replace").stdout
    totals = {}
    for record in out.split(RECORD_SEP):
        lines = record.strip("\n").splitlines()
        if not lines:
            continue
        totals[lines[0]] = sum(int(b[0]) + int(b[1]) for b in
                               (ln.split("\t") for ln in lines[1:])
                               if len(b) == 3 and b[0] != "-")
    return totals

if CLONE.exists():
    base = churn_by_commit()
    ignoring_ws = churn_by_commit("-w")
    no_renames = churn_by_commit("--no-renames")
    for label, d in [("as measured", base), ("ignoring whitespace", ignoring_ws),
                     ("rename detection off", no_renames)]:
        print(f"{label:<22}{sum(d.values()):>8,}")
else:
    print("no clone on disk, and this cell needs one")

#%% md
101,009 lines as measured. 100,959 ignoring whitespace, a difference of 50. 104,105 with rename
detection off, a difference of 3,096, or 3.1 percent of the total on a 497-commit repository.

A difference of 50 in 101,009 suggests nothing happened. The next cell takes the comparison
apart per commit.

#%% code
if CLONE.exists():
    down = {k: base[k] - ignoring_ws[k] for k in base if ignoring_ws[k] < base[k]}
    up = {k: ignoring_ws[k] - base[k] for k in base if ignoring_ws[k] > base[k]}
    moved = len(down) + len(up)
    print(f"-w lowers {len(down)} commits by {sum(down.values()):,} lines in total")
    print(f"-w raises {len(up)} commits by {sum(up.values()):,} lines in total")
    print(f"{moved} of {len(base)} commits move at all ({100 * moved / len(base):.1f}%)")
    biggest = max(base, key=lambda k: no_renames[k] - base[k])
    print(f"largest --no-renames gain: {biggest[:9]} at "
          f"{no_renames[biggest] - base[biggest]:,} lines")

#%% md
Ignoring whitespace lowers the count on 102 of the 497 commits by 2,046 lines in total and
raises it on 3 commits by 1,996 lines, because ignoring whitespace also changes how the diff
algorithm aligns its hunks. The net of 50 is close to a coincidence. Twenty one percent of
commits move, and a per-commit analysis would register all of it while a project total registers
almost none.

The rename figure is one-directional and larger. A single commit, `f5cdc98f6`, whose subject
begins `Move old components out`, gains 2,436 phantom lines when rename detection is switched
off.

## The figure

Two filters, two scores each, on the eleven hand-labelled names. Expect precision to move from
0.25 to 1.00 and recall to sit at 0.40 in both columns.

#%% code
positions = [0, 1]
fig, ax = plt.subplots(figsize=(6.5, 4))
ax.bar([p - 0.2 for p in positions], [naive_precision, shipped_precision],
       width=0.38, color=OSS4SG, label="Precision")
ax.bar([p + 0.2 for p in positions], [naive_recall, shipped_recall],
       width=0.38, color=OSS, label="Recall")
ax.set_xticks(positions)
ax.set_xticklabels(["'bot' substring", "extract_commits pattern list"])
ax.set_ylim(0, 1.15)
label_bars(ax, fmt="{:.2f}")
finish(
    ax,
    title="Two bot filters, illustrative, 11 hand-picked names",
    xlabel="Filter (11 names hand-labelled here: 5 bot, 6 human, not a sample)",
    ylabel="Score (0 to 1)",
    legend=True,
)
_ = savefig(fig, "../figures/07-bot-filter-precision-recall.png")

#%% md
Neither bar is a measurement of how either filter would behave on a new corpus, and the title
states as much.

The precision of 1.00 is circular. The two patterns that fire, `^greenkeeper` and
`^renovate(-bot)?$`, name the two accounts on this page they are scored against, so the rule was
written with knowledge of the answers. The recall is arbitrary in the other direction: it is the
share of bots on a list that ends wherever its author stopped looking, and every bot found
afterwards, `Snyk bot` in Exercise 3 below among them, pushes it down without any change to the
filter.

The chart supports one comparison, between its two columns on identical input: both reach the
same recall, and the right-hand column bought its precision by naming five vendors instead of
testing for three letters that occur inside ordinary handles. That is a description of two
patches, not two methods. Do not quote either number outside this page.

## The whole pipeline in one call

`scripts/extract_commits.py` performs everything above in one pass: clone or reuse a clone, read
the log with the leading record separator, parse per-file counts into churn, flag merges from
`%P`, flag bots, and build an identity key. From a terminal it is one line.

```
python scripts/extract_commits.py chaynHQ/little-window
```

Called with `keep_merges=True, keep_bots=True` it retains everything, which exposes what it
would otherwise have dropped. Expect 497 rows, 150 merges, 12 bot commits and 14 identities.

#%% code
from scripts.extract_commits import extract

if CLONE.exists():
    table = extract(["chaynHQ/little-window"], keep_merges=True, keep_bots=True)
    print(f"\n{len(table)} rows, {table.identity.nunique()} identities, "
          f"{int(table.is_bot.sum())} bot commits, {int(table.is_merge.sum())} merges")
else:
    print("no clone on disk and no network, so the pipeline cannot run here")
    print("the transcript above carries the same 497 commits, and every finding in this")
    print("notebook that needed a table came from commits_with_churn.csv instead")

#%% md
Fourteen identities from thirteen names, because `normalise_identity` builds a composite key
from the name and the email and will not merge `Matt` with `matthewdking`. The study's own
name-and-email rule keys the same way and lands on the same fourteen, so on this repository the
two scripts agree and the Gmail difference shown earlier never fires.

The email rule written in Exercise 2 gives twelve. The disagreement worth naming is not between
the two scripts, which match here, but between keying on name and email together and keying on
email alone: two people apart on a repository with fourteen rows in its author list.

### Exercise 3

The pattern list flags one name here. Identify the account in the same list that carries the
word `bot` and is not flagged, and assign its name to `missed`.

#%% code
names = sorted({name for name, _ in pairs})
flagged = [n for n in names if looks_like_a_bot(n)]
missed = [n for n in names if "bot" in n.lower() and not looks_like_a_bot(n)]

print("flagged:", flagged, "   missed:", missed)
check(
    missed == ["Snyk bot"],
    "Snyk bot, committing as github+bot@snyk.io, is a dependency scanning service and the "
    "pattern list does not catch it: the regex is \\[bot\\]$, which requires literal square "
    "brackets at the end of the name, and 'Snyk bot' has a space instead. If you got an empty "
    "list you filtered on the email rather than the name. If you got two entries you included "
    "dependabot[bot], which is flagged.",
)

#%% md
<details><summary>Solution</summary>

```python
missed = [n for n in names if "bot" in n.lower() and not looks_like_a_bot(n)]
```

Two commits, in the repository this series demonstrates on, from a bot that the series' own
filter does not see. Notebook 06 reported 12 bot commits in this history and that number is
correct for what the filter finds; the true figure is 14.

Left as it stands rather than patched, because a filter that gets amended every time a reader
notices a miss is a filter whose recall nobody can state. The honest fix is the one BIMAN and
BoDeGiC take: a labelled set, a model, and a reported score [4], [5].

</details>

The last cell writes the identity table built here so that notebook 09 can start from it rather
than re-derive it.

#%% code
summary = pd.DataFrame(pairs, columns=["author_name", "author_email"])
summary["email_key"] = summary.author_email.str.strip().str.lower()
summary["is_bot"] = summary.author_name.apply(looks_like_a_bot)

out = Path("../data/derived/07-little-window-identities.csv")
out.parent.mkdir(parents=True, exist_ok=True)
summary.to_csv(out, index=False)
print(f"wrote {out}: {len(summary)} pairs, {summary.email_key.nunique()} email groups")

#%% md
## Where this goes

Four decisions were made in this notebook and every one of them is arguable: which accounts are
bots, which identities are one person, whether merges belong in a commit count, and whether
churn should ignore whitespace. The data supplies a right answer to none of them, so each
requires an answer stated in a methods section, and a reader who cannot find that sentence
cannot check the number that follows from it.

Notebook 08 rebuilds the five filters that took 1,039 candidate repositories down to the 289 the
paper studies. That funnel is a different selection from the 21-project draw described at the
top of this page, and both bias in the same direction, towards large established projects.

Notebook 09 splits contributors into core and casual by ranking them on commit count rather than
churn, and uses the `is_core` flag checked here as the answer key.

## References

[1] M. Ouf, S. Noei, Z. Van Iterson, M. Guizani, and Y. Zou, "An Empirical Analysis of
Community and Coding Patterns in OSS4SG vs. Conventional OSS," in *Proc. 48th Int. Conf.
Software Engineering (ICSE)*, 2026. Replication package:
https://doi.org/10.5281/zenodo.16337983

[2] J. Zhu and J. Wei, "An Empirical Study of Multiple Names and Email Addresses in OSS Version
Control Repositories," in *Proc. 16th Int. Conf. Mining Software Repositories (MSR)*, IEEE,
2019, pp. 409-420.

[3] Amreen et al., "ALFAA: Active Learning Fingerprint based Anti-Aliasing for correcting
developer identity errors in version control systems," *Empirical Software Engineering*, vol.
25, no. 2, pp. 1136-1167, 2020. doi: 10.1007/s10664-019-09786-7

[4] T. Dey, S. Mousavi, E. Ponce, T. Fry, B. Vasilescu, A. Filippova, and A. Mockus, "Detecting
and Characterizing Bots that Commit Code," in *Proc. 17th Int. Conf. Mining Software
Repositories (MSR)*, 2020. arXiv:2003.03172

[5] M. Golzadeh, A. Decan, and T. Mens, "Evaluating a bot detection model on git commit
messages," 2021. arXiv:2103.11779

[6] M. Golzadeh, A. Decan, D. Legay, and T. Mens, "A ground-truth dataset and classification
model for detecting bots in GitHub issue and PR comments," *Journal of Systems and Software*,
vol. 175, art. 110911, 2021. doi: 10.1016/j.jss.2021.110911

[7] GitHub, "Email addresses reference," *GitHub Docs*. [Online]. Available:
https://docs.github.com/en/account-and-profile/reference/email-addresses-reference

[8] Git project, "git-log." [Online]. Available: https://git-scm.com/docs/git-log

[9] Git project, "git-diff." [Online]. Available: https://git-scm.com/docs/git-diff

[10] G. A. Hall and J. C. Munson, "Software evolution: code delta and code churn," *Journal of
Systems and Software*, vol. 54, no. 2, pp. 111-118, 2000. doi: 10.1016/S0164-1212(00)00031-5

[11] S. Kim, T. Zimmermann, K. Pan, and E. J. Whitehead, "Automatic Identification of
Bug-Introducing Changes," in *Proc. 21st IEEE/ACM Int. Conf. Automated Software Engineering
(ASE)*, 2006. doi: 10.1109/ASE.2006.23

[12] M. W. Godfrey and L. Zou, "Using Origin Analysis to Detect Merging and Splitting of Source
Code Entities," *IEEE Trans. Software Engineering*, vol. 31, no. 2, pp. 166-181, 2005. doi:
10.1109/TSE.2005.28
