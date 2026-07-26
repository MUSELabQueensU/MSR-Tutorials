#%% md
# 14. Redo RQ1 and RQ2

The thirteen preceding notebooks each examined one stage of this analysis in isolation; this
notebook runs every stage in sequence and places the result beside the published paper, one row
per quantity, with a verdict on each.

Every stage calls the module in `scripts/` that an earlier notebook covered, so the cells below
load, call and record. One cell departs from that rule and says so where it stands: the cutoff
sweep applies the five criteria inline, because `apply_filters` runs one cutoff per call and the
sweep needs nine. The output is a table of eighteen quantities, and the rows that disagree with
the paper are the reason the table exists.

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

Verdict classes defined after the results are known turn a reproduction into a defence of the
original, so they are fixed here.

**match** means the two numbers agree to the precision the paper printed. The paper writes
`60%`; this series computes 59.7%; at the printed precision those are the same number.

**near, with a named cause** means the numbers differ, the difference is small, and a specific
documented reason is recorded in `BUILD_LOG.md` under an identifier such as X19. A near-match
without a named cause is a disagreement that has not yet been investigated.

**disagrees** means the numbers differ and no reason available here accounts for the gap. Three
rows below carry this verdict. None is rounded, softened, or moved into the near column,
because a reproduction that reports only matches has established nothing.

State the number of exact matches expected among the eighteen quantities before running
anything below.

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
`{"match", "near", "disagrees"}`, so a plural, a capital letter, or a synonym such as `agrees`
fails immediately rather than eighteen rows later. The message quotes the string it received.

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
Each stage imports its own module, so restarting the kernel and resuming at a later stage
produces this error every time. Run the first cell, then return here.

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

The pipeline applies five criteria in order: at least 10 contributors, at least 500 commits, at
least 50 closed pull requests, activity within the year before the cutoff, and a lifespan of at
least 365 days.

The contributor test reads `numAuthenticatedContributors` rather than `numContributors`, which is
what the study's own scraper does and which brings the per-step removals within five projects of
the published ones instead of within sixty four. Notebook 08 establishes why.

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
record("Table 1 contributor removals", contributor_removals, "517", "disagrees")
print(f"{len(results)} rows recorded")

#%% md
### Why 284 and not 289

The study's activity test computes `datetime.now() - timedelta(days=365)` at the moment it runs,
so the answer depends on the day the script was executed, and a filter that reads the clock cannot
be reproduced by anyone, including its authors. Pinning the cutoff to an explicit date, which
`filter_projects.py` does with `--cutoff`, costs one argument and removes that problem. At the
default cutoff of 2024-10-31 the activity step removes 86 projects where the paper's Table 1
removes 81, which accounts for both gaps in the row above: 5 projects on the activity step and 5
on the total. `BUILD_LOG.md` records the clock dependency as X25.

The next move is to search for the cutoff that reproduces the paper's numbers, and the cell below
runs that search over nine dates spanning a year. It states the study's activity rule inline,
`lastContribution >= cutoff - 365 days`, so that the sweep measures the filter the study
published rather than any later reimplementation of it, and it keeps the step order of Table 1 by
applying the lifespan criterion after the activity criterion. Predict one property of the output
before running it: whether the survivor count is monotone in the cutoff, and what that implies
about what such a search can establish.

#%% code
from scripts.filter_projects import MIN_CONTRIBUTORS, MIN_COMMITS
from scripts.filter_projects import MIN_CLOSED_PRS, MIN_LIFESPAN_DAYS

pre = catalogue[(catalogue.numAuthenticatedContributors >= MIN_CONTRIBUTORS)
                & (catalogue.numCommits >= MIN_COMMITS)
                & (catalogue.numClosedPullRequests >= MIN_CLOSED_PRS)]
last = pd.to_datetime(pre["lastContribution"], format="mixed", utc=True)

for cutoff in ("2024-06-01", "2024-08-01", "2024-09-01", "2024-09-09", "2024-09-27",
               "2024-10-01", "2024-10-27", "2024-12-01", "2025-06-01"):
    active = last >= pd.Timestamp(cutoff, tz="UTC") - pd.Timedelta(days=365)
    gone, kept = pre[~active.values], pre[active.values]
    kept = kept[kept.lifespan >= MIN_LIFESPAN_DAYS]
    print(f"{cutoff}   activity row {len(gone)} / {int((gone.category == 'OSS4SG').sum())}"
          f" / {int((gone.category == 'OSS').sum())}   remaining {len(kept)}"
          f" ({int((kept.category == 'OSS4SG').sum())}/{int((kept.category == 'OSS').sum())})")

