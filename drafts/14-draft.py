#%% md
# 14. Redo RQ1 and RQ2

Thirteen notebooks built the parts. This one runs them end to end and puts the result beside
the published paper, one row per quantity, with a verdict on each.

No analysis is rewritten here. Every stage calls the module in `scripts/` that the earlier
notebooks took apart, so the code below is mostly loading, calling and recording. The teaching
already happened; what is new is watching the parts connect and seeing what survives the trip.

The output is a table of eighteen quantities, and the verdict column is the point of the
notebook. The rows that end up disagreeing with the paper are the reason it exists.

#%% code
import sys

sys.path.insert(0, "..")

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import f_oneway

from tutorial.style import CASUAL, MUTED, INK, apply_style, label_bars, finish, savefig
from tutorial.checks import check, close_to

apply_style()
pd.set_option("display.max_colwidth", 42)
print("ready")

#%% md
## Three verdicts, defined before any number is computed

Defining the verdict classes after seeing the results is how a reproduction turns into a
defence of the original. So they are defined now.

**match** means the two numbers agree to the precision the paper printed. The paper writes
`60%`; this series computes 59.7%; rounded to the printed precision those are the same number.

**near, with a named cause** means the numbers differ, the difference is small, and there is a
specific documented reason recorded in `BUILD_LOG.md` under an identifier such as X19. A
near-match without a named cause is not a near-match. It is a disagreement that has not been
investigated yet.

**disagrees** means the numbers are different and no reason available here accounts for it.
Two rows below carry this verdict. Neither is rounded, softened, or moved into the "near"
column, because a reproduction that reports only matches has established nothing.

Predict, before running anything: of the eighteen quantities in the final table, how many do
you expect to come out as an exact match? Write the number down.

#%% code
results = []


def record(quantity, ours, paper, verdict, cause=""):
    """Add one row to the comparison table, and refuse a row with no verdict."""
    assert verdict in {"match", "near", "disagrees"}, f"unknown verdict: {verdict!r}"
    results.append({"quantity": quantity, "this series": ours,
                    "paper": paper, "verdict": verdict, "cause": cause})


print("comparison table ready, 0 rows so far")

#%% md
### If you see this

```
AssertionError: unknown verdict: 'matches'
```

the verdict argument was not one of the three names. `record` compares against the exact set
`{"match", "near", "disagrees"}`, so a plural, a capital letter or a synonym such as `agrees`
fails on the spot rather than eighteen rows later. The message quotes the string it received,
which is usually enough to see the typo without opening the function.

#%% md
## Stage 1: the catalogue

The study starts from 1,039 candidate projects, shipped as four CSV files split by ecosystem
and by activity state in the replication package [2]. `load_catalogue` reads all four and tags
every row.

Table 1 of the paper opens with 1,039 projects, 422 of them OSS4SG and 617 conventional OSS
[1]. Expect those three numbers exactly.

### If you see this

```
ModuleNotFoundError: No module named 'scripts'
```

the first cell of this notebook has not run. `scripts/` sits one level above `notebooks/`, so
nothing inside it is importable until `sys.path.insert(0, "..")` has executed in this kernel.
Restarting the kernel and jumping straight to a later stage produces this every time, because
each stage imports its own module. Run the cell at the top, then come back.

#%% code
from scripts.filter_projects import load_catalogue, apply_filters

catalogue = load_catalogue()
n_total = len(catalogue)
n_sg = int((catalogue.category == "OSS4SG").sum())
n_oss = int((catalogue.category == "OSS").sum())

print(f"{n_total:,} projects: {n_sg} OSS4SG, {n_oss} conventional OSS")
record("Initial catalogue", f"{n_total:,} ({n_sg}/{n_oss})", "1,039 (422/617)", "match")

#%% md
## Stage 2: filtering

Five criteria, applied in order: at least 10 contributors, at least 500 commits, at least 50
closed pull requests, activity within the year before the cutoff, and a lifespan of at least
365 days.

The contributor test reads `numAuthenticatedContributors` rather than `numContributors`. That
is what the study's own scraper does, and it is the choice that brings the per-step removals
within five projects of the published ones instead of within sixty four. Notebook 08 works
through why.

Expect 284 survivors, 194 OSS4SG and 90 conventional OSS, against the paper's 289 (198/91).

#%% code
survivors, removals = apply_filters(catalogue)

