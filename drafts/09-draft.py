#%% md
# 09. People cleaning and core contributors

One of the four projects in `RQ2_commits_with_core.csv` has a contributor with 1,065 commits.
It is the second most prolific account in that repository, ahead of every human but one, and
the study's own `core_contributor` column marks every one of those commits as the work of a
core contributor.

The account is `dependabot[bot]`.

Every single Dependabot commit in that file carries `core_contributor = True`. Nothing removed
bots before the 80 percent cut ran. This
notebook establishes that first, because it changes how you read every number that comes after
it, and then takes up the definition the cut implements, which turns out to be two definitions
the paper's own sentence treats as one.

#%% code
import sys

sys.path.insert(0, "..")

import math
import re

import matplotlib.pyplot as plt
import pandas as pd

from tutorial.checks import check, close_to
from tutorial.style import CASUAL, CORE, MUTED, OSS, OSS4SG, apply_style, finish, savefig

apply_style()

#%% md
## The two files

`commits_with_churn.csv` is the wider one: 21 projects, real insertion and deletion counts per
commit, and the study's `is_core` flag. Its `contributor` column holds bare GitHub usernames.

`RQ2_commits_with_core.csv` is narrower and more revealing: 4 projects, and a `contributor`
column in Git's own `Name <email>` form, which is what makes the identity work later in this
notebook possible.

Expect 44,286 rows from the first and 19,467 from the second.

#%% code
churn = pd.read_csv("../data/sample/commits_with_churn.csv")
rq2 = pd.read_csv("../data/sample/RQ2_commits_with_core.csv")

print(f"churn: {len(churn):,} commits, {churn.project.nunique()} projects, "
      f"{churn.contributor.nunique():,} distinct contributor strings")
print(f"rq2:   {len(rq2):,} commits, {rq2.project.nunique()} projects, "
      f"{rq2.contributor.nunique():,} distinct contributor strings")

#%% code
print(rq2.groupby("project").agg(commits=("commit", "size"), core=("core_contributor", "sum"))
      .assign(pct=lambda d: (100 * d.core / d.commits).round(1)).to_string())

#%% md
Between 32 and 88 percent of each project's commits are attributed to core contributors. Hold
that range in mind; it is the thing the rest of the notebook takes apart.

Predict how many of those 19,467 commits were made by a machine rather than a person, and
predict how many distinct machine accounts they come from. Write both down before the next cell
runs. Nothing above this line gives you either number.

#%% code
is_dependabot = rq2.contributor.str.contains("dependabot", case=False, na=False)

bots = rq2[is_dependabot].assign(
    handle=rq2.loc[is_dependabot, "contributor"].str.extract(r"^([^<]+)")[0].str.strip(),
    day=rq2.loc[is_dependabot, "date"].str[:10],
)

print(f"{is_dependabot.sum():,} of {len(rq2):,} commits = {100 * is_dependabot.mean():.2f}%\n")
print(bots.groupby("handle").agg(commits=("commit", "size"), first=("day", "min"),
                                 last=("day", "max")).to_string())
print()
print(bots.groupby("project").size().to_string())

#%% md
Two accounts, 1,244 commits, 6.39 percent of the file, concentrated in two of the four
projects. The split across two names is a history artefact rather than two different agents:
`dependabot-preview[bot]` commits run from 2020-05-28 to 2020-10-31 in this file and stop
there, while `dependabot[bot]` starts on 2020-06-06 and continues to 2025-06-02.

Now the part that matters. Check what the study's own core flag says about those commits.

#%% code
print(rq2.loc[is_dependabot, "core_contributor"].value_counts().to_string())

#%% md
Every one. Not most, not a majority: all 1,244 Dependabot commits are labelled as core
contributor work.

That is not a bug in the flag. It is the flag doing exactly what it was told. A rule that
ranks contributors by commit count and takes the top of the list until 80 percent of commits
are covered will pick up any account that commits often, and an automated dependency updater
commits more reliably than any human on the project. The flag is correct given its input. The
input was never cleaned.

#%% code
openrefine = rq2[rq2.project == "OpenRefine"]
print(openrefine.contributor.value_counts().head(6).to_string())

#%% md
`dependabot[bot]` sits second in OpenRefine with 1,065 commits, between Antonin Delpeuch's
1,846 and Tom Morris's 979. Any measure of "how concentrated is this project's work" computed
on this table is measuring a machine as though it were a maintainer.