#%% md
### What the cutoff search does not establish

A cutoff between 2024-09-09 and 2024-09-27 produces the paper's activity row 81 / 56 / 25 and its
final 289 = 198 + 91. This does not identify the date the study used. The rule bounds the window
on one side only, so the survivor count is a monotone step function of the cutoff, falling from
295 at 2024-06-01 to 256 at 2025-06-01. Every total the sweep passes through is therefore
reachable by some cutoff, and finding the one that reaches 289 is solving a monotone equation
rather than recovering a parameter. A two-sided window would not repair the inference either: `lastContribution` is a
single field frozen at scrape time and carries no information about whether a project was active
on an earlier date.

The `After filtering` row keeps `near` with X25 named against it, because the clock dependency is
a documented reason for the two numbers to differ. The contributor row does not keep it. The
contributor step is the first of the five and tests only `numAuthenticatedContributors >= 10`,
which is why the cell above builds `pre` once, outside the loop, before any cutoff is chosen: the
514 projects that step removes are the same 514 at every date in the sweep, and no cutoff
argument can move the count. X25 cannot explain a number it cannot change. X24 explains why that
number is 514 rather than the
453 the plain `numContributors` column would give, which is a different question, and nothing in
`BUILD_LOG.md` accounts for the residual 3 projects between 514 and 517; it attributes them to a
catalogue difference rather than a filter difference and files them under no identifier. By the
rule stated at the top of this notebook, a near-match without a named cause is a disagreement, so
the row is recorded as one.

#%% md
## Stage 3: core contributors

The paper defines core contributors as the top 20 percent of a project's contributors who were
responsible for 80 percent of its total commits [1]. That sentence names two rules and assumes
they select the same people.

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
51, and they agree on 3. One sentence read two ways yields seventeen times as many people.

The study's own code implements the commit-share half, so that is the reading this notebook
carries forward. Every downstream number depends on it, and the paper does not state which half
was intended.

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
The recomputation agrees with the shipped `is_core` column on 99.87 percent of the 44,286
commits. The 0.13 percent that differ split evenly: 28 commits the shipped column calls casual
and this recomputation calls core, and 28 in the other direction. Neither set contains the other,
so the residue has no systematic direction, and it touches 2 of the 21 projects.

`core_by_commit_share` compares the running total against the target after adding each
contributor, which excludes the contributor who crosses 80 percent. Including that contributor
instead, which the function does on request with `include_crosser=True`, drops the agreement to
93.57 percent and turns the residue into 2,846 one-directional commits with none in the opposite
direction. A lopsided residue indicates the wrong boundary; a symmetric residue of this size does
not.

#%% md
## Stage 4: join rates, leave rates, and retention

A contributor joins a project in the three-month window holding their first commit and leaves
after five months of silence. Per-project averages of both rates ship in
`data/sample/join_leave_*.csv`, one file per life stage.

The retention ratio is `(J - L) / (J + L)`, bounded between -1 and +1, and zero when arrivals
balance departures. The formula has no value when both rates are zero, and the cell below counts
the projects in that state rather than letting pandas absorb them.

The paper reports early-stage retention as 8 percent for OSS4SG and 3 percent for conventional
OSS without naming the statistic. Expect medians of 8.48 and 2.94, and expect the `count` column
to read 144 for OSS4SG and 72 for conventional OSS.

#%% code
from scripts.join_leave import load, retention_ratio, classify, summarise

early = load("early")
early["retention_ratio"] = retention_ratio(early)
undefined_early = early.retention_ratio.isna().groupby(early.ecosystem).sum().astype(int)

med = early.groupby("ecosystem")["retention_ratio"].median() * 100
print(early.groupby("ecosystem")["retention_ratio"].describe()[["count", "50%", "mean"]].round(4))
print(f"\nundefined ratios: OSS4SG {undefined_early['OSS4SG']}, OSS {undefined_early['OSS']}, "
      f"of {len(early)} projects in the file")