s_sg = int((survivors.category == "OSS4SG").sum())
s_oss = int((survivors.category == "OSS").sum())
contributor_removals = int(removals.loc[removals.step == "contributors", "removed_total"].iloc[0])

print(removals.to_string(index=False))
print(f"\nremaining: {len(survivors)} ({s_sg} OSS4SG, {s_oss} OSS)")

#%% code
record("After filtering", f"{len(survivors)} ({s_sg}/{s_oss})", "289 (198/91)", "near", "X25")
record("Table 1 contributor removals", contributor_removals, "517", "near", "X25")
print(f"{len(results)} rows recorded")

#%% md
### Why 284 and not 289

The gap has a named cause and it is worth more than the five projects it costs.

The study's activity test computes `datetime.now() - timedelta(days=365)` at the moment it
runs. The answer therefore depends on the day the script was executed. The shipped
`Active`/`Inactive` split was frozen in February 2025 and the paper's Table 1 came from an
earlier run, so the two disagree by 5 projects on the activity step and by 5 on the total.
`BUILD_LOG.md` records this as X25.

A filter that reads the clock cannot be reproduced by anyone, including its authors. Pinning
the cutoff to an explicit date, which `filter_projects.py` does with `--cutoff`, costs one
argument and removes the problem entirely. This is the single clearest argument in the series
for why a reproducible study fixes its dates in the code.

## Stage 3: core contributors

The paper defines core contributors as the top 20 percent of a project's contributors who were
responsible for 80 percent of its total commits [1]. That sentence names two rules and assumes
they pick the same people.

`scripts/core_contributors.py` implements both so the assumption can be tested. The commit
table holds 44,286 commits over 21 projects. Expect the two rules to disagree on all 21.

#%% code
from scripts.core_contributors import flag, compare_rules, core_by_commit_share

commits = pd.read_csv("../data/sample/commits_with_churn.csv")
comparison = compare_rules(commits)

print(f"{len(commits):,} commits over {commits.project.nunique()} projects")
print(f"the two rules pick different numbers in "
      f"{int((comparison.difference != 0).sum())} of {len(comparison)} projects")
print(comparison.head(4).to_string(index=False))

#%% md
On `square_okhttp` the commit-share rule names 3 core contributors and the headcount rule names
51, and they agree on 3. Seventeen times as many people, from one sentence read two ways.

The study's own code implements the commit-share half, so that is what this notebook carries
forward. Every downstream number depends on that reading, and the paper does not say which half
it meant.

#%% code
flagged = flag(commits, rule="commit_share", threshold=0.80)
core_share_80 = flagged.is_core_recomputed.mean() * 100
disagree = flagged.is_core != flagged.is_core_recomputed

print(f"{int(flagged.is_core_recomputed.sum()):,} of {len(flagged):,} commits "
      f"flagged core ({core_share_80:.2f}%)")
print(f"shipped is_core column: {flagged.is_core.mean() * 100:.2f}%")
print(f"the two agree on {(~disagree).mean() * 100:.2f}% of commits, and differ in "
      f"{flagged.loc[disagree, 'project'].nunique()} of {flagged.project.nunique()} projects")
print(f"  shipped casual, recomputed core: {int((disagree & flagged.is_core_recomputed).sum()):,}")
print(f"  shipped core, recomputed casual: {int((disagree & flagged.is_core).sum()):,}")

#%% md
The recomputation lands on the shipped `is_core` column for 99.87 percent of the 44,286
commits. The 0.13 percent that differ split evenly: 28 commits the shipped column calls casual
and this recomputation calls core, and 28 the other way. Neither set contains the other, so
there is no systematic direction to the residue, and it touches 2 of the 21 projects.

That balance is what a boundary choice looks like when it has been made correctly.
`core_by_commit_share` compares the running total against the target after adding each
contributor, which excludes the person who crosses 80 percent. Including that person instead,
which the function will do on request with `include_crosser=True`, drops the agreement to
93.57 percent and turns the residue into 2,846 one-directional commits with none coming back
the other way. A lopsided residue is the signature of the wrong boundary; a symmetric one of
this size is not.

#%% md
## Stage 4: join rates, leave rates, and retention

A contributor joins a project in the three-month window holding their first commit and leaves
after five months of silence. Per-project averages of both rates ship in
`data/sample/join_leave_*.csv`, one file per life stage.

