#%% md
# 07. From log to table

A parsed log is not a dataset. It is a pile of rows that still contains automated accounts, the
same person under three names, and a churn column that counts things nobody wrote.

This notebook fixes all three, and it starts with the number that shows why the fixing matters.
In `data/sample/RQ2_commits_with_core.csv`, a shipped table from the study's own pipeline, 1,244
of 19,467 commits come from `dependabot[bot]` or `dependabot-preview[bot]`. Every one of those
1,244 rows is flagged `core_contributor=True`. A dependency updater is sitting inside the
paper's core contributor population, and no step upstream of that column took it out.

By the end you will have built the filter that would have caught it, measured how often that
filter is wrong in each direction, and found a bot the series' own script still misses.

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
commit, with the insertions and deletions read off `--numstat` and the study's own `is_core`
flag already computed. It is the file notebooks 09 and 10 build on, so it is worth knowing what
is in it before trusting it.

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
Twenty one projects and 1,635 contributors, which sounds like a corpus you could generalise
from. It is not, and the reason is in how the twenty one were picked.

We drew this sample to fill all four cells of ecosystem crossed with stability, aiming at six
projects per cell spread across the 500-to-6,000 commit range. Three of the four cells reached
six. Conventional OSS crossed with stable holds three, so the design is 24 and the file is 21,
and the shortfall sits entirely in one corner of the design. Two exclusions were applied on top
of that and both of them bias what is left.

The first dropped any project whose share of commits from core contributors sat at or below 0.05
or at or above 0.99. Those thresholds remove the degenerate cases: a project where nobody
qualifies as core, and a project where a single person wrote everything. Both are real, and both
are gone from this file.

The second dropped `scratchfoundation_scratch-blocks`, which appears in the master commit file
under both ecosystem labels at once, 1,969 commits marked conventional OSS and 1,968 marked
OSS4SG. One project, two labels, one commit apart. It is the only project in the master file
affected, it is recorded in `BUILD_LOG.md` as X27, and rather than pick a label for it we left it
out.

The cell below shows what the first exclusion leaves. Expect a minimum of 0.4766 and a maximum
of 0.7992.

#%% code
core_share = churn_df.groupby("project")["is_core"].mean().sort_values()

print(f"lowest  {core_share.min():.4f}  {core_share.index[0]}")
print(f"highest {core_share.max():.4f}  {core_share.index[-1]}")
print(f"\n{(core_share <= 0.05).sum()} projects at or below 0.05, "
      f"{(core_share >= 0.99).sum()} at or above 0.99")

#%% md
The lowest core share in this file is 0.4766, which is nine and a half times the 0.05 threshold
that did the excluding. The whole lower half of the range, every project where the core is thin
or absent, was filtered out before the file was written. So a sentence
like "projects in this corpus draw three quarters of their commits from core contributors" is
true of the file and says nothing about open source, because the file was selected on close to
that quantity. Use this sample to learn the mechanics and to check code against a known answer.
Do not use it to make a claim about a population.

## Predict before you run: how many contributors are bots

An automated account commits like a person and counts like a person. Dependabot opens a pull
request when a dependency has a new version, and if it is merged the commit lands in the log
with an author name, an email, and a churn figure, indistinguishable in structure from anything
a human wrote.

Write down two numbers before running the next cell. Of the 1,635 contributors in this file,
how many carry the word "bot" in their name, and how many of those are actually bots? The gap
between your two guesses is the whole problem.

#%% code
naive_hit = churn_df.contributor.str.contains("bot", case=False, na=False)
flagged_names = sorted(churn_df.loc[naive_hit, "contributor"].unique())

print(f"{naive_hit.sum()} of {len(churn_df):,} rows, {len(flagged_names)} distinct names")
print(churn_df.loc[naive_hit, "contributor"].value_counts().to_string())

#%% md
Eight names, 563 rows. Now look at what those eight accounts actually wrote, because a name is a
guess and a commit message is evidence. Read the distinct-message count beside the commit count,
and then read the messages themselves, because on this list the two do not agree.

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