Removing the bots does not merely delete rows. It changes who is core.

One rule, one default, stated here and used unchanged for the rest of the notebook. Contributors
are taken from the top until their commits reach 80 percent of the project total, and the
contributor whose commits carry the running total across the line is left out. That is the
reading the study's own code implements, which a later section scores against the shipped flag;
`include_crosser=True` switches to the other reading and nothing below passes it except where
the text says so.

#%% code
def core_by_prefix(counts, threshold=0.80, include_crosser=False):
    """Contributors taken from the top until their commits reach `threshold` of the total.

    include_crosser=False, the default here and the study's reading, leaves out the
    contributor whose commits carry the running total across the line.
    """
    ordered = counts.sort_values(ascending=False)
    inside = ordered.cumsum() <= threshold * ordered.sum()
    if include_crosser and not inside.all():
        inside.iloc[inside.sum()] = True
    return set(ordered.index[inside])

human = openrefine[~openrefine.contributor.str.contains("dependabot", case=False, na=False)]
print(f"with bots:    {len(core_by_prefix(openrefine.contributor.value_counts())):>3} core "
      f"of {openrefine.contributor.nunique()} contributors, {len(openrefine):,} commits")
print(f"bots removed: {len(core_by_prefix(human.contributor.value_counts())):>3} core "
      f"of {human.contributor.nunique()} contributors, {len(human):,} commits")

#%% md
Fifteen core contributors become eighteen once the bots go, and the shape of that change is
worse than the size suggests. Both Dependabot accounts were inside the original 15, so the
project had 13 core humans and 2 core machines. Removing the machines does not leave 13. It
leaves 18, because five humans who were outside the cut move inside it once the 80 percent they
have to cover is 80 percent of a smaller and entirely human total.

## Writing a bot filter, and getting it wrong in both directions

The obvious filter is a substring match on "bot". Run it against the 1,635 contributor names
in the churn file, which uses bare usernames rather than the `Name <email>` form, and read
every name it catches before deciding whether it works.

#%% code
naive = churn.contributor.str.contains("bot", case=False, na=False)
caught = churn[naive].contributor.value_counts().sort_index()

print(caught.to_string())
print(f"\n{naive.sum()} commits matched, {100 * naive.mean():.2f}% of the file")

#%% md
Eight names, and at most two of them are automation.

`greenrobot` is the developer behind the EventBus library and `greenrobot-team` is that
project's organisation account. `shawnbot` is a human GitHub handle. `botraunak` is a person
called Raunak whose username begins with the letters.

`Acrobot` and `slowbot` are the awkward pair. Nothing in this file settles them: two commits and
three commits respectively, and a username is not evidence. The exercise below labels them human
anyway, because `scripts/extract_commits.py` lists both in its `KNOWN_HUMANS` set, and that is
worth naming for what it is. The label is borrowed from a hand-written list in another file, not
derived from anything measured here, and the precision score the exercise computes inherits that
borrowing.

Two are genuine automation: `greenkeeperio-bot` and `renovate-bot`, both dependency updaters.

The cost of getting this wrong is not spread evenly.

#%% code
eventbus = churn[churn.project == "greenrobot_EventBus"]
lost = eventbus.contributor.str.contains("bot", case=False, na=False).sum()
print(f"greenrobot_EventBus: {len(eventbus)} commits, {lost} matched by the naive rule "
      f"({100 * lost / len(eventbus):.1f}%)")

#%% md
A substring match on "bot" deletes 89.8 percent of that project's history and leaves a
repository apparently maintained by 18 people who between them wrote 55 commits. Every
downstream metric for that project would be wrong, and nothing in the pipeline would raise.

A better rule anchors the match. Bot accounts on GitHub are conventionally named with a
trailing marker: the platform's own app accounts carry a literal `[bot]` suffix, and
self-hosted bots usually end in `-bot` or `_bot`. Matching the end of the string rather than
anywhere in it separates `renovate-bot` from `shawnbot`.

### Exercise 1

Write the anchored rule and assert it in both directions at once: every known bot caught,
every known human spared.

#%% code
BOTS = ["greenkeeperio-bot", "renovate-bot"]
HUMANS = ["greenrobot", "greenrobot-team", "shawnbot", "botraunak", "Acrobot", "slowbot"]

