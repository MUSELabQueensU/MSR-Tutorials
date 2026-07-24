#%% md
# 12. Scott-Knott, and what the letters ESD are doing there

Six groups: conventional OSS and OSS4SG, each cut into early, mid and late life stages. The
paper reports one ranking over all six rather than fifteen pairwise verdicts, and it names
the procedure that produced the ranking at `paper.txt:391` [1].

This page runs that procedure. It runs the lab's own implementation, unmodified, lifted
straight out of the 96-line file that ships in `data/sample/`, and puts its six
group-to-cluster assignments beside the ones the paper prints. After notebook 10, where the
paper's stated method reproduced none of its own numbers, that comparison is worth making
carefully rather than assuming either answer in advance.

The name is a separate question from the ranking. The paper calls the test Scott-Knott-ESD
and says it separates groups only on medium or large effect sizes. You will search the
implementation for an effect size, and what you find decides whether the paper named the
right test.

Four ideas: why fifteen tests is the wrong tool, recursive splitting on an ordering, a rank
as a claim about groups of groups, and the difference between a significance gate and an
effect-size gate.

#%% code
import sys
sys.path.insert(0, "..")

from math import comb
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from scipy.stats import f_oneway

from tutorial.style import OSS4SG, OSS, INK, MUTED, apply_style, finish, savefig
from tutorial.checks import check, close_to

apply_style()
print("ready")

#%% md
## Predict before you count

Six groups. Two questions, both answerable with arithmetic you already have.

First: how many distinct pairwise comparisons are there? Predict the number before you run
anything.

Second, and this is the one that matters. Suppose none of the six groups actually differ,
so every pairwise test you run is testing a true null hypothesis. If you run all of those
tests at alpha 0.05 and treat any one of them coming back significant as a finding, what is
the chance you report at least one difference that is not there? Write down a percentage.

The intuitive answer is 5%, and it is not close.

#%% code
n_pairs = comb(6, 2)
at_least_one = 1 - 0.95 ** n_pairs

print(f"pairwise comparisons for 6 groups: {n_pairs}")
print(f"chance of at least one false positive at alpha 0.05: {at_least_one:.4f}")
print(f"expected count of false positives: {n_pairs * 0.05}")
print(f"Bonferroni-corrected threshold: 0.05 / {n_pairs} = {0.05 / n_pairs:.5f}")

#%% md
53.7%, not 5%. Run fifteen independent tests at alpha 0.05 under a true global null and it
is more likely than not that one of them fires.

That figure assumes the fifteen tests are independent, which they are not, since all
fifteen draw on the same six samples. Treat it as the textbook illustration of family-wise
error inflation rather than an exact number for this data. The direction is not in doubt
either way, and the correction is brutal: to hold the family-wise rate at 0.05 with
Bonferroni you would test each pair at 0.00333, which throws away most of your power to
detect anything real.

The alternative is to stop asking fifteen questions. Demšar's review of comparison methods
across multiple datasets makes the general case: produce one ranking from a single joint
procedure instead of running many independent pairwise tests and hoping the resulting
pattern of significant and non-significant is internally consistent [5]. It frequently is
not. Pairwise testing produces non-transitive results all the time, where A cannot be told
from B, B cannot be told from C, and A differs from C.

Scott-Knott is that joint procedure, inside the analysis-of-variance framework [2].

## The six groups

Three files, one per life stage, each holding per-project average join and leave rates.
The retention ratio is the signed formula notebook 10 settled on, `(J - L) / (J + L)`, and
`scott_knott.py` line 19 computes it into a column it names `JoinRatio` before plotting it
under the label `Retention Ratio`. Two names for one quantity in a 96-line file. This
notebook keeps the paper's name and notes the code's.

Expect 217 rows for early, 145 for mid, 73 for late.

#%% code
JOIN, LEAVE = "Average Join Rate", "Average Leave Rate"
groups, raw = {}, {}