Now read the distinct column for the first of those two. Forty commits, forty distinct messages,
a ratio of exactly 1.00, which is the same score `greenrobot-team` earns for 87 hand-written
ones. Every greenkeeper message names a different package, so no two are byte-identical, and a
rule that counts repeats sees a person. The template is in the prefix and the trailing URL and
nowhere at all in the count. Keep that in mind: a message-repetition rule appears later in this
notebook and it is blind to this account.

The other six are not automation. `greenrobot` wrote `initial EventBus commit :)` and 387 other distinct
messages, which is a person building a library. `greenrobot-team` is that project's shared
account. `botraunak`, `Acrobot`, `shawnbot` and `slowbot` are individual developers whose
handles happen to contain three letters in a row.

That is one error direction. The other is quieter, because it leaves no trace in the name at
all. Three accounts in this same file commit under templates and never say the word.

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
reading `content changes (-trevor)`. `puppetlabs-jenkins` alternates exactly two templates,
`(GEM) update beaker version to X` a hundred times and
`(HISTORY) update beaker history for gem release X` sixty seven times, which accounts for all
167 of its commits. None of the three contains the substring the filter looks for.

### Exercise 1

Eleven names, hand-labelled from the messages above: five automated, six human. A filter that
returns a yes or no on each one can be scored the way any classifier is.

Precision is the share of the names you flagged that were really bots, and it punishes flagging
a person. Recall is the share of the real bots that you flagged, and it punishes missing one.
The two move against each other, and a filter is only describable by both.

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

Scores on eleven names are abstract. The same two errors measured in commit rows are not,
because rows are what a table in the paper is eventually counting.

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
`greenrobot_EventBus` that this file records, and removing them does not shave a percentage
point off a total, it deletes the project's main author. Any core contributor calculation
downstream would then hand his rank to somebody else.

## What the series' own filter does

`scripts/extract_commits.py` carries a five-pattern list and an explicit `KNOWN_HUMANS` set
holding five names, `greenrobot`, `shawnbot`, `acrobot`, `slowbot` and `robot`. Run it over the
same eleven names and expect precision to move to 1.00 while recall stays at 0.40.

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
Read that 1.00 as narrowly as it deserves. The false positives are gone because somebody sat
down and wrote five human names into a set by hand, and four of those five are on the eleven-name
list being scored. The rule was fitted to this test. That is not a general rule, it is a patch,
and it will not travel to the next corpus.

Recall did not move at all. `weblate`, `deploy-code-org` and `puppetlabs-jenkins` are still in
the table, because no rule keyed on the name can find an account whose name says nothing. The
signal that would find them is in the messages, which is the observation BIMAN is built on: it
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
`Localisation updates from https://translatewiki.net.`, which is about as clear a signal as
this data contains. `weblate` appears too, so the second rule caught one of the three the first
rule missed.

It also caught `siebrand`, `Nikerabbit` and `PerfectCarl`. The first two push localisation
updates under the same generated message as the bot does, because that is what the translation
workflow writes on their behalf.

The two are not equally defensible as false positives, and the difference is worth stating
rather than glossing. `siebrand` has 95 commits under 10 distinct messages, and the messages
that are not the generated one are ordinary prose: `Use HTTPS for Wikipedia and capitalise page
names`, `Update links to documentation`, `Remove superfluous spaces`. `Nikerabbit` has 64
commits under 2 distinct messages, of which 63 are the generated localisation line and the
sixty fourth is a revert of it. Nothing in this file distinguishes that account from a bot on
message evidence alone. Calling it a false positive is a claim made from outside the data.

So the message signal has its own false positives, in its own direction, for its own reason.
Every heuristic here does. The choice is never between an error and no error; it is between
error shapes, and the shape you pick has to be stated in the paper rather than discovered by a
reader.

## The finding that started this notebook

Now the other shipped table. `RQ2_commits_with_core.csv` covers four projects and carries the
study's `core_contributor` flag. Expect 1,244 rows matching `[bot]`, 6.39 percent of the file,
and expect the `core_contributor` column to be `True` on all of them.

#%% code
rq2 = pd.read_csv("../data/sample/RQ2_commits_with_core.csv")
is_bot_account = rq2.author.str.contains(r"\[bot\]", na=False, regex=True)