def looks_like_bot(name):
    """True for the trailing-marker convention, not for 'bot' anywhere in the string."""
    n = str(name).lower()
    return n.endswith("[bot]") or n.endswith("-bot") or n.endswith("_bot")

missed = [b for b in BOTS if not looks_like_bot(b)]
wrongly_caught = [h for h in HUMANS if looks_like_bot(h)]

check(
    not missed and not wrongly_caught,
    f"A bot filter fails in two directions and this assertion watches both. False negatives, "
    f"real bots your rule let through: {missed}. False positives, humans your rule deleted: "
    f"{wrongly_caught}. A rule matching 'bot' anywhere catches greenrobot, whose 395 commits "
    f"are 74 percent of greenrobot_EventBus. A rule matching only the literal '[bot]' suffix "
    f"misses renovate-bot and greenkeeperio-bot, which are self-hosted and carry no suffix.",
)

#%% md
<details><summary>Solution</summary>

```python
def looks_like_bot(name):
    n = str(name).lower()
    return n.endswith("[bot]") or n.endswith("-bot") or n.endswith("_bot")
```

Applied to the churn file this catches 44 commits from two accounts and touches none of the
other 44,242. The rule is still a heuristic. It will miss a bot named `travis` and it will
catch a human who chose the handle `spider-bot`, and no string rule fixes that; the published
alternatives use commit-message patterns and account metadata, and they are heuristics too.
What the anchored rule buys is that its failures are rare and inspectable, and the naive
rule's failures are neither.

</details>

## One human, several contributors

The second cleaning problem runs the other way. A bot filter removes accounts that are not
people; identity resolution merges accounts that are the same person.

The paper compares three methods for it: exact email matching, username and email
normalisation following Zhu and Wei [2], and a machine-learning similarity model following
Amreen et al. [3]. It reports that all three perform comparably (Kruskal-Wallis, p = 0.94)
with duplicate reduction of 9 to 11 percent, and adopts the normalisation method because it is
deterministic and interpretable [1].

The `RQ2` file carries the raw `Name <email>` strings, so the first two methods can be run
here directly.

#%% code
rq2["email"] = rq2.contributor.str.extract(r"<([^>]*)>")[0].fillna("").str.strip().str.lower()
rq2["display"] = rq2.contributor.str.replace(r"\s*<[^>]*>", "", regex=True).str.strip()

print(f"distinct contributor strings: {rq2.contributor.nunique():,}")
print(f"distinct emails:              {rq2['email'].nunique():,}")
print(f"distinct display names:       {rq2['display'].nunique():,}")

#%% code
by_email = rq2.groupby("email")["display"].nunique().sort_values(ascending=False)
print(f"emails carrying more than one display name: {(by_email > 1).sum()}")
print(f"\ntop of that list: {by_email.index[0]}, {by_email.iloc[0]} names")
print(sorted(rq2.loc[rq2["email"] == by_email.index[0], "display"].unique()))

#%% md
Eleven display names on one address, across 913 commits, all in
`the-book-of-secret-knowledge`. Some of these are the maintainer's own handle written
differently (`trimstray`, `@trimstray`); others are contributors whose patches the maintainer
applied under their own email. Treated as eleven contributors, this repository looks
collaborative. Treated as one, it looks like a solo project.

Both readings come from the same file. The difference is one grouping key.

#%% code
def normalise_email(address):
    """Strip GitHub's numeric noreply prefix and any plus-tag from the local part."""
    address = re.sub(r"^\d+\+", "", address.lower().strip())
    local, _, domain = address.partition("@")
    return local.split("+")[0] + "@" + domain

rq2["norm_email"] = rq2["email"].map(normalise_email)
raw = rq2.contributor.nunique()
for label, column in [("exact email", "email"), ("normalised email", "norm_email")]:
    print(f"{label:<18} {rq2[column].nunique():>5} identities, "
          f"{100 * (1 - rq2[column].nunique() / raw):.2f}% reduction")

#%% md
3.08 percent and 3.19 percent, against the 9 to 11 percent the paper reports [1].

Do not adjust the normaliser until it reaches 9 percent. The paper's figure covers 289
projects and this file covers four, and there is no reason a four-project sample should land
on the same rate. What the comparison establishes is the order of magnitude and the direction,
both of which agree: a few percent of apparent contributors are duplicates, and the correction
is real but small.