for stage in ["early", "mid", "late"]:
    stage_df = pd.read_csv(f"../data/sample/join_leave_{stage}.csv")
    stage_df["JoinRatio"] = (stage_df[JOIN] - stage_df[LEAVE]) / (stage_df[JOIN] + stage_df[LEAVE])
    print(f"{stage:<6} {len(stage_df):>4} rows", dict(stage_df["SG"].value_counts()))
    raw[stage] = (int((stage_df.SG == 1).sum()), int((stage_df.SG == 0).sum()))
    groups[f"{stage}_oss4sg"] = stage_df.loc[stage_df.SG == 1, "JoinRatio"].dropna().values
    groups[f"{stage}_oss"] = stage_df.loc[stage_df.SG == 0, "JoinRatio"].dropna().values

#%% md
Note the `.dropna()` on the last two lines. It is there because `scott_knott.py` line 25
has one, and it is not decoration.

A project with an average join rate of 0.0 and an average leave rate of 0.0 divides zero by
zero, and pandas returns `NaN`. Notebook 10 met one such project in the all-stages file.
Split the same projects by life stage and there are more, because a project can be silent
through its middle years and busy at either end.

### If your F statistics all come back nan

```
F_onewayResult(statistic=np.float64(nan), pvalue=np.float64(nan))
```

You dropped the `.dropna()`. There is no exception and no traceback: `scipy.stats.f_oneway`
propagates a single `NaN` through the whole calculation and hands back `nan` for both the
statistic and the p-value, and every comparison against `nan` then evaluates false. The
recursion will run to completion and return a ranking built from nothing. Check for it with
`np.isnan(values).any()` on each group before you test anything.

The next cell puts the row count from the file beside the count that survives into the
analysis. `raw` was filled from the three files as they were read, rather than typed out
here, because a notebook arguing that you should check code against the sentence describing
it has no business hand-copying its own numbers.

#%% code
for stage, (n_sg, n_oss) in raw.items():
    kept_sg, kept_oss = len(groups[f"{stage}_oss4sg"]), len(groups[f"{stage}_oss"])
    print(f"{stage:<6} OSS4SG {n_sg:>3} -> {kept_sg:>3}   OSS {n_oss:>3} -> {kept_oss:>3}"
          f"   dropped {n_sg - kept_sg + n_oss - kept_oss}")

#%% md
Fifteen projects out of 435 stage-rows never reach the test: one in early, eleven in mid,
three in late. The mid stage loses 5 of its 90 OSS4SG rows and 6 of its 55 OSS rows, which
is 7.6% of that stage.

Those are not damaged rows. They are projects whose contributor set neither grew nor shrank
across the whole middle of their life, which is a finding about mid-life stability rather
than a defect. The retention ratio has no value to report for them, so they leave, and
every number below is computed over what is left. Say so when you report the ranking.

Now the six groups themselves, ordered by mean, which is the order Scott-Knott works in.

#%% code
summary = pd.DataFrame(
    [(g, len(v), v.mean() * 100, np.median(v) * 100) for g, v in groups.items()],
    columns=["group", "n", "mean %", "median %"],
).sort_values("mean %", ascending=False)

print(summary.to_string(index=False, float_format=lambda v: f"{v:.2f}"))

#%% md
Early-stage OSS4SG sits at the top on both statistics and late-stage OSS4SG at the bottom.
The ordering by mean and the ordering by median are not identical: late OSS4SG has the
lowest mean at -21.40% but mid OSS4SG has the lower median at -13.33%. That matters, because
the algorithm sorts by mean and the paper quotes a different statistic.

Which brings up the sentence at `paper.txt:559`. The PDF's two columns interleave when the
text is extracted, so the line arrives as `ratios of 8% compared to tional OSS, significant
3% in conven-`, which unscrambles to a claim that early-stage OSS4SG projects show retention
ratios of 8% against 3% in conventional OSS. Two numbers, no statistic named.

#%% code
for label, key in [("early OSS4SG", "early_oss4sg"), ("early OSS", "early_oss")]:
    v = groups[key]
    print(f"{label:<14} mean {v.mean() * 100:>6.2f}%   median {np.median(v) * 100:>6.2f}%")

print("\npaper prints 8% and 3%")

#%% md
The medians are 8.48% and 2.94%. Round those and you get 8% and 3%, which is what the paper
prints.

The means are 9.35% and 5.54%. Round those and you get 9% and 6%.

So the published pair are medians. The gap the sentence is describing is 8 against 3, a ratio of
2.9 on the unrounded medians; had the paper quoted the statistic its own clustering
algorithm actually sorts on, the same sentence would have read 9% against 6%, a ratio of 1.7
on the unrounded means. Both are true numbers about the same data and they support
noticeably different claims.