print(f"{is_bot_account.sum():,} of {len(rq2):,} rows ({is_bot_account.mean() * 100:.2f}%)")
print("accounts:", sorted(rq2.loc[is_bot_account, "author"].str.split(" <").str[0].unique()))
print("core_contributor:", rq2.loc[is_bot_account, "core_contributor"].value_counts().to_dict())
print("projects:", sorted(rq2.loc[is_bot_account, "project"].unique()))

#%% md
All 1,244, all `True`, across `OpenRefine` and `free-programming-books`.

That is what a commit-share definition of core does when nothing filters bots first. The study
labels the top 20 percent of contributors, and those responsible for 80 percent of commits, as
core [1]. Automated volume is exactly the kind of thing that clears such a bar, so the bot does
not merely survive the definition, it is promoted by it.

The word "bot" appears once in the paper's entire text, at `paper.txt:972`, in a Discussion
sentence about excluding known personal email providers and bot accounts when computing a
corporate participation statistic. The five filtering criteria the paper states for its dataset
are contributor count, commit count, closed pull requests, inactivity and lifespan, and none of
them mentions automated accounts [1]. So the paper reports a number that a bot contributed to,
without a stated step that would have removed it. That is a gap worth naming precisely: not a
wrong result, a missing description.

Also worth noticing before moving on: a `users.noreply.github.com` address proves nothing.
GitHub documents that address, in the form `ID+USERNAME@users.noreply.github.com` for accounts
created after 18 July 2017, as what any user gets on turning on private email [7], so
`dependabot[bot]` and a human contributor in this same file carry the identical address shape.

## The same person, three times

Bots are one way a contributor count goes wrong. Duplicate identities are the other, and they
push the count in the opposite direction.

`data/sample/little-window-git-log.txt` is the committed transcript of the `chaynHQ/little-window`
history that notebook 06 parsed, so this section runs with or without a clone on disk. Pull the
author name and email off every record and keep the distinct pairs. Expect 14 pairs.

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
Fourteen pairs, thirteen names, twelve emails. Three different shapes of duplicate are visible
in that list once you know to look.

`Sophie Hebdidge` and `sophieheb` share `sophie.hebdidge@gmail.com`. `Matt` and `matthewdking`
share `mattdking1@gmail.com`. Those two are reachable: the email is identical, so a rule that
groups on email finds them.

`Natalie` appears twice with two different emails, one a GitHub noreply address and one a
Gmail address. No rule keyed on email can touch that pair.

Group on the lowercased email and see how far it gets. Expect 12 groups.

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
paper's full pipeline lands: its second step will only merge on a display name that has at
least two whitespace-separated tokens and whose tokens all appear in the email local part.
`Natalie` is one token, so it is never eligible, and she stays two contributors.

Merging changes who the biggest contributor is, which is the reason to care. Count the commits
behind each pair.

#%% code
per_pair = {}
for h in heads:
    per_pair[(h[1], h[2])] = per_pair.get((h[1], h[2]), 0) + 1

for name, email in sorted(per_pair, key=per_pair.get, reverse=True)[:5]:
    print(f"  {per_pair[(name, email)]:>3}  {name:<18}{email}")
sophie = [n for (_, email), n in per_pair.items() if email == "sophie.hebdidge@gmail.com"]
print(f"\nSophie's two accounts: {sophie[0]} + {sophie[1]} = {sum(sophie)}")

#%% md
`Sophie Hebdidge` sits third on the raw list with 59 commits, behind `Jamie Coe` at 82. Merge
her two accounts and she has 94, which puts her first. One normalisation rule reorders the top
of the contributor ranking in a repository with fourteen author rows, and a core contributor
definition that takes the top 20 percent by commits reads that ranking directly.

`Becky <rb50@users.noreply.github.com>` and `rb50 <rebecca-holmes@live.co.uk>` are a third
shape again: the display name of one is the email local part of the other. That is suggestive
and it is not proof, and no email rule reaches it either.

### Exercise 2

Put the number of distinct people the email rule produces into `merged_count`. Fourteen raw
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
no `+tag` stripping. `scripts/extract_commits.py` in this series does both, so the two rules
disagree, and the cell below shows exactly where.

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
pair and would merge them; the study rule produces two keys and would not.

Which is correct depends on a fact about Gmail rather than about software engineering, and the
same rule applied to a non-Gmail domain would be wrong, because dots in a local part are
significant almost everywhere else. That is why `normalise_identity` gates the dot removal on
the domain, running it only for `gmail.com` and `googlemail.com`.