print(f"OSS4SG median {med['OSS4SG']:.2f}%    OSS median {med['OSS']:.2f}%")

#%% code
record("Early OSS4SG retention, median", f"{med['OSS4SG']:.2f}%", "8%", "match")
record("Early OSS retention, median", f"{med['OSS']:.2f}%", "3%", "match")
print(f"{len(results)} rows recorded")

#%% md
8.48 percent and 2.94 percent round to the whole numbers the paper prints, 8 and 3.

The `count` column reads 72 for conventional OSS against the 73 conventional OSS projects the
file holds. `retention_ratio` divides by `Average Join Rate + Average Leave Rate`, and one
early-stage project, HandBrake, records zero for both, so its ratio is 0 divided by 0 and pandas
returns `NaN`. Every reduction applied above, `describe`, `median` and `mean`, skips it without
saying so, which is why the count is printed alongside them. The same state occurs 11 times in
the mid-stage file and 3 times in the late-stage file: 15 of the 435 project-stage rows across
the three files carry no ratio. A project with no measured arrivals and no measured departures
has arrivals and departures in balance, which is what a ratio of 0 encodes, so dropping the row
is a choice rather than a necessity. Stage 7 measures what that choice costs.

The statistic is the median rather than the mean, and the distinction is not cosmetic: the OSS
means are 9.35 and 5.54, so a reader assuming the mean would find the OSS figure nearly twice
what the paper reports and conclude that the reproduction had failed. `BUILD_LOG.md` records the
ambiguity as X30.

## Stage 5: the four quadrants

Splitting projects at the median join rate and the median leave rate yields four profiles. Low
join and low leave is Stable. High join and high leave is Unstable. High join and low leave is
Attractive. Low join and high leave is Unattractive. Sticky means low leave, so Stable or
Attractive; magnetic means high join, so Unstable or Attractive.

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

The sticky row is the one at risk of being waved through. With 144 projects in the denominator,
the reachable percentages step by 0.69 points: 91 projects give 63.19 percent and 92 give 63.89.
No count of projects out of 144 prints as 63.4, under this threshold rule or any other. The row
therefore takes `near` with X19 named against it, the same verdict its two siblings carry for
the same reason, rather than a `match` obtained by rounding a tenth of a point away.

X19 does not explain the direction of any of the three gaps, and this notebook does not claim
that it does.

## Stage 6: Mann-Whitney with a Bonferroni correction

The paper compares 23 metrics between the two ecosystems. Testing 23 hypotheses at the
conventional 0.05 yields roughly one false positive by chance alone, so the threshold is divided
by the number of comparisons. `run_tests` puts every metric through `scipy.stats.mannwhitneyu`,
the rank-based test that assumes nothing about the shape of either distribution [6].

Expect 0.05 / 23 = 0.002174, which the paper rounds to 0.0022. Expect the sample sizes printed
with the table to be 193 and 90, not the 194 and 90 Stage 2 produced.

#%% code
from scripts.stats_tests import bonferroni_alpha, run as run_tests, N_COMPARISONS, FAMILY_ALPHA

alpha = bonferroni_alpha()
print(f"{FAMILY_ALPHA} / {N_COMPARISONS} = {alpha:.6f}")

table3 = run_tests()
print(f"run_tests reads the shipped Filtered-* files: {int(table3.n_oss4sg.iloc[0])} OSS4SG and "
      f"{int(table3.n_oss.iloc[0])} OSS, against Stage 2's {s_sg} and {s_oss}")
print(table3[["metric", "n_oss4sg", "n_oss", "median_oss4sg", "median_oss",
              "p", "significant", "effect"]]
      .to_string(index=False, float_format=lambda v: f"{v:.4f}"))

#%% code
record("Bonferroni alpha", f"{alpha:.6f}", "0.0022", "match")
print(f"{len(results)} rows recorded")

#%% md
### Where the Stage 6 sample comes from