The retention ratio is `(J - L) / (J + L)`, bounded between -1 and +1, zero when arrivals
balance departures.

The paper reports early-stage retention as 8 percent for OSS4SG and 3 percent for conventional
OSS without naming the statistic. Expect medians of 8.48 and 2.94.

#%% code
from scripts.join_leave import load, retention_ratio, classify, summarise

early = load("early")
early["retention_ratio"] = retention_ratio(early)

med = early.groupby("ecosystem")["retention_ratio"].median() * 100
print(early.groupby("ecosystem")["retention_ratio"].describe()[["count", "50%", "mean"]].round(4))
print(f"\nOSS4SG median {med['OSS4SG']:.2f}%    OSS median {med['OSS']:.2f}%")

#%% code
record("Early OSS4SG retention, median", f"{med['OSS4SG']:.2f}%", "8%", "match")
record("Early OSS retention, median", f"{med['OSS']:.2f}%", "3%", "match")
print(f"{len(results)} rows recorded")

#%% md
8.48 percent and 2.94 percent. Rounded to the whole numbers the paper prints, 8 and 3.

The statistic is the median and not the mean, and the difference is not cosmetic: the OSS means
are 9.35 and 5.54, so a reader who assumed "mean" would find the OSS figure nearly twice what
the paper reports and conclude the reproduction failed. `BUILD_LOG.md` records the ambiguity as
X30. Naming the statistic costs four characters in a sentence.

## Stage 5: the four quadrants

Split projects at the median join rate and the median leave rate and four profiles fall out.
Low join and low leave is Stable. High join and high leave is Unstable. High join and low leave
is Attractive. Low join and high leave is Unattractive.

Sticky means low leave, so Stable or Attractive. Magnetic means high join, so Unstable or
Attractive.

The split uses one global median pair rather than a median pair per ecosystem. The paper's text
says per category; per-category medians reproduce none of the published percentages and a
single global pair reproduces all four within 2.8 points, so notebook 10 takes the global
reading and this notebook follows it.

Expect OSS4SG Stable near 60 percent and OSS Unstable near 74.

#%% code
all_stages = load("all")
all_stages["retention_ratio"] = retention_ratio(all_stages)
quadrants = summarise(classify(all_stages, thresholds="global"))

print(f"{len(all_stages)} projects in join_leave_all_stages.csv")
print(quadrants.to_string(index=False))

#%% code
row_sg = quadrants[quadrants.ecosystem == "OSS4SG"].iloc[0]
row_oss = quadrants[quadrants.ecosystem == "OSS"].iloc[0]

record("OSS4SG Stable", f"{row_sg.Stable}%", "60%", "match")
record("OSS4SG sticky", f"{row_sg.sticky}%", "63.4%", "near", "X19")
record("OSS Unstable", f"{row_oss.Unstable}%", "74%", "near", "X19")
record("OSS magnetic", f"{row_oss.magnetic}%", "75.4%", "near", "X19")
print(f"{len(results)} rows recorded")

#%% md
### Why only one of the four lands on the printed number

OSS4SG Stable comes out at 59.7 against a printed 60, which is the same number at the precision
the paper used. The other three miss: sticky by 0.2 points, Unstable by 2.8, magnetic by 1.4.

One cause covers all three. `join_leave_all_stages.csv` covers 217 projects, 144 OSS4SG and 73
conventional OSS. The paper analyses 289, 198 and 91. Both groups in the file this notebook
reads are short of the groups the paper reported on, the OSS side by 18 projects and the OSS4SG
side by 54, and a denominator that small moves a percentage by more than a rounding step.
`BUILD_LOG.md` records this as X19.

The sticky row is the one worth pausing on, because 0.2 points is close enough to be waved
through. It cannot be. With 144 projects in the denominator, the reachable percentages step by
0.69 points: 91 projects give 63.19 percent and 92 give 63.89. There is no count of projects
out of 144 that prints as 63.4, under this threshold rule or any other. So the row gets `near`
with X19 named against it, the same verdict its two siblings carry for the same reason, rather
than a `match` bought by rounding a tenth of a point away.

A named cause is what separates "near" from "disagrees". It is not an explanation of the
direction of any of the three gaps, and this notebook does not claim it is.

## Stage 6: Mann-Whitney with a Bonferroni correction