The `+tag` strip beside it is not gated. Read the function and you find `local.split("+")[0]`
running on every address, whatever the domain, and only `local.replace(".", "")` sitting inside
the Gmail test. So the rule is careful about one of its two assumptions and unconditional about
the other. Whether that is defensible depends on how many mail providers treat `+` as an
ordinary character in a local part, which is a question this notebook does not answer and the
function does not ask. Where it is wrong, two people become one, silently, and nothing in the
output says so.

## What p = 0.94 does and does not say

The paper evaluated three identity resolution methods: email matching, the username and email
normalisation following Zhu and Wei [2], and a machine learning approach following Amreen et
al., whose ALFAA matches identities by time zone frequency, the set of files modified, and an
embedding of the commit messages [3]. A Kruskal-Wallis test across the three returned p = 0.94,
and duplicate instances fell by 9 to 11 percent. Both figures come from one paragraph,
`paper.txt:296-317` [1]. The 9-to-11 figure is the benchmark the numbers at the end of this
section are read against, so it is worth knowing where it was checked: this notebook's own
research pack quotes the paragraph but does not carry the percentage forward as a fact, and
notebook 09's pack does, as its fact 9. The paper adopted the normalisation approach.

Sit with the p-value for a moment, because it invites a backwards reading. p = 0.94 means the
test found no evidence that the three methods differ. It does not mean the three are
equivalent. A test can fail to detect a difference because there is none, or because the sample
was too small, or because the outcome measured was insensitive to the thing that differs, and
p = 0.94 cannot tell you which of those happened. Reporting it as "the methods are the same"
converts an absence of evidence into a positive finding, and that is a different claim with a
different burden of proof.

The paper's own stated reason for its choice is not accuracy. It is that the normalisation
approach handles institutional and personal email domains alike and behaves deterministically
and interpretably [1]. Those are good reasons, they are checkable, and they do not depend on
the p-value at all.

Measure the reduction yourself on the four-project table and put it next to the published 9 to
11 percent.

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
of one rule over four projects. The comparison is worth printing anyway, because it puts a
floor under intuition: single-pass email matching on a few thousand contributors recovers a
third of what the full method reports, and the rest of the gap lives in the iteration.

## Churn, and what it counts

Churn is insertions plus deletions. The paper defines it as the sum of the two and builds its
Core Development Ratio from it, core churn over core plus casual churn [1]. The idea is older
than the paper: Hall and Munson defined code churn as the amount of change in a metric,
typically lines added, modified or deleted, between revisions of a system [10].

Check the arithmetic on the shipped column before relying on it.

#%% code
recomputed = churn_df.insertions + churn_df.deletions

print("churn equals insertions plus deletions on every row:",
      bool((recomputed == churn_df.churn).all()))
print("rows with a missing churn value:", int(churn_df.churn.isna().sum()))
print(f"total churn across the sample: {churn_df.churn.sum():,.0f} lines")

#%% md
## Predict before you run: what do merges cost

Notebook 06 showed that a merge commit reports no `--numstat` output at all [8], so every merge
in that repository carried a churn of exactly zero. This file keeps its merges.

Predict two things before the next cell runs. What percentage of these 44,286 rows are merge
commits, and what percentage of the file's total churn sits inside those rows? Write both
numbers down, to one decimal place each.

This file ships no parent column, so the cell below has to guess at merges from the message,
`str.startswith("Merge ")`. That is a third heuristic, weaker than the two the notebook has
already taken apart, and it is used here only because `%P` is not available. It will miss any
merge whose message was rewritten and it will catch any ordinary commit whose subject happens to
begin with the word. Read the result as an estimate.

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

Dropping merges is nearly free if you are measuring churn and expensive if you are measuring
commits. A study that keeps them is counting more than ten thousand commits that contributed
almost nothing, and any per-contributor commit count it reports credits whoever pressed the
merge button. That is why `scripts/extract_commits.py` tests the parent count in `%P` rather
than the churn value or the message: 99.8 percent of the rows this cell called merges have zero
churn, but so do 359 rows it did not, and zero churn is not the same question as two parents.