`run` takes no data argument. It reads `data/sample/Filtered-OSS4SG-Project-Info.csv` and
`data/sample/Filtered-OSS-Project-Info.csv` directly, so the `survivors` frame Stage 2 computed
is never consulted. The two project sets are not the same set. The conventional OSS side agrees
at 90 projects, and the OSS4SG side differs by exactly one, `getodk/build`, which survives the
filters at the 2024-10-31 cutoff and is absent from the shipped list. `BUILD_LOG.md` traces the
shipped list to a cutoff in 2024-11-02 to 2024-11-28, so Stage 6 runs on the output of a
different clock reading than Stage 2, which is the X25 problem arriving a second time.

Recomputing all 11 metrics on the 194 survivors instead leaves every significance flag and every
Cliff's delta label unchanged, and moves the medians slightly: the OSS4SG median star count is
217 on the shipped list and 210 on the survivors. The Bonferroni alpha recorded below is the only
Stage 6 quantity in the comparison table, and it depends on the number of comparisons rather than
on the data, so no recorded row turns on which set was used. The sample sizes are printed anyway,
because a table whose denominator is invisible cannot be checked.

Core Contributor Count is the row that carries the paper's community argument: a median of 4
core contributors in OSS4SG against 3 in conventional OSS, significant under the corrected
threshold, with a small effect size by Cliff's delta, the ordinal statistic that counts how
often a value from one group exceeds one from the other [3].

The `ratio_minus_1` column is not comparable to the paper's last column and this notebook does
not record it. The paper divides every metric by the project's source code character count
before comparing, so its ratios describe normalised quantities while these describe raw ones.
Notebook 11 shows both.

## Stage 7: ranking the six groups

Scott-Knott takes a set of groups, sorts them by mean, and splits the sorted list at the point
that maximises the between-group F statistic, recursing while the split remains significant.
Groups surviving in the same partition are declared indistinguishable. The cell below implements
the plain test. Notebook 12 covers the ESD variant, which adds a normality correction before the
split and an effect-size merge after it [4].

The six groups are the two ecosystems crossed with the three life stages. Expect four distinct
ranks over six groups, in the pattern 4 / 3 / 2 / 2 / 1 / 1 from the highest retention down, over
420 of the 435 project-stage rows in the three files.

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
undefined, total = 0, 0
for stage in ("early", "mid", "late"):
    frame = load(stage)
    frame["retention_ratio"] = retention_ratio(frame)
    undefined += int(frame.retention_ratio.isna().sum())
    total += len(frame)
    for eco in ("oss4sg", "oss"):
        name = "OSS4SG" if eco == "oss4sg" else "OSS"
        for value in frame.loc[frame.ecosystem == name, "retention_ratio"].dropna():
            rows.append((f"{stage}_{eco}", value))

six = pd.DataFrame(rows, columns=["group", "value"])
ranks = scott_knott(six)
ordered = six.groupby("group")["value"].mean().sort_values(ascending=False)

print(f"{len(six)} of {total} project-stage rows ranked, {undefined} dropped as undefined")
for group, mean in ordered.items():
    n = int((six.group == group).sum())
    print(f"  {group:<14} rank {ranks[group]}   mean {mean * 100:>7.3f}%   n {n}")

#%% code
pattern = "/".join(str(ranks[g]) for g in ordered.index)
top_group = ordered.index[0]

record("Scott-Knott, early OSS4SG", f"rank {ranks[top_group]}, highest",
       "cluster 4, highest", "match")
record("Scott-Knott, six groups", pattern, "4/3/2/2/1/1", "match")
print(f"pattern {pattern}, {len(set(ranks.values()))} distinct ranks")

#%% md
Early-stage OSS4SG ranks alone at the top. Early-stage conventional OSS ranks alone below it.
Mid and late conventional OSS share a rank, and mid and late OSS4SG share the bottom rank.

The last of these is the substantive one. OSS4SG projects rank highest of all six groups early
and lowest of all six late. The retention advantage this paper reports is an early-stage
advantage, and the ranking states this more precisely than the headline does.

The 15 dropped rows are worth pricing before the ranking is trusted. Scoring an undefined ratio
as 0, on the reading that a project with no arrivals and no departures has the two in balance,
leaves the pattern at 4 / 3 / 2 / 2 / 1 / 1 and the ordering of the six groups unchanged. It
moves the group means by up to 1.02 points, the largest shift being late conventional OSS from
-11.509 percent over 31 projects to -10.494 percent over 34. The rank pattern recorded below
therefore does not depend on the choice, and the group means printed above do.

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
Four cells, four matches, and the substantive finding of RQ2 is contained in them. Late in life,
more than half of the OSS4SG projects still have core contributors carrying a constant share of
the work, and none is in the declining pattern. Half the conventional OSS projects are.