Name the statistic. Two characters of extra prose, and the reader stops guessing.

### Exercise 1

Compute the mean retention ratio for early-stage OSS4SG as a percentage.

#%% code
early_oss4sg_mean = groups["early_oss4sg"].mean() * 100

close_to(
    early_oss4sg_mean,
    9.3531,
    0.001,
    "Early-stage OSS4SG has a mean retention ratio of 9.3531%. If you got 54.68 you used "
    "J / (J + L) rather than (J - L) / (J + L), which is bounded [0, 1] and centred at 0.5. "
    "If you got 8.4782 you took the median. If you got 5.5373 you read the OSS row.",
)

#%% md
<details><summary>Solution</summary>

```python
early_oss4sg_mean = groups["early_oss4sg"].mean() * 100
```

144 projects, mean 9.3531%, median 8.4782%. The mean sits above the median because the
right tail is longer: a handful of projects with strongly positive retention pull the
average up while the median ignores them.

</details>

## The algorithm

Four steps, and none of them is complicated.

1. Compute each group's mean and sort the six group labels by it.
2. For every place you could cut that ordered list into a left part and a right part, pool
   the raw project values on each side and run a one-way ANOVA F-test. Keep the cut with the
   largest F.
3. If that cut's p-value is below 0.05, recurse into both halves. Otherwise stop and return
   the block whole.
4. Number the surviving blocks in order.

Step 2 is where the saving lives. Scott and Knott show, citing a 1958 result of Fisher's,
that it is enough to look at the contiguous cuts of the mean-ordered list rather than at
every way of dividing six groups into two non-empty sets [2]. That is not an implementation
shortcut, it is a theorem in the original paper.

The next cell counts both, then runs every contiguous cut on the real data. Expect 31
two-part splits against 5 contiguous ones.

#%% code
order = summary.sort_values("mean %")["group"].tolist()
splits = sum(comb(len(order), i) for i in range(1, len(order))) // 2
print(f"{splits} two-part splits of {len(order)} groups, {len(order) - 1} of them contiguous\n")

for i in range(1, len(order)):
    left = np.concatenate([groups[g] for g in order[:i]])
    right = np.concatenate([groups[g] for g in order[i:]])
    F, p = f_oneway(left, right)
    print(f"cut after {i}: {str(order[:i]):<62} F = {F:>8.4f}  p = {p:.3g}")

#%% md
All five cuts come back with p below 1e-5, which is what a strongly ordered set of groups
looks like: wherever you cut it, the two halves differ. The algorithm does not care how many
cuts are significant. It takes the largest F, and that is the cut after position 4, at
F = 81.0330 against 78.5041 for the cut after position 3.

Those two are close, 3.2% apart. The winning cut separates the four mid and late groups from
the two early ones at p = 7.9e-18, and the runner-up would have put mid OSS on the other
side. Nothing in the algorithm reports that the decision was near, which is worth knowing
about any greedy procedure: it commits to a maximum and never revisits it.

### Exercise 2

Find the index of the cut that maximises F and put it in `best_cut`. Only the five
contiguous cuts of the mean-ordered list are candidates, so the answer is an integer from 1
to 5.

#%% code
f_by_cut = [f_oneway(np.concatenate([groups[g] for g in order[:i]]),
                     np.concatenate([groups[g] for g in order[i:]]))[0]
            for i in range(1, len(order))]
best_cut = int(np.argmax(f_by_cut)) + 1

check(
    best_cut == 4,
    "The best first cut is after position 4, separating the four mid and late groups from "
    "the two early ones. If you got 3, argmax gave you the list position and the cuts are "
    "numbered from one, because a cut at position 0 would leave one half empty. If you got "
    "something else, check that `order` is sorted by mean ascending and not by median.",
)

#%% md
<details><summary>Solution</summary>

```python
f_by_cut = [...]
best_cut = int(np.argmax(f_by_cut)) + 1
```

For a two-sample one-way ANOVA, F and p move together monotonically, so picking the largest
F and picking the smallest p select the same cut. The lab's implementation picks on F, which
is the quantity Scott and Knott's own criterion is built from.

## Running the lab's implementation