## Two things churn counts that nobody wrote

Diff-based line counting has documented confounds, and two of them are large enough to measure
on a repository this small.

Formatting-only edits are the first. Kim et al. treat cosmetic and formatting changes as a real
problem for diff-based change tracking, enough to build an annotation graph that excludes them
[11]. Git can ignore whitespace with `-w` [9].

Renames are the second. A naive diff records a moved file as a full deletion plus a full
addition, which is the misattribution Godfrey and Zou's origin analysis was designed to detect
[12]. Git does rename detection by default, so `--no-renames` shows what a tool without it
would have counted.

The cell below runs all three over the cached clone. If the clone is absent it says so, and
nothing downstream breaks.

### If you see this

```
ValueError: embedded null byte
```

raised from inside `subprocess.run`, not from your own code. The record separator this series
uses is two NUL bytes, and a NUL cannot be passed to a program as part of an argument at all:
the operating system ends every argument at the first one, so Python refuses before the command
is launched. Write `%x00` in the format string instead and let git emit the byte itself. The
distinction is worth holding on to, because `RECORD_SEP` is the right thing to split the output
on and the wrong thing to put into the command that produces it.

### If you see this

```
ValueError: invalid literal for int() with base 10: '-'
```

`--numstat` prints `-` in both count columns for a binary file, and `int("-")` raises. The
message names the offending string, which is the fastest way to tell this apart from an empty
field, which raises `invalid literal for int() with base 10: ''`. The fix is a guard on the
value before the conversion, which is the `bits[0] != "-"` test in every parser in this series.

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

A difference of 50 in 101,009 looks like nothing happened. Take the same comparison apart per
commit before believing that.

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
commits move, and a per-commit analysis would see all of it while a project total sees almost
none.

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
says so for a reason.

The precision of 1.00 is circular. `KNOWN_HUMANS` and the hand labels on this page came out of
the same afternoon of reading the same eleven names, so the rule was written knowing the answers
it is being scored against. The recall of 0.40 is arbitrary in the other direction. It is the
share of bots on a list that stops wherever the person writing it stopped looking, and every bot
found afterwards, `Snyk bot` in Exercise 3 below among them, pushes it down without any change
to the filter.

What the chart is good for is the comparison between its two columns, on identical input. Both
reach the same recall, and the right-hand column bought its precision with a hand-written list
of names rather than with a rule. Read it as a description of two patches, not two methods, and
never quote either number outside this page.

## The whole pipeline in one call

`scripts/extract_commits.py` does everything above in one pass: clone or reuse a clone, read the
log with the leading record separator, parse per-file counts into churn, flag merges from `%P`,
flag bots, and build an identity key. From a terminal it is one line.

```
python scripts/extract_commits.py chaynHQ/little-window
```

Called with `keep_merges=True, keep_bots=True` it holds everything in so you can see what it
would have dropped. Expect 497 rows, 150 merges, 12 bot commits and 14 identities.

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
two scripts agree exactly and the Gmail difference shown earlier never fires.

The email rule you wrote in Exercise 2 gives twelve. That is the disagreement worth naming: not
between the two scripts, which match here, but between keying on name and email together and
keying on email alone, two people apart on a repository with fourteen rows in its author list.

### Exercise 3

The pattern list flags one name here. Find the account in the same list that carries the word
`bot` and is not flagged, and put its name in `missed`.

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

Left as it stands rather than patched, because a filter that gets amended every time somebody
notices a miss is a filter whose recall nobody can state. The honest fix is the one BIMAN and
BoDeGiC take: a labelled set, a model, and a reported score [4], [5].

</details>

The last cell writes the identity table this notebook built, so notebook 09 can start from it
rather than re-deriving it.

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
churn should ignore whitespace. None has a right answer that the data supplies. Each has an
answer that a methods section has to state, and a reader who cannot find that sentence cannot
check the number that follows from it.

Notebook 08 rebuilds the five filters that took 1,039 candidate repositories down to the 289 the
paper studies. That funnel is a different selection from the 21-project draw described at the
top of this page, and both of them bias in the same direction, towards large established
projects.

Notebook 09 splits contributors into core and casual by ranking them on commit count, not on
churn, and uses the `is_core` flag you checked here as the answer key.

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