The clustering quality is a separate matter.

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

0.404 appears nowhere in that file. The closest value in it is 0.4312, at k = 2, a different
number of clusters. The file also carries an `inertia` column, which Soft-DTW k-means does not
produce, so the sweep on disk is the plain Euclidean k-means path rather than the Soft-DTW path
the paper describes.

The evidence extends no further. Two candidate explanations fit it, a different algorithm and a
different k, and nothing available here selects between them. `BUILD_LOG.md` records the
discrepancy as X20. This notebook reports 0.2637 and does not assert 0.404.

A silhouette of 0.26 is weak separation. The score compares each point's mean distance to its
own cluster against its mean distance to the nearest other one [5], so 0.26 indicates that the
two distances are close. The Table 4 percentages above still reproduce, but the claim that the
data points fit their assigned clusters well is not supported by the file that ships with it.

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

The paper's Figure 5 claims that OSS4SG projects consistently maintain a core code churn above
50 percent while conventional OSS falls under 50 percent most of the year [1].

The OSS4SG half holds: 48 of 53 weeks above 0.5, mean 0.7062.

The conventional OSS half does not. Conventional OSS is above 0.5 in 33 of 53 weeks, 62 percent
of the year, with a mean of 0.5585 and a median of 0.5800. The file places conventional OSS
above 50 percent most of the year, the opposite of the published sentence.

`BUILD_LOG.md` records this as X21, and notes a second independent computation on a different
project sample that also places conventional OSS above 0.5 in most weeks. Two computations
disagreeing with the sentence in the same direction is not a rounding question.

Both halves of the claim came from one figure. One half reproduced.

## Stage 9: the two collection scripts

The eight stages above read files already on disk. The two scripts that produced those files are
exercised below so that every module in `scripts/` runs at least once in this notebook.

`collect_github_data.py` reads from `data/cache/` when no token is present and reports that in
one line. `extract_commits.py` reads a clone if one exists and otherwise parses the committed log
transcript from notebook 06. Neither requires the network.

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
Both scripts reported `cache` or read a local clone, so every stage of the pipeline has now run
without network access. A reproduction that works only while a remote server is up and a token
is valid carries a dependency the reader cannot inspect.

Each of the six modules in `scripts/` has been called at least once above, and the numbers below
came from the same functions the earlier notebooks built and tested.

#%% md
## The comparison table

Eighteen quantities, each computed by a cell above rather than copied from another source.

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
Eleven matches, four near-matches with X19 and X25 named against them, and three disagreements.

Compare that against the number stated at the top of the notebook.

The figure below draws the same three counts. Its bars are grey rather than the green and indigo
used elsewhere in this series: those two colours denote OSS4SG and conventional OSS, and a
verdict is not an ecosystem. The ramp runs light to dark towards `disagrees`, the column a
reader should land on.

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

Every row in that table needs a verdict. A blank verdict is not a neutral row: it is a quantity
that was computed, inspected, and left unjudged.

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

Two tests rather than one, because a missing value and an empty string are different objects in
pandas and only the first is caught by `isna()`. A verdict column read back from a CSV yields
`NaN`; one built in memory from a forgotten argument yields `""`.

The count is zero here, because `record` refuses a row whose verdict is not one of the three
names. Placing that assertion inside the function rather than in the exercise is the difference
between catching the mistake where it occurred and catching it eighteen rows later.

</details>

### Predict before running, then Exercise 2

Core contributors were flagged with an 80 percent commit-share threshold. Lowering it to 70
percent requires fewer contributors to reach the target, so the core shrinks.

State two expectations before running the cell. First, the approximate fraction by which the
number of core contributors falls. Second, the number of percentage points by which the share of
commits attributed to core contributors falls. Both fall. The difference between the two
magnitudes is why the threshold is worth arguing about.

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