The paper compares 23 metrics between the two ecosystems. Testing 23 hypotheses at the usual
0.05 makes roughly one false positive expected by chance alone, so the threshold is divided by
the number of comparisons. `run_tests` puts every metric through `scipy.stats.mannwhitneyu`,
the rank-based test that makes no assumption about the shape of either distribution [6].

Expect 0.05 / 23 = 0.002174, which the paper rounds to 0.0022.

#%% code
from scripts.stats_tests import bonferroni_alpha, run as run_tests, N_COMPARISONS, FAMILY_ALPHA

alpha = bonferroni_alpha()
print(f"{FAMILY_ALPHA} / {N_COMPARISONS} = {alpha:.6f}")

table3 = run_tests()
print(table3[["metric", "median_oss4sg", "median_oss", "p", "significant", "effect"]]
      .to_string(index=False, float_format=lambda v: f"{v:.4f}"))

#%% code
record("Bonferroni alpha", f"{alpha:.6f}", "0.0022", "match")
print(f"{len(results)} rows recorded")

#%% md
Core Contributor Count is the row that carries the paper's community argument: a median of 4
core contributors in OSS4SG against 3 in conventional OSS, significant under the corrected
threshold, with a small effect size by Cliff's delta, the ordinal statistic that counts how
often a value from one group beats one from the other [3].

The `ratio_minus_1` column is not comparable to the paper's last column and this notebook does
not record it. The paper divides every metric by the project's source code character count
before comparing, so its ratios describe normalised quantities and these describe raw ones.
Notebook 11 shows both.

## Stage 7: ranking the six groups

Scott-Knott takes a set of groups, sorts them by mean, and splits the sorted list at the point
that maximises the between-group F statistic, recursing while the split stays significant.
Groups that survive in the same partition are declared indistinguishable. What runs below is
the plain test. Notebook 12 works through the ESD variant, which adds a normality correction
before the split and an effect-size merge after it [4].

The six groups are the two ecosystems crossed with the three life stages. Expect four distinct
ranks over six groups, in the pattern 4 / 3 / 2 / 2 / 1 / 1 reading from the highest retention
down.

#%% code
def scott_knott(frame, alpha=0.05):
    """Rank groups by mean, splitting while the best split stays significant."""
    order = frame.groupby("group")["value"].mean().sort_values().index.tolist()
    values = {g: frame.loc[frame.group == g, "value"].values for g in order}

    def split(cluster):
        if len(cluster) <= 1:
            return [cluster]
        best, best_f = None, -np.inf
        for i in range(1, len(cluster)):
            left = np.concatenate([values[g] for g in cluster[:i]])
            right = np.concatenate([values[g] for g in cluster[i:]])
            f_stat, _ = f_oneway(left, right)
            if f_stat > best_f:
                best_f, best = f_stat, i
        left = np.concatenate([values[g] for g in cluster[:best]])
        right = np.concatenate([values[g] for g in cluster[best:]])
        _, p = f_oneway(left, right)
        return split(cluster[:best]) + split(cluster[best:]) if p < alpha else [cluster]

    return {g: rank for rank, group in enumerate(split(order), 1) for g in group}

print("scott_knott defined")

#%% code
rows = []
for stage in ("early", "mid", "late"):
    frame = load(stage)
    frame["retention_ratio"] = retention_ratio(frame)
    for eco in ("oss4sg", "oss"):
        name = "OSS4SG" if eco == "oss4sg" else "OSS"
        for value in frame.loc[frame.ecosystem == name, "retention_ratio"].dropna():
            rows.append((f"{stage}_{eco}", value))

six = pd.DataFrame(rows, columns=["group", "value"])
ranks = scott_knott(six)
ordered = six.groupby("group")["value"].mean().sort_values(ascending=False)

for group, mean in ordered.items():
    print(f"  {group:<14} rank {ranks[group]}   mean {mean * 100:>7.3f}%")

#%% code
pattern = "/".join(str(ranks[g]) for g in ordered.index)
top_group = ordered.index[0]

record("Scott-Knott, early OSS4SG", f"rank {ranks[top_group]}, highest",
       "cluster 4, highest", "match")
record("Scott-Knott, six groups", pattern, "4/3/2/2/1/1", "match")
print(f"pattern {pattern}, {len(set(ranks.values()))} distinct ranks")

#%% md
Early-stage OSS4SG sits alone at the top. Early-stage conventional OSS sits alone below it. Mid
and late conventional OSS share a rank, and mid and late OSS4SG share the bottom one.