The 96-line `scott_knott.py` ships in this repository as
`data/sample/_scott_knott_reference.py`, byte for byte. Its top level reads CSV paths from
the study author's own machine, which do not exist here, so importing the module fails.

The function itself has no such dependency. Slice it out of the file and execute exactly
those lines, unmodified. What runs below is the lab's code and not a transcription of it,
which matters when the point of the exercise is what the code does rather than what it is
described as doing.

### If you see this

```
ValueError: substring not found
```

`str.index` raises that when the marker text is not in the file. Either the path is wrong,
in which case you would have hit `FileNotFoundError` first, or the two marker strings have
been edited. They have to match the reference file character for character, including the
`df = pd.DataFrame(data_tuples` that marks where the function ends and the study's own
plotting code begins.
</details>

#%% code
reference = Path("../data/sample/_scott_knott_reference.py").read_text()
body = reference[reference.index("def scott_knott"):reference.index("df = pd.DataFrame(data_tuples")]

namespace = {"pd": pd, "np": np, "f_oneway": f_oneway}
exec(body, namespace)
lab_scott_knott = namespace["scott_knott"]

print(f"{len(body.splitlines())} lines of the lab's own source, executed unchanged")
print(f"whole file: {len(reference.splitlines())} lines")

#%% code
data_tuples = [(g, v) for g, values in groups.items() for v in values]
labels = lab_scott_knott(data_tuples)

print(f"{len(data_tuples)} project observations across {len(groups)} groups")
print(labels)

#%% md
## Predict before you read the ranking

The paper says early-stage OSS4SG ranks highest, in cluster 4 (`paper.txt:556`).

Predict the rest. Do mid and late separate from each other at all, within an ecosystem?
Does mid OSS end up beside mid OSS4SG, or beside late OSS? Write down your six cluster
numbers before the next cell prints them, and note which pairs you expect to share a rank.

The published assignments are in the table the next cell builds, so you are predicting
against something checkable.

#%% code
published = {"early_oss4sg": 4, "early_oss": 3, "mid_oss": 2, "late_oss": 2,
             "mid_oss4sg": 1, "late_oss4sg": 1}

ranking = summary.assign(cluster=summary["group"].map(labels),
                         paper=summary["group"].map(published))
ranking["agrees"] = ranking["cluster"] == ranking["paper"]
print(ranking[["group", "n", "mean %", "cluster", "paper", "agrees"]]
      .to_string(index=False, float_format=lambda v: f"{v:.2f}"))

#%% md
Six rows, six `True`. Every group lands in the cluster the paper assigns it.

Early OSS4SG alone in cluster 4, early OSS alone in cluster 3, the two mid and late
conventional OSS groups sharing cluster 2, the two mid and late OSS4SG groups sharing
cluster 1. That is what `paper.txt:556-568` describes, including the sentence about mid and
late showing "similar patterns emerging across clusters 1 and 2".

This is the cleanest reproduction in the series and it took one `exec` and one function
call. The implementation ships, the data ships, and the answer comes back identical. Nothing
had to be tuned or excused to produce the ranking. Whether the paper's prose describes the
same procedure the code runs is a separate question, and the second half of this notebook
takes it up.

Hold onto how boring that was. It is the baseline the harder cases are measured against.

## Watching the recursion

The lab's function returns cluster numbers and nothing else. To see which cut happened at
which depth, and at what p-value, the recursion has to be instrumented.

The version below is the same algorithm with two additions: it records every split
decision, and it takes an optional effect-size gate that defaults to zero, which is exactly
the lab's behaviour. That gate is doing nothing yet. It is there for the second half of this
notebook.

#%% code
def scott_knott(values, alpha=0.05, gate=0.0, effect=None, trace=None, order=None, depth=0):
    """Recursive split of mean-ordered groups. gate=0.0 reproduces the lab's version."""
    if order is None:
        order = sorted(values, key=lambda g: values[g].mean())
    if len(order) <= 1:
        return [order]
    scores = []
    for i in range(1, len(order)):
        left = np.concatenate([values[g] for g in order[:i]])
        right = np.concatenate([values[g] for g in order[i:]])
        scores.append((f_oneway(left, right)[0], i))
    best = max(scores)[1]
    left_groups, right_groups = order[:best], order[best:]
    left = np.concatenate([values[g] for g in left_groups])
    right = np.concatenate([values[g] for g in right_groups])
    F, p = f_oneway(left, right)
    size = abs(effect(right, left)) if effect else 1.0
    keep = p < alpha and size >= gate
    if trace is not None:
        trace.append((left_groups, right_groups, F, p, size, keep, depth))
    if not keep:
        return [order]
    return (scott_knott(values, alpha, gate, effect, trace, left_groups, depth + 1)
            + scott_knott(values, alpha, gate, effect, trace, right_groups, depth + 1))