Small in headcount does not mean small in effect, because duplicates are not distributed
evenly across the ranking.

#%% code
book = rq2[rq2.project == "the-book-of-secret-knowledge"]
print(f"core by prefix, raw strings: {len(core_by_prefix(book.contributor.value_counts())):>2} "
      f"of {book.contributor.nunique()} identities")
print(f"core by prefix, merged on email: {len(core_by_prefix(book['email'].value_counts())):>2} "
      f"of {book['email'].nunique()} identities")

#%% md
Three core contributors before merging, none after.

Zero is not a bug and it is the clearest possible statement of what the rule does. The merge
moved eleven names into a single account holding 913 of the project's 1,069 commits, which is
85.4 percent on its own. That account crosses the 80 percent line by itself, and the reading
this notebook uses leaves the crosser out, so the set closes empty. Switch to the other reading
and the answer is one person. Which of those two numbers is right is the subject of a section
below, and it is worth noticing that a project can have three core contributors, one, or none,
without a single commit changing.

Bot removal and identity resolution are usually filed under data cleaning, as though they were
housekeeping performed before the analysis begins. On this file each of them changes the
headline result on its own.

## What p = 0.94 licenses

The paper compares its three identity-resolution methods with a Kruskal-Wallis test and reports
p = 0.94 [1]. The section above already said which method it adopted and why, so the interesting
question is not which way the p-value argues but whether it argues at all.

A Kruskal-Wallis test asks whether several independent samples look like they came from
populations with the same central tendency, working from the ranks of the pooled data rather
than the values [4]. A p of 0.94 means the observed spread between the three methods is the
kind of spread you would see 94 times in 100 if they behaved identically.

What that licenses is a decision, not a conclusion. The study found no evidence that the
methods differ, so it picked the one that is deterministic and inspectable, and that is sound
reasoning. What it does not license is the claim that the three methods are equivalent.
Altman and Bland put the distinction in a single sentence: "All that has been shown is an
absence of evidence of a difference" [5]. A test with few projects and a noisy outcome measure
will return a high p-value whether the methods agree or not, and 0.94 by itself cannot tell
those two situations apart.

One more thing to check rather than assume. The paper attaches its own reference 48 to the
Kruskal-Wallis result, and entry 48 in its bibliography is Charles Spearman's 1961 paper on
general intelligence, which the paper uses correctly elsewhere for Spearman correlation. The
key was reused for two different methods, so the test itself has no correct citation anywhere
in the paper. Checking a citation against the list it points to is ordinary practice, and this
is what it is for.

## The definition with two definitions in it

Here is the sentence the whole core analysis rests on, verbatim from `paper.txt:616-618`:

> "Following the 80/20 rule commonly used in prior work [13], we classified the top 20% of a
> project's contributors who were responsible for 80% of its total commits as core
> contributors."

The `[13]` inside that quotation is the paper's own reference number, not one of this notebook's.
It points to Ferreira, Silva and Valente [6].

Read it as an instruction and it names two rules. Rank contributors by commit count, then
either take the top fifth of the people, or keep adding people until their commits reach 80
percent of the project's total. These coincide only when the contribution curve passes exactly
through the point where one fifth of contributors hold four fifths of commits. Nothing makes
real projects do that.

The research pack for this notebook read Ferreira et al. 2020 [6], the work the paper cites in
that sentence for the 80/20 rule, and reports that its own operational definition is purely
cumulative commit share
with no top-20-percent clause anywhere: rank by commits, select the set producing 80 percent of
the total, then discard anyone individually below 5 percent [6]. The headcount half of the
paper's sentence has no support in the source it cites.

Implement both and let the data settle it.

#%% code
def core_by_headcount(counts, fraction=0.20):
    """The top `fraction` of contributors by headcount, rounded up."""
    ordered = counts.sort_values(ascending=False)
    return set(ordered.index[:max(1, math.ceil(len(ordered) * fraction))])

for project in ["square_okhttp", "Bahmni_bahmni-core"]:
    counts = churn.loc[churn.project == project, "contributor"].value_counts()
    share = counts.sort_values(ascending=False).cumsum() / counts.sum()
    n_prefix, n_head = len(core_by_prefix(counts)), len(core_by_headcount(counts))
    print(f"{project:<20} {len(counts):>3} contributors | 80% prefix: {n_prefix:>3} "
          f"(covers {share.iloc[n_prefix - 1]:.1%}) | top 20%: {n_head:>3} "
          f"(covers {share.iloc[n_head - 1]:.1%})")