The last part is the one to stop on. OSS4SG projects rank highest of all six groups early and
lowest of all six late. The retention advantage this paper is about is an early-stage
advantage, and the ranking says so in a way the headline does not.

## Stage 8: clustering core contributor behaviour

The paper clusters projects by the shape of their core development ratio over time and reports
four behaviour patterns. `data/sample/colab_derived/cluster_distribution.csv` holds the project
counts behind Table 4, with cluster 0 as Low Core Activity, 1 as Increasing Core Activity, 2 as
High Constant Core and 3 as Declining Core Activity.

Expect the late stage to match the paper on every cell: 55 percent of late OSS4SG projects in
High Constant Core against 25 percent of conventional OSS, and 0 percent of OSS4SG in Declining
against 50 percent.

#%% code
LABELS = {0: "Low Core Activity", 1: "Increasing Core Activity",
          2: "High Constant Core", 3: "Declining Core Activity"}

dist = pd.read_csv("../data/sample/colab_derived/cluster_distribution.csv")
late = dist[dist.stage == "late"].copy()
late["label"] = late.cluster.map(LABELS)
late["OSS4SG %"] = (late.OSS4SG / late.OSS4SG.sum() * 100).round(1)
late["OSS %"] = (late.OSS / late.OSS.sum() * 100).round(1)

print(f"late stage: {late.OSS4SG.sum()} OSS4SG projects, {late.OSS.sum()} conventional OSS")
print(late[["label", "OSS4SG", "OSS4SG %", "OSS", "OSS %"]].to_string(index=False))

#%% code
hcc = late[late.cluster == 2].iloc[0]
dec = late[late.cluster == 3].iloc[0]

record("Late High Constant Core, OSS4SG", f"{hcc['OSS4SG %']}%", "55%", "match")
record("Late High Constant Core, OSS", f"{hcc['OSS %']}%", "25%", "match")
record("Late Declining, OSS4SG", f"{dec['OSS4SG %']}%", "0%", "match")
record("Late Declining, OSS", f"{dec['OSS %']}%", "50%", "match")
print(f"{len(results)} rows recorded")

#%% md
Four cells, four matches, and the substantive finding of RQ2 is in them. Late in life, more
than half of the OSS4SG projects still have core contributors carrying a constant share of the
work, and not one of them is in the declining pattern. Half the conventional OSS projects are.

The clustering quality is a different story.

#%% code
elbow = pd.read_csv("../data/sample/colab_derived/elbow_scores.csv")
silhouette_k4 = float(elbow.loc[elbow.k == 4, "silhouette"].iloc[0])

print(elbow.head(4).to_string(index=False))
print(f"\nsilhouette at k=4: {silhouette_k4}")
record("Clustering silhouette at k=4", f"{silhouette_k4}", "0.404", "disagrees", "X20")

#%% md
### Disagreement 1: the silhouette score

The paper states a silhouette score of 0.404 at K = 4 [1]. The shipped sweep gives 0.2637 at
k = 4.

0.404 appears nowhere in that file. The closest value in it is 0.4312, and that is at k = 2, a
different number of clusters. The file also carries an `inertia` column, which Soft-DTW k-means
does not produce, so the sweep on disk is the plain Euclidean k-means path rather than the
Soft-DTW path the paper describes.

That is as far as the evidence goes. Two candidate explanations fit it, a different algorithm
and a different k, and nothing available here chooses between them. `BUILD_LOG.md` records it
as X20. This notebook reports 0.2637 and does not assert 0.404.

A silhouette of 0.26 is weak separation. The score compares each point's mean distance to its
own cluster against its mean distance to the nearest other one [5], so 0.26 says the two
distances are close. The four clusters are still usable as a description,
and the Table 4 percentages above still reproduce, but the claim that the data points fit their
assigned clusters well is not supported by the file that ships with it.

#%% code
weekly = pd.read_csv("../data/sample/colab_derived/weekly_core_ratio.csv")
oss_weeks = weekly[weekly.category == "OSS"]
above_half = int((oss_weeks.core_ratio > 0.5).sum())
pct_weeks = above_half / len(oss_weeks) * 100

for category, group in weekly.groupby("category"):
    print(f"{category:<7} {int((group.core_ratio > 0.5).sum())}/{len(group)} weeks above 0.5, "
          f"mean {group.core_ratio.mean():.4f}, median {group.core_ratio.median():.4f}")