#%% code
trace = []
blocks = scott_knott(groups, trace=trace)
mine = {g: i for i, block in enumerate(blocks, 1) for g in block}

print("agrees with the lab's own function:", mine == labels)
for left, right, F, p, _, keep, depth in trace:
    verdict = "SPLIT" if keep else "stop "
    print(f"{'  ' * depth}{verdict} p={p:>10.3g}  {'+'.join(left)}  |  {'+'.join(right)}")

#%% md
Five decisions, three of them splits.

The first cut is the one you already saw, p = 7.9e-18, separating early from later. Inside
the later half, the two OSS4SG groups split from the two OSS groups at p = 0.0235. Inside
the early half, OSS4SG splits from OSS at p = 0.0349. The two remaining pairs are tested and
stay together: mid and late OSS4SG at p = 0.563, mid and late OSS at p = 0.336.

Look at those last two p-values, because they carry the paper's mid-and-late claim. Neither
is anywhere near 0.05. The recursion does not stop there because it ran out of groups; it
stops because the test said the halves are not distinguishable.

That is the correct reading of a shared rank, and the wrong reading is close enough to be
worth naming. A shared rank does not say mid and late are the same. It says no difference
was detected at this sample size, with 85 and 39 projects, at alpha 0.05. Those are
different sentences, and only the second one is supported.

## Figure: the paper's Figure 2, rebuilt

Box plots of all six groups in mean order. `Axes.boxplot` draws a box from the quartiles
with whiskers at 1.5 times the interquartile range [9]. Two cells again: the first draws,
the second labels.

Colour keeps the meaning it has carried for eleven notebooks, green for OSS4SG and indigo
for conventional OSS. Cluster rank rides on the outline instead, thickest for cluster 4 and
thinnest for cluster 1, so the ranking never overwrites the ecosystem.

#%% code
eco_colour = {g: (OSS4SG if g.endswith("_oss4sg") else OSS) for g in groups}
rank_edge = {4: 3.2, 3: 2.4, 2: 1.6, 1: 0.8}
ordered = summary.sort_values("mean %")["group"].tolist()

fig, ax = plt.subplots(figsize=(9, 5))
boxes = ax.boxplot([groups[g] for g in ordered], patch_artist=True, widths=0.6,
                   medianprops={"color": INK, "linewidth": 1.8})

for patch, g in zip(boxes["boxes"], ordered):
    patch.set_facecolor(eco_colour[g])
    patch.set_alpha(0.85)
    patch.set_edgecolor(INK)
    patch.set_linewidth(rank_edge[labels[g]])

finish(ax, title="Retention ratio by life stage and ecosystem, Scott-Knott clusters",
       xlabel="Group, ordered by mean retention ratio", ylabel="Retention ratio (J-L)/(J+L)")

#%% code
ax.axhline(0, color=INK, linewidth=1.0, linestyle="--")
ax.set_xticks(range(1, len(ordered) + 1),
              [f"{g}\ncluster {labels[g]}\nn = {len(groups[g])}" for g in ordered], fontsize=9)
ax.set_ylim(-1.05, 1.05)
savefig(fig, "../figures/12-scott-knott-boxes.png")
fig

#%% md
The dashed line at zero is where joins balance leaves, and it is the reason notebook 10
insisted on the signed formula. Four of the six boxes sit mostly below it.

Cluster 4 and cluster 3 are the two early groups, both with medians above zero. Clusters 2
and 1 are all four later groups, all with medians below. The boxes overlap heavily between
clusters 1 and 2 and between clusters 3 and 4, which is worth staring at: the test separated
them on means over groups of 31 to 144 projects, not on visible separation of
distributions. A ranking is not a claim that you
could tell two projects apart by looking at them.