#%% md
The two rules disagree, and they disagree in both directions.

`square_okhttp` is steep. Three contributors cover 70.9 percent of its 5,007 commits and the
fourth would carry the total to 85.1, past the line, so the prefix rule stops at three. The
headcount rule takes 51 people, who between them cover 95.6 percent. Here "top 20 percent" is
seventeen times more generous than "80 percent of commits".

`Bahmni_bahmni-core` is flat. The prefix rule needs 30 people to reach 79.7 percent; the
headcount rule stops at 23, who cover only 70.5 percent. Here it is stricter.

There is no consistent direction to correct for, because the direction depends on the shape of
each project's curve. Run both across all 21 projects.

#%% code
from scripts.core_contributors import compare_rules

comparison = compare_rules(churn)
print(comparison.head(8).to_string(index=False))
print(f"\nthe two rules pick different numbers of core contributors in "
      f"{(comparison.difference != 0).sum()} of {len(comparison)} projects")

#%% md
Twenty one of twenty one. The two halves of a single sentence never once name the same number of
people. The `difference` column is the prefix count minus the headcount count, and it runs from
-48 on `square_okhttp`, where the headcount rule names 48 people the prefix rule does not, to +7
on `Bahmni_bahmni-core`, where the prefix rule names 7 the headcount rule does not. Eighteen of
the 21 rows are negative, so the prefix rule is usually the stricter of the two, and the three
exceptions are the projects flat enough for it to reach past a fifth of the headcount.

### Exercise 2

`spinningup` is the smallest project in the `RQ2` file, 99 commits from 28 contributors.
Compute its core set under both rules and assert both sizes.

#%% code
spin = rq2.loc[rq2.project == "spinningup", "contributor"].value_counts()
n_prefix = len(core_by_prefix(spin))
n_head = len(core_by_headcount(spin))

check(
    (n_prefix, n_head) == (9, 6),
    f"Under the study's reading of the 80 percent prefix rule spinningup has 9 core "
    f"contributors; under the top 20 percent rule it has 6. You got {n_prefix} and {n_head}. If "
    f"the prefix answer is 10 you included the contributor who crosses the line: nine "
    f"contributors cover 78.79 percent, which is short of 80, and the tenth carries the total "
    f"to 80.81. Both readings are defensible and the section below scores them against the "
    f"study's own flag; 9 is the one that matches it. If the headcount answer is 5, you "
    f"truncated 28 times 0.2 instead of rounding it up.",
)

#%% md
<details><summary>Solution</summary>

```python
n_prefix = len(core_by_prefix(spin))
n_head = len(core_by_headcount(spin))
```

Nine people out of 28 is 32 percent of the headcount, not 20, so on this project the prefix rule
is the more generous of the two. That is the minority case. Across the 21 projects in the churn
file the prefix rule needs a median of 10.0 percent of the headcount and clears 20 percent in
only 3 of them, which is why 18 of the 21 rows of the comparison table above have a negative
difference. The direction is a property of each project's curve, and nothing in the paper's
sentence tells you which way any given project will fall.

</details>

## Where the boundary goes

The prefix rule leaves one question open that neither the paper nor Ferreira et al. answer in
prose: the contributor whose commits carry the running total across the 80 percent line, is
that person in or out?

Both answers are defensible and they differ by exactly one person per project. The study's
code answers it, in three lines from the notebook that produced the shipped flag:

```python
sub["cumsum"] = sub["commit_count"].cumsum()
threshold = 0.8 * total_commits
sub["is_core"] = sub["cumsum"] <= threshold
```

The cumulative sum is computed after adding each contributor and compared against the
threshold, so the person who crosses the line is excluded and the core set covers slightly
less than 80 percent. Write the test the other way round, before adding, and the crosser is
included and the set covers slightly more.

The churn file ships the study's own `is_core` column, so both readings can be scored against it
directly.

Predict two numbers before running the two cells below. The comparison is over 44,286 commits,
and each reading will agree with the shipped column on some percentage of them. Write down what
you expect the better of the two to reach, and how far behind the other one lands. A one
character change to a comparison operator is the entire difference between them.