record("OSS weeks with core churn above 50%", f"{pct_weeks:.0f}% of weeks",
       "under 50% most of the year", "disagrees", "X21")

#%% md
### Disagreement 2: the annual core churn pattern

The paper's Figure 5 claim is that OSS4SG projects consistently maintain a core code churn
above 50 percent while conventional OSS falls under 50 percent most of the year [1].

The OSS4SG half holds: 48 of 53 weeks above 0.5, mean 0.7062.

The conventional OSS half does not. Conventional OSS is above 0.5 in 33 of 53 weeks, 62 percent
of the year, with a mean of 0.5585 and a median of 0.5800. The file says conventional OSS is
above 50 percent most of the year, which is the opposite of the published sentence.

`BUILD_LOG.md` records this as X21, and notes a second independent computation on a different
project sample that also puts conventional OSS above 0.5 in most weeks. Two computations
disagreeing with the sentence in the same direction is not a rounding question.

Both halves of the claim came from one figure. One half reproduced.

## Stage 9: the two collection scripts

The eight stages above all read files that are already on disk. The two scripts that put them
there are exercised below so that every module in `scripts/` runs at least once in this
notebook.

`collect_github_data.py` reads from `data/cache/` when there is no token and says so in one
line. `extract_commits.py` reads a clone if one exists and otherwise parses the committed log
transcript from notebook 06. Neither needs the network.

#%% code
from pathlib import Path
from scripts.collect_github_data import collect
from scripts.extract_commits import RECORD_SEP, FIELD_SEP, FIELDS, enrich, read_log

collected = collect(["chaynHQ/little-window"], quiet=True)
print(collected.to_string(index=False))

#%% code
clone_path = Path("../data/cache/repos/chaynHQ__little-window")

if clone_path.exists():
    little_window = enrich(read_log(clone_path), "chaynHQ/little-window")
else:
    text = Path("../data/sample/little-window-git-log.txt").read_text(encoding="utf-8")
    heads = [r.strip("\n").partition("\n")[0].split(FIELD_SEP)
             for r in text.split(RECORD_SEP) if r.strip()]
    little_window = enrich(
        pd.DataFrame([dict(zip(FIELDS, h)) for h in heads if len(h) == len(FIELDS)]),
        "chaynHQ/little-window")

print(f"{len(little_window)} commits, {int(little_window.is_merge.sum())} merges, "
      f"{int(little_window.is_bot.sum())} bot commits")

#%% md
Both scripts reported `cache` or read a local clone, so this notebook has now run every stage
of the pipeline with the network unplugged. That is worth one sentence rather than a
celebration: a reproduction that only works while a remote server is up and a token is valid
has a dependency the reader cannot inspect.

The six modules in `scripts/` have each been called at least once above. Nothing in this
notebook re-implemented an analysis; the numbers below came out of the same functions the
earlier notebooks built and tested.

#%% md
## The comparison table

Eighteen quantities, every one of them computed by a cell above rather than copied from
anywhere.

Read the verdict column before the numbers.

#%% code
comparison_table = pd.DataFrame(results)
comparison_table.index = range(1, len(comparison_table) + 1)

print(comparison_table.to_string())

#%% code
tally = comparison_table.verdict.value_counts()

for verdict in ("match", "near", "disagrees"):
    print(f"{verdict:<10} {int(tally.get(verdict, 0)):>2} of {len(comparison_table)}")

#%% md
Eleven matches, five near-matches with X19 and X25 named against them, and two disagreements.

Compare that against the number you predicted at the top. Most people writing down a prediction
before a reproduction pick either "all of them" or "almost none", and the interesting answer is
neither.

The figure below draws the same three counts, because a verdict distribution is the summary of
a reproduction and it belongs on one axis. Its bars are grey rather than the green and indigo
used everywhere else in this series: those two colours mean OSS4SG and conventional OSS, and a
verdict is not an ecosystem. The ramp runs light to dark towards `disagrees`, which is the
column a reader should land on.

#%% code
counts = [int(tally.get(v, 0)) for v in ("match", "near", "disagrees")]
names = ["match", "near,\nnamed cause", "disagrees"]