The y-axis runs the full theoretical range, -1 to +1, so the boxes look small. That is
honest. The widest interquartile box on the page is mid OSS4SG at 0.316 wide, and every one
of the six boxes fits inside the band from -0.34 to +0.13. A metric that can express
anything from total replacement to total retention is doing its work inside about a quarter
of its range.

The circles at exactly -1 and +1 are real projects, 17 of them across the six groups, where
every measured window was all leaves or all joins. Fourteen of the seventeen sit at -1.

## Figure: the split tree

The trace printed the recursion as text. Drawn as a tree it shows the shape of the thing:
which block broke at which depth, and which two blocks were tested and left whole.

#%% code
pos = {g: i for i, g in enumerate(ordered)}
fig2, ax2 = plt.subplots(figsize=(10, 5))

def box(members, y, colour, alpha=0.85):
    xs = [pos[g] for g in members]
    ax2.add_patch(Rectangle((min(xs) - 0.45, y - 0.22), max(xs) - min(xs) + 0.9, 0.44,
                            facecolor=colour, edgecolor=MUTED, alpha=alpha))
    return (min(xs) + max(xs)) / 2

box(ordered, 3, "#CBD5E1")
for left, right, F, p, _, keep, depth in trace:
    parent = box(left + right, 3 - depth, "#CBD5E1", 0.0)
    ax2.text(parent, 3 - depth + (0.3 if keep else 0.0),
             f"p = {p:.3g}" + ("" if keep else ", stop"), ha="center",
             va="center", fontsize=9, color=INK if keep else MUTED)
    if keep:
        for half in (left, right):
            child = box(half, 2 - depth, "#E2E8F0")
            ax2.plot([parent, child], [3 - depth - 0.22, 2 - depth + 0.22], color=MUTED, lw=1)

finish(ax2, title="Scott-Knott recursion, with the p-value at each tested split",
       xlabel="Group, ordered by mean retention ratio", ylabel="Recursion depth")

#%% code
for g in ordered:
    ax2.add_patch(Rectangle((pos[g] - 0.45, -0.22), 0.9, 0.44, facecolor=eco_colour[g],
                            edgecolor=INK, linewidth=rank_edge[labels[g]], alpha=0.85))
    ax2.text(pos[g], 0, str(labels[g]), ha="center", va="center", fontsize=11, color="white")

ax2.set_xticks(range(len(ordered)), ordered, rotation=30, ha="right", fontsize=9)
ax2.set_yticks([3, 2, 1, 0], ["all six", "depth 1", "depth 2", "cluster"])
ax2.set_ylim(-0.5, 3.6)
ax2.set_xlim(-0.8, len(ordered) - 0.2)
ax2.grid(False)
savefig(fig2, "../figures/12-split-tree.png")
fig2

#%% md
Three rows of splitting and one row of results. The two p-values printed in grey inside
their own blocks, 0.563 and 0.336, are the tests that came back negative, and those blocks
went to the cluster row whole.

The tree is shallow and lopsided. One enormous split at the top, two modest ones below it,
and the whole six-group structure resolves in two levels of recursion.

## Is this Scott-Knott ESD

`paper.txt:394-397` says:

> The Scott-Knott-ESD test incorporates both statistical significance and effect size,
> separating groups only when differences exhibit medium or large effect sizes

That is a claim about what code ran. Check it against the code. Six words would have to
appear somewhere in a file that computes an effect size: some form of Cliff, delta, effect,
Cohen, ESD, or magnitude.

At a terminal the query is

```
grep -n -i -E "cliff|delta|effect|cohen|esd|magnitude" data/sample/_scott_knott_reference.py
```

and the cell below runs the same search in Python so the result is a number you can assert
on. Predict the count before you run it.

#%% code
lower = reference.lower()
hits = {term: lower.count(term) for term in ["cliff", "delta", "effect", "cohen", "esd", "magnitude"]}

print(f"searching {len(reference.splitlines())} lines")
print(hits)
print("total:", sum(hits.values()))
print("log transform present:", "log" in lower)

#%% md
Zero. Not one occurrence of any of the six terms across all 96 lines, and no log transform
either.

The file computes an F statistic and a p-value and splits when the p-value is below 0.05.
There is no effect size anywhere in it to incorporate. What ran is Scott-Knott, the 1974
method [2], and the sentence in the paper names a different test.

### Exercise 3