#%% code
def flag_core(commits, include_crosser):
    """Recompute the core flag per project under one of the two boundary readings."""
    out = pd.Series(False, index=commits.index)
    for _, group in commits.groupby("project"):
        core = core_by_prefix(group.contributor.value_counts(), include_crosser=include_crosser)
        out.loc[group.index] = group.contributor.isin(core)
    return out

#%% md
Now the prediction settles. The same function twice, with the boundary read each of the two
ways, scored against the column the study shipped.

#%% code
for label, include in [("exclude the crosser (cumsum <= t)", False),
                       ("include the crosser (t reached after adding)", True)]:
    recomputed = flag_core(churn, include)
    print(f"{label:<46} agrees with the shipped is_core on "
          f"{100 * (recomputed == churn.is_core).mean():.2f}% of commits")

#%% md
99.87 percent against 93.57 percent. One comparison operator, six percentage points, 2,846
commits reclassified.

The reading that excludes the crosser is the study's, and it is close enough to exact that the
0.13 percent left over is worth chasing rather than shrugging at. Find out where it lives.

#%% code
recomputed = flag_core(churn, include_crosser=False)
per_project = (churn.assign(r=recomputed).groupby("project")
               .apply(lambda g: 100 * (g.r == g.is_core).mean(), include_groups=False))

print(per_project[per_project < 100].round(2).to_string())
print(f"\ncommits classified differently: {int((recomputed != churn.is_core).sum())}")
boundary = churn.loc[churn.project == "Bahmni_bahmni-core", "contributor"].value_counts()
print(f"commit counts either side of that project's cut: "
      f"{[int(v) for v in boundary.values[28:33]]}")

#%% md
Nineteen of 21 projects reproduce exactly, and the two that do not disagree on 56 commits
between them.

The cause is a tie. `Bahmni_bahmni-core` has three contributors on 23 commits each sitting across
the boundary, and the cut has room for exactly one of them, so the rule does not determine which.
The answer falls to whatever order the sort happened to produce, and `value_counts()` gives no
ordering guarantee among equal counts. `jenkinsci_bitbucket-branch-source-plugin` has the same
problem with three contributors on 5 commits each, and again only one fits.

This is not a difference between the two boundary readings. It is a place where the definition
itself runs out: whichever tied contributor the sort happens to put first is core, and the other
two are not, on identical evidence.

`scripts/core_contributors.py` in this repository agrees with all of that, and it is worth
checking rather than assuming. Its `core_by_commit_share` takes `include_crosser=False` as its
default, its `flag()` calls it without overriding that, and its docstring quotes the same two
agreement figures the cell above computed. So the script, the notebook and the shipped column
are three descriptions of one rule. The one-click section near the end of this notebook prints
all three totals beside each other, together with what the other boundary reading would have
produced, so the size of the choice is on the page rather than in a sentence.

## The Lorenz curve

The Lorenz curve is the picture that makes both rules visible at once [7]. In its usual form it
plots the cumulative percentage of a total received against the cumulative number of recipients,
starting with the poorest [8], which gives the familiar curve sagging below the diagonal. The
panels below reverse the ordering, ranking contributors from most to least productive, because
that is the order both core-contributor rules read. The curve therefore bulges above the
diagonal instead of below it, and the concentration is the same quantity seen from the other
end. The 80-percent-of-commits
rule is then a horizontal line at y = 0.80, and the top-20-percent rule is a vertical line at
x = 0.20. They meet the curve at the same point only if the curve passes through (0.20, 0.80).

#%% code
fig, axes = plt.subplots(1, 2, figsize=(9.5, 4.6), sharey=True)
for ax, project in zip(axes, ["square_okhttp", "Bahmni_bahmni-core"]):
    counts = churn.loc[churn.project == project, "contributor"].value_counts().sort_values(ascending=False)
    x = (pd.RangeIndex(1, len(counts) + 1)) / len(counts)
    y = counts.cumsum() / counts.sum()
    n_prefix, n_head = len(core_by_prefix(counts)), len(core_by_headcount(counts))
    ax.plot(x, y.values, color=CORE, label="Lorenz curve")
    ax.plot([0, 1], [0, 1], color=CASUAL, linewidth=1, linestyle=":", label="Perfect equality")
    ax.axhline(0.80, color=MUTED, linewidth=1.2, linestyle="--", label="80% of commits")
    # The prefix cut can sit at x = 0.012, too near the axis to see, so it is
    # annotated as well as drawn.
    ax.axvline(n_prefix / len(counts), color=OSS4SG, linewidth=1.8,
               label=f"80% prefix cut: {n_prefix} of {len(counts)} people")
    ax.axvline(0.20, color=OSS, linewidth=1.8, label=f"Top 20% cut: {n_head} people")
    ax.annotate(f"{n_prefix}", xy=(n_prefix / len(counts), 0.06), xytext=(6, 0),
                textcoords="offset points", color=OSS4SG, fontsize=9, fontweight="bold")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    finish(ax, title=project, xlabel="Cumulative share of contributors", legend=True)