fig, ax = plt.subplots(figsize=(6.5, 4))
ax.bar(names, counts, color=[CASUAL, MUTED, INK], width=0.55)
label_bars(ax)
ax.set_ylim(0, max(counts) * 1.2)
finish(ax, title="Reproduction outcome across eighteen published quantities",
       xlabel="Verdict", ylabel="Quantities")
savefig(fig, "../figures/14-reproduction-verdicts.png")

#%% md
### Exercise 1

Every row in that table needs a verdict. A blank one is not a neutral row: it is a quantity
somebody computed, looked at, and declined to judge.

Count the rows whose verdict cell is empty or missing and put the count in `missing_verdicts`.

#%% code
missing_verdicts = int(comparison_table.verdict.isna().sum()
                       + (comparison_table.verdict.astype(str).str.strip() == "").sum())

check(
    missing_verdicts == 0,
    "Every row needs a verdict. A non-zero count means a call to record() left the verdict "
    "argument off, which the assertion inside record() should have caught first. Check that "
    "each record() call passes one of 'match', 'near' or 'disagrees'.",
)

#%% md
<details><summary>Solution</summary>

```python
missing_verdicts = int(comparison_table.verdict.isna().sum()
                       + (comparison_table.verdict.astype(str).str.strip() == "").sum())
```

Two tests rather than one, because a missing value and an empty string are different things in
pandas and only the first is caught by `isna()`. A verdict column read back from a CSV will
give you `NaN`; one built in memory from a forgotten argument will give you `""`.

Zero, here, because `record` refuses a row whose verdict is not one of the three names. Putting
that assertion inside the function rather than in the exercise is the difference between
catching the mistake where it happened and catching it eighteen rows later.

</details>

### Predict before you run, then Exercise 2

Core contributors were flagged with an 80 percent commit-share threshold. Lower it to 70
percent and fewer contributors are needed to reach the target, so the core gets smaller.

Predict two things before running the cell. First, by roughly what fraction does the number of
core contributors fall? Second, by how many percentage points does the share of commits
attributed to core contributors fall? Both fall. The gap between how far each one falls is the
reason the threshold is worth arguing about.

Compute both at 0.80 and at 0.70. Put the two core-contributor counts in `core_80` and
`core_70`.

#%% code
def count_core(frame, threshold):
    return sum(len(core_by_commit_share(g.contributor.value_counts(), threshold))
               for _, g in frame.groupby("project"))

core_80 = count_core(commits, 0.80)
core_70 = count_core(commits, 0.70)
share_70 = flag(commits, threshold=0.70).is_core_recomputed.mean() * 100

print(f"threshold 0.80: {core_80} core contributors, {core_share_80:.2f}% of commits")
print(f"threshold 0.70: {core_70} core contributors, {share_70:.2f}% of commits")

check(
    core_70 < core_80,
    "Lowering the threshold should shrink the core, because fewer contributors are needed to "
    "reach 70% of a project's commits than 80%. If the two counts are identical, the threshold "
    "was not passed through: check that count_core forwards its argument to "
    "core_by_commit_share rather than letting the DEFAULT_THRESHOLD of 0.80 apply.",
)

#%% md
<details><summary>Solution</summary>

```python
core_80 = count_core(commits, 0.80)
core_70 = count_core(commits, 0.70)
```

183 core contributors at 0.80, 113 at 0.70, and the commit share falls from 75.43 percent to
60.03 percent. The core loses 38.3 percent of its members, well over a third, while the share
of the work it accounts for falls by 15.4 points. That is the asymmetry to notice: the
contributors the lower threshold drops were the ones doing least, so the count moves further
than the work does. All of it follows from a ten point change in a threshold the paper states
as a rule of thumb carried over from prior work.

Every RQ2 number in this notebook rests on that threshold. None of them is reported with a
sensitivity analysis, in the paper or here, and that is a gap rather than a criticism of either.

</details>

### Exercise 3

The last check is on this notebook rather than on the paper.

Both disagreeing rows must still read `disagrees` after everything above has run. Turning a
disagreement into a match by rounding, by re-scoping, or by quietly dropping the row is the
failure mode this whole series exists to prevent, and it is easier to do by accident than most
people expect.

Put the number of rows with the `disagrees` verdict in `n_disagreements`.

#%% code
disagreeing = comparison_table[comparison_table.verdict == "disagrees"]
n_disagreements = len(disagreeing)