Assert the finding. The absence is the result here, so the assertion is that the count is
zero.

#%% code
effect_size_mentions = sum(hits.values())

check(
    effect_size_mentions == 0,
    "The count should be 0. If you got a positive number, check that you searched the "
    "shipped reference file and lowercased the text before counting. Zero is not a failed "
    "search: it is the finding, and it is what separates the test that ran from the test "
    "the paper names.",
)

#%% md
<details><summary>Solution</summary>

```python
effect_size_mentions = sum(hits.values())
```

An absence is harder to report than a presence, and it is the only claim here that a reader
can check in ten seconds. Quote the query, the file, the line count, and the result.

</details>

## What ESD actually adds

The research pack for this notebook read Herbold's peer-reviewed comment in *IEEE
Transactions on Software Engineering* in full [4], and it is the most precise source
available on what the ESD variant changes mechanically. Herbold's introduction names the
2017 paper of Tantithamthavorn et al. as the one that proposed the extension [3]; the
current CRAN package cites a different paper by the same authors as its reference [8],
which is a tangle this notebook flags rather than resolves. Two things change, quoted from
Herbold's Section 3:

> 1) Normality correction: prior to the application of the Scott-Knott test,
> Tantithamthavorn et al. propose a log-transformation of the data, such that x' = log(x+1).
> 2) Effect size correction: after the application of the Scott-Knott test, Cohen's d is
> used to merge clusters where the effect size is negligible, i.e., d < 0.2.

Read that threshold against the paper's paraphrase. ESD merges when Cohen's d is below 0.2,
so it keeps groups apart whenever the effect is small, medium or large. The paper says it
separates "only when differences exhibit medium or large effect sizes", which is a stricter
rule: it would also merge everything in the small band. The paraphrase overstates how
conservative the test is [4].

The log transform has its own history: Herbold argued it can break the ANOVA assumptions it
was meant to repair, and the original authors removed it in package version 1.2.2 in May
2017 [4]. So "ESD log-transforms" is version-dependent and needs a release attached.

None of that appears in the file you searched a moment ago. What it means for this
analysis is the next two cells.

#%% code
from scripts.stats_tests import cliffs_delta, magnitude

for left, right, F, p, _, keep, depth in trace:
    d = cliffs_delta(np.concatenate([groups[g] for g in right]),
                     np.concatenate([groups[g] for g in left]))
    print(f"p={p:>10.3g}  delta={d:>7.4f} ({magnitude(d):<10}) "
          f"{'+'.join(left)} | {'+'.join(right)}")

#%% md
Now look at the split that carries the paper's headline comparison, early OSS against early
OSS4SG. Its p-value is 0.0349, comfortably significant, and its Cliff's delta is 0.2773.

By the thresholds the paper itself states at `paper.txt:277-278`, negligible below 0.147 and
small below 0.33, that is a small effect [7]. The paper describes the same comparison at
`paper.txt:559-561` as showing a "medium-to-large effect size". It does not, on this data,
under the paper's own thresholds.

The top split is large, delta 0.5893. The two splits that produced the paper's four-cluster
structure below the top are 0.2773 and 0.1592, both small.

Add the gate and see what changes. This is the exercise the notebook is built around, and
the honest expectation is that nothing happens.

#%% code
gated_trace = []
gated_blocks = scott_knott(groups, gate=0.147, effect=cliffs_delta, trace=gated_trace)
gated = {g: i for i, block in enumerate(gated_blocks, 1) for g in block}

print("ranking unchanged:", gated == labels)
print(pd.Series(gated).reindex(ordered[::-1]).to_string())

#%% md
Unchanged. All six groups keep the cluster the ungated run gave them, which is the cluster
the paper publishes.

That is a result and not a null one. It says the four-cluster structure in this data does
not depend on the choice between a significance gate and a significance-plus-negligibility
gate. Every split that passed the p-test also cleared the negligible threshold, so adding
the effect-size check changes nothing here even though it is a genuinely different rule.

Say how narrowly, though. The split between the OSS4SG block and the OSS block below the top
has a delta of 0.1592 against a threshold of 0.147, which clears it by 0.012. A slightly
stricter negligibility cutoff would have merged clusters 1 and 2 and left three ranks.