axes[0].set_ylabel("Cumulative share of commits")
fig.suptitle("Two core-contributor cuts on one Lorenz curve, opposite answers",
             x=0.02, ha="left", fontsize=13, fontweight="semibold")
fig.tight_layout()
_ = savefig(fig, "../figures/09-lorenz-core-cut.png")

#%% md
Five things are drawn on each panel and the legend names all five, which matters here because
three of the lines are vertical and two of them would otherwise be indistinguishable.

The dotted diagonal is the curve a project would have if every contributor made the same number
of commits. The distance between it and the real curve is the concentration the 80 percent rule
is trying to cut. The dashed grey horizontal is the 80 percent of commits the prefix rule aims
at. The green vertical is where that rule actually stops and the indigo vertical is where the
headcount rule stops.

On `square_okhttp` the green line sits at x = 0.012, three people out of 252, so close to the
axis that the count is annotated beside it rather than left to the eye. The indigo line sits at
0.20. On `Bahmni_bahmni-core` the order is reversed and the green line is to the right. Two
panels, one sentence from the paper, opposite answers, which is what "the two halves of that
sentence are not interchangeable" looks like when it is drawn.

### Exercise 3

Assert the agreement between the recomputed flag and the shipped column, and record the
residual rather than rounding it away.

#%% code
agreement = 100 * (recomputed == churn.is_core).mean()

close_to(
    agreement, 99.87, 0.02,
    "Recomputing the core flag as cumsum <= 0.8 * total reproduces the shipped is_core column "
    "on 99.87 percent of the 44,286 commits. If you got about 93.57 you used the other "
    "boundary reading and included the contributor who crosses the line. If you got about "
    "85.39, the per-project grouping is missing and the cut was computed once over all 21 "
    "projects pooled, which makes the largest project's contributors core everywhere.",
)

#%% md
<details><summary>Solution</summary>

```python
agreement = 100 * (flag_core(churn, include_crosser=False) == churn.is_core).mean()
```

The 0.13 percent that remains is the tie problem, not a coding error, and it is the right
thing to report. A replication that lands on 99.87 percent and says so is more useful than one
that reaches 100 percent by adding a tie-break the original never had.

</details>

## The one-click version

`scripts/core_contributors.py` runs both rules over a commit table and reports how far apart
they land. Expect its flag column to agree with the shipped one to the commit, and expect the
crosser-included column to be the odd one out by a few thousand rows.

#%% code
from scripts.core_contributors import flag

flagged = flag(churn)
flagged["is_core_study_rule"] = recomputed
flagged["is_core_crosser_in"] = flag_core(churn, include_crosser=True)
flagged.to_csv("../data/derived/09-commits-core-flagged.csv", index=False)

print(f"wrote {len(flagged):,} commits with four core columns to "
      f"../data/derived/09-commits-core-flagged.csv")
print(f"shipped {int(churn.is_core.sum()):,} | study rule {int(recomputed.sum()):,} | "
      f"script flag() {int(flagged.is_core_recomputed.sum()):,} | "
      f"crosser included {int(flagged.is_core_crosser_in.sum()):,}")

#%% md
Three of those four totals are identical and the fourth is not. The shipped column, the rule
recomputed in this notebook and the script's own `flag()` all land on 33,405 commits; the
crosser-included reading lands on 36,251. That is 2,846 extra rows, 6.4 percent of the file,
which is the same disagreement the 99.87 against 93.57 comparison measured from the other end.
The two figures are not the same arithmetic and should not be quoted as though they were: 6.30
is the drop in agreement with the shipped column, 6.4 is the share of the file the wider rule
adds. Either way, one comparison operator moves it.