print(disagreeing[["quantity", "this series", "paper", "cause"]].to_string(index=False))
check(
    n_disagreements == 2,
    "Two rows should disagree: the clustering silhouette (X20) and the annual core churn "
    "pattern for conventional OSS (X21). If you got 0, a verdict was changed to make the table "
    "look better, which is the one outcome this series treats as a failure. If you got more "
    "than 2, a near-match lost its named cause and should be investigated rather than "
    "reclassified.",
)

#%% md
<details><summary>Solution</summary>

```python
disagreeing = comparison_table[comparison_table.verdict == "disagrees"]
n_disagreements = len(disagreeing)
```

Two, and they are the two the notebook argued for in Stage 8. The assertion is worth keeping in
place if you extend this table with quantities of your own, because it fails loudly the first
time a row's verdict is edited rather than investigated.

Note what the check does not do. It does not verify that the two disagreements are the right
ones, only that two exist. A stronger version would name them, and writing that version is a
reasonable next thing to do with this notebook.

</details>

## What this study establishes

Not a recap. The question this notebook makes answerable.

OSS4SG projects in this sample retain contributors better in the early
stage: a median retention ratio of 8.48 percent against 2.94 percent, with early-stage
OSS4SG ranked alone at the top of all six groups by Scott-Knott. Their core contributors carry
more of the work and keep carrying it: 55 percent of late-stage OSS4SG projects sit in High
Constant Core against 25 percent of conventional OSS, and none at all are in the declining
pattern against half of the conventional projects. And the two ecosystems separate cleanly
rather than blurring, with four distinct Scott-Knott ranks across six groups and large effect
sizes on every popularity metric under a corrected significance threshold.

**It does not establish that a social mission causes any of it.** Every project was observed
once, at one moment, with no intervention and no ordering between a project's mission and its
outcomes. Nothing in that design distinguishes "a social mission retains contributors" from
"the kind of project that attracts committed contributors also tends to have a social mission",
and no amount of statistical significance changes that. Nothing in this notebook rules the
second reading out, because nothing in the data could. A reader who takes the retention gap as
an argument for adding a mission statement to a project has read a causal claim into a
cross-sectional comparison.

**And two published claims did not reproduce.** The silhouette score of 0.404 at K = 4 is not
in the shipped sweep, which gives 0.2637 (X20). The claim that conventional OSS core churn sits
under 50 percent most of the year is contradicted by the file behind the figure, which puts it
above 50 percent in 62 percent of weeks (X21).

Neither is fatal to the paper. The silhouette describes how tidy the clusters are, not what the
clusters contain, and the Table 4 percentages that carry the actual finding reproduce to the
decimal. The churn claim is one half of one figure, and the OSS4SG half of it holds.

Both belong in any account of what this reproduction found. `BUILD_LOG.md` carries every
discrepancy this series found, each one with the file and line that produced it. The two above
are the ones that changed a published sentence.

Being able to say which parts of a paper reproduced and which did not is worth more than being
able to say that it reproduced.

## References

[1] M. Ouf, S. Noei, Z. Van Iterson, M. Guizani, and Y. Zou, "An Empirical Analysis of
Community and Coding Patterns in OSS4SG vs. Conventional OSS," in *Proc. 48th Int. Conf.
Software Engineering (ICSE)*, 2026. Replication package:
https://doi.org/10.5281/zenodo.16337983

[2] M. Ouf, S. Noei, Z. Van Iterson, M. Guizani, and Y. Zou, "Replication package for An
Empirical Analysis of Community and Coding Patterns in OSS4SG vs. Conventional OSS," Zenodo,
2025. [Online]. Available: https://doi.org/10.5281/zenodo.16337983

[3] N. Cliff, "Dominance statistics: Ordinal analyses to answer ordinal questions,"
*Psychological Bulletin*, vol. 114, no. 3, pp. 494-509, 1993.

[4] C. Tantithamthavorn, S. McIntosh, A. E. Hassan, and K. Matsumoto, "An Empirical Comparison
of Model Validation Techniques for Defect Prediction Models," *IEEE Trans. Software
Engineering*, vol. 43, no. 1, pp. 1-18, 2017.

[5] P. J. Rousseeuw, "Silhouettes: A graphical aid to the interpretation and validation of
cluster analysis," *J. Computational and Applied Mathematics*, vol. 20, pp. 53-65, 1987.

[6] SciPy developers, "scipy.stats.mannwhitneyu." [Online]. Available:
https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.mannwhitneyu.html