Report it that way. "We added Cliff's delta to the split criterion and the ranking was
identical" is a sentence that strengthens a paper. "We used Scott-Knott ESD" when the code
computed no effect size is a sentence that does not survive someone opening the file.

Now raise the gate to 0.33, which is what the paper's own words describe: separate only on
medium or large.

#%% code
strict = scott_knott(groups, gate=0.33, effect=cliffs_delta)
strict_labels = {g: i for i, block in enumerate(strict, 1) for g in block}

print(pd.Series(strict_labels).reindex(ordered[::-1]).to_string())
print("\nclusters:", len(strict), "instead of", len(blocks))

#%% md
Two clusters instead of four. Early OSS and early OSS4SG collapse into one, and all four mid
and late groups collapse into the other.

Under the rule the paper's own sentence describes, the finding at `paper.txt:556-558` does
not exist: early-stage OSS4SG is no longer "significantly outperforming" early-stage
conventional OSS, because a delta of 0.2773 does not clear a medium threshold. The published
ranking requires the rule the code implements, not the rule the prose describes.

That took three runs of one function to establish. The ranking reproduces exactly. The name
does not.

## What a shared rank licenses

One last thing before the references, because it is the sentence people get wrong.

Mid and late OSS4SG share cluster 1. That licenses you to say no statistically
distinguishable difference in mean retention ratio was detected between them, at 85 and 39
projects, at alpha 0.05. It does not license you to say they are the same, to put a bound on
how large a real difference could be hiding inside the shared rank, or to say anything at
all about their medians, variances or distribution shapes, none of which were tested.

There is one more caveat the paper does not raise and this notebook will. `f_oneway` assumes
independent samples, normally distributed populations, and equal population standard
deviations across groups [6]. The retention ratio is bounded at plus and minus one, so it
cannot be exactly normal, and a bounded ratio has less room to vary near its limits than
near its centre, so equal variances is unlikely too. No test of any of the three assumptions
appears in the 96 lines you searched, and the paper offers no evidence they were checked.

The ranking still reproduces. Both of those things are true at once, and a methods section
that says so is better than one that says either alone.

#%% md
## References

[1] M. Ouf, S. Noei, Z. Van Iterson, M. Guizani, and Y. Zou, "An Empirical Analysis of
Community and Coding Patterns in OSS4SG vs. Conventional OSS," 2026. ACM, New York, NY,
USA, 13 pages. Replication package: https://doi.org/10.5281/zenodo.16337983

[2] A. J. Scott and M. Knott, "A Cluster Analysis Method for Grouping Means in the Analysis
of Variance," *Biometrics*, vol. 30, no. 3, pp. 507-512, Sep. 1974. doi: 10.2307/2529204

[3] C. Tantithamthavorn, S. McIntosh, A. E. Hassan, and K. Matsumoto, "An Empirical
Comparison of Model Validation Techniques for Defect Prediction Models," *IEEE Transactions
on Software Engineering*, vol. 43, no. 1, pp. 1-18, Jan. 2017. doi: 10.1109/TSE.2016.2584050

[4] S. Herbold, "Comments on ScottKnottESD in Response to 'An Empirical Comparison of Model
Validation Techniques for Defect Prediction Models'," *IEEE Transactions on Software
Engineering*. [Online]. Available:
https://www.swe.informatik.uni-goettingen.de/sites/default/files/publications/paper.pdf

[5] J. Demšar, "Statistical Comparisons of Classifiers over Multiple Data Sets," *Journal of
Machine Learning Research*, vol. 7, pp. 1-30, 2006. [Online]. Available:
https://jmlr.org/papers/v7/demsar06a.html

[6] SciPy developers, "scipy.stats.f_oneway." [Online]. Available:
https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.f_oneway.html

[7] G. Macbeth, E. Razumiejczyk, and R. D. Ledesma, "Cliff's Delta Calculator: A
non-parametric effect size program for two groups of observations," *Universitas
Psychologica*, vol. 10, no. 2, pp. 545-555, 2011.

[8] C. Tantithamthavorn, "ScottKnottESD: The Scott-Knott Effect Size Difference (ESD)
Test," CRAN. [Online]. Available:
https://cran.r-project.org/web/packages/ScottKnottESD/index.html

[9] Matplotlib development team, "matplotlib.axes.Axes.boxplot." [Online]. Available:
https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.boxplot.html