From a terminal:

```
python scripts/core_contributors.py
python scripts/core_contributors.py --rule top20
python scripts/core_contributors.py --threshold 0.7
```

`--threshold 0.7` is there because 0.80 is a convention, not a measurement. Nothing in any
project's data marks 80 percent as the place where core work stops and casual work starts.

### If you see this

```
KeyError: 'is_core'
```

you passed the `RQ2` table to something expecting the churn table's schema. The trap is that
`contributor` exists in both files, so the column that would have caught the mistake early does
not, and the failure arrives at whichever line first asks for the core flag. Churn calls it
`is_core`; `RQ2` calls it `core_contributor`. `RQ2` also stores `Name <email>` where churn
stores a bare username, so a bot rule tuned on one behaves differently on the other and does not
raise anything at all while doing it.

## One word, chosen carefully

The paper measures join rates, leave rates, and the ratio between them. The word for that is
retention. It is not turnover, which is a different construct with a different definition, and
writing it would claim a measurement the study did not make.

The same discipline applies to everything in this notebook. "Core contributor" is not a property
of a person that the data reveals. It is the output of a rule, and this notebook has now
produced three different answers for the same 21 projects, 33,405 core commits under the study's
boundary, 36,251 under the other one, and a different set again under the headcount clause.
When you report a core contributor count, report the rule beside it.

## Where this goes

Two cleaning steps and one definition, and each of the three moved the headline number on its
own. The bots were never removed, the duplicate identities were never merged, and the
definition in the prose is not the definition in the code.

None of that makes the paper's findings wrong. It makes them conditional, and the condition is
recoverable, which is the difference between a study you can build on and one you cannot.

Notebook 10 takes these flags into the time series the paper builds from them.

#%% md
## References

[1] M. Ouf, S. Noei, Z. Van Iterson, M. Guizani, and Y. Zou, "An Empirical Analysis of
Community and Coding Patterns in OSS4SG vs. Conventional OSS," in *Proc. 48th Int. Conf.
Software Engineering (ICSE)*, 2026. Replication package:
https://doi.org/10.5281/zenodo.16337983

[2] J. Zhu and J. Wei, "An Empirical Study of Multiple Names and Email Addresses in OSS Version
Control Repositories," in *Proc. 16th IEEE/ACM Int. Conf. Mining Software Repositories (MSR)*,
2019, pp. 409-420. The paper's reference 60.

[3] S. Amreen, A. Mockus, R. Zaretzki, C. Bogart, and Y. Zhang, "ALFAA: Active Learning
Fingerprint based Anti-Aliasing for correcting developer identity errors in version control
systems," *Empirical Software Engineering*, vol. 25, no. 2, pp. 1136-1167, 2020. Cited as
the paper's reference 5.

[4] W. H. Kruskal and W. A. Wallis, "Use of Ranks in One-Criterion Variance Analysis," *Journal
of the American Statistical Association*, vol. 47, no. 260, pp. 583-621, 1952. Description
follows the NIST/SEMATECH e-Handbook of Statistical Methods, section 1.3.5.4. [Online].
Available: https://www.itl.nist.gov/div898/handbook/prc/section4/prc41.htm

[5] D. G. Altman and J. M. Bland, "Statistics Notes: Absence of Evidence is Not Evidence of
Absence," *BMJ*, vol. 311, p. 485, 1995. https://doi.org/10.1136/bmj.311.7003.485

[6] F. Ferreira, L. L. Silva, and M. T. Valente, "Turnover in Open-Source Projects: The Case of
Core Developers," in *Proc. XXXIV Brazilian Symp. Software Engineering (SBES)*, 2020, pp.
447-456. doi: 10.1145/3422392.3422433. Author copy: [Online]. Available:
https://homepages.dcc.ufmg.br/~mtov/pub/2020-sbes.pdf The operational definition quoted here is
Section 2.1 of that paper.

[7] M. O. Lorenz, "Methods of Measuring the Concentration of Wealth," *Publications of the
American Statistical Association*, vol. 9, no. 70, pp. 209-219, 1905.

[8] World Bank, "Gini index," indicator `SI.POV.GINI`, metadata. [Online]. Available:
https://esgdata.worldbank.org/data/indicators?lang=en&ind=SI.POV.GINI The wording of the Lorenz
curve definition used above follows this entry.