183 core contributors at 0.80, 115 at 0.70, and the commit share falls from 75.43 percent to
64.76 percent. The core loses 37.2 percent of its members while the share of the work it
accounts for falls by 10.7 points. The asymmetry is the result to notice: the contributors
dropped by the lower threshold were the ones doing least, so the count moves further than the
work does. All of it follows from a ten point change in a threshold the paper states as a rule
of thumb carried over from prior work.

Every RQ2 number in this notebook rests on that threshold. None is reported with a sensitivity
analysis, in the paper or here, and that is a gap rather than a criticism of either.

</details>

### Exercise 3

The last check applies to this notebook rather than to the paper.

All three disagreeing rows must still read `disagrees` after everything above has run. Turning a
disagreement into a match by rounding, by re-scoping, or by quietly dropping the row is the
failure mode this series exists to prevent. Attaching a cause that cannot apply is the same
failure wearing a citation.

Put the number of rows with the `disagrees` verdict in `n_disagreements`.

#%% code
disagreeing = comparison_table[comparison_table.verdict == "disagrees"]
n_disagreements = len(disagreeing)

print(disagreeing[["quantity", "this series", "paper", "cause"]].to_string(index=False))
check(
    n_disagreements == 3,
    "Three rows should disagree: the Table 1 contributor removals, which no identifier in "
    "BUILD_LOG.md accounts for, the clustering silhouette (X20), and the annual core churn "
    "pattern for conventional OSS (X21). If you got fewer, a verdict was changed to make the "
    "table look better, which is the one outcome this series treats as a failure. If you got "
    "more, a near-match lost its named cause and should be investigated rather than "
    "reclassified.",
)

#%% md
<details><summary>Solution</summary>

```python
disagreeing = comparison_table[comparison_table.verdict == "disagrees"]
n_disagreements = len(disagreeing)
```

Three: the two the notebook argued for in Stage 8, and the Table 1 contributor row, which carried
X25 until Stage 2 established that the contributor step ignores the cutoff X25 is about. The
assertion is worth keeping in place if the table is extended with further quantities, because it
fails loudly the first time a row's verdict is edited rather than investigated.

Note what the check does not do. It does not verify that the three disagreements are the correct
ones, only that three exist. A stronger version would name them.

</details>

## What this study establishes

OSS4SG projects in this sample retain contributors better in the early
stage: a median retention ratio of 8.48 percent against 2.94 percent, with early-stage
OSS4SG ranked alone at the top of all six groups by Scott-Knott. Their core contributors carry
more of the work and continue to carry it: 55 percent of late-stage OSS4SG projects sit in High
Constant Core against 25 percent of conventional OSS, and none is in the declining
pattern against half of the conventional projects. The two ecosystems separate cleanly, with
four distinct Scott-Knott ranks across six groups and large effect sizes on every popularity
metric under a corrected significance threshold.

**It does not establish that a social mission causes any of it.** Every project was observed
once, at one moment, with no intervention and no ordering between a project's mission and its
outcomes. That design does not distinguish "a social mission retains contributors" from
"projects that attract committed contributors also tend to have a social mission",
and statistical significance does not change it. Nothing in the data rules the second reading
out. A reader who takes the retention gap as an argument for adding a mission statement to a
project has read a causal claim into a cross-sectional comparison.

**Two published claims did not reproduce.** The silhouette score of 0.404 at K = 4 is not
in the shipped sweep, which gives 0.2637 (X20). The claim that conventional OSS core churn sits
under 50 percent most of the year is contradicted by the file behind the figure, which puts it
above 50 percent in 62 percent of weeks (X21).

Neither is fatal to the paper. The silhouette describes how tidy the clusters are, not what the
clusters contain, and the Table 4 percentages that carry the finding reproduce to the
decimal. The churn claim is one half of one figure, and the OSS4SG half of it holds.

The third disagreement is of a different kind. Table 1's contributor row reads 514 here against
517 in the paper, and no identifier in `BUILD_LOG.md` accounts for the 3 projects between them.
That row is small, and it is recorded as a disagreement rather than a near-match because the
identifier it once carried, X25, describes a filter step that runs after it and cannot change it.

All three belong in any account of what this reproduction found. `BUILD_LOG.md` carries every
discrepancy this series found, each one with the file and line that produced it; the first two
above are the ones that changed a published sentence.

Being able to state which parts of a paper reproduced and which did not is worth more than being
able to state that it reproduced.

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
