#%% md
# 10. Join, leave, and the four quadrants

Figure 3 of the paper [1] places every project at coordinates given by its join rate and its
leave rate, then cuts the plane at the median of each axis into four named quadrants. This
notebook rebuilds that figure from the dataset behind it and recovers the four percentages
the paper publishes from it. All four land within 2.8 points, none lands exactly, and one
provably cannot.

The paper states at `paper.txt:364-365` that the thresholds are "the median join and leave
rates as thresholds per category". That rule produces numbers matching nothing published; a
different rule reproduces all four. Which rule generated the published numbers is a question
the data answers and the prose does not.

`paper.txt` is a text extraction of the published PDF and is not redistributable here, so
every `paper.txt:NNN` pointer on this page indexes the authors' own copy rather than a file
available from this repository.

#%% code
import sys
sys.path.insert(0, "..")

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from tutorial.style import OSS4SG, OSS, QUADRANT_COLORS, apply_style, label_bars, finish, savefig
from tutorial.checks import check, close_to, compare_to_paper

apply_style()
print("ready")

#%% md
## What is already computed, and what is not

Join and leave rates are not built from raw commits here. Notebook 09 produced a
per-contributor activity table; the study's `join_leave_from_contributors.py` reduces that
table to two per-project averages, and those averages ship in `data/sample/`.

The rates are defined at `paper.txt:355-360`. In each three-month window `t`:

- Join Rate(t) = new contributors in window t, divided by total contributors active in
  window t.
- Leave Rate(t) = contributors leaving in window t, divided by total contributors active in
  window t.

Both share a denominator, so a rate of 0.25 means one active contributor in four rather than
one in four of everyone who ever touched the project. Three active people and one newcomer
score 0.33, as do three hundred active people and a hundred newcomers.

The window is three months because prior work on open source group dynamics uses that
grain [2]. The file averages every window into one number per project.

#%% code
df = pd.read_csv("../data/sample/join_leave_all_stages.csv")
df["ecosystem"] = df["SG"].map({1: "OSS4SG", 0: "OSS"})

print(df.shape)
print(df["ecosystem"].value_counts().to_string())

#%% md
217 rows, 144 of them OSS4SG and 73 conventional OSS. The `SG` column is the group flag,
1 for social good and 0 for conventional; mapping it once to a readable name removes forty
later repetitions of `SG == 1`.

Read the column names printed by the next cell before typing any of them.

### If you see this

```
KeyError: 'Average Join rate'
```

The column is `Average Join Rate`, with a capital R. Column names in this file carry spaces
and title case, and pandas matches them exactly. Assign the strings to constants once, as
the next cell does, and read `.columns` rather than recalling it from memory.

#%% code
JOIN = "Average Join Rate"
LEAVE = "Average Leave Rate"

print(list(df.columns))
df.head(3)

#%% md
## The five months that are not five months

Three constants govern the pipeline that produced these numbers, and one does not do what
its name states.

From `join_leave_from_contributors.py`, lines 18, 19 and 22: `BUFFER_MONTHS = 5`,
`WINDOW_MONTHS = 3`, `CUTOFF_DATE = datetime(2024, 10, 31, 23, 59, 59)`. The buffer
implements the departure rule at `paper.txt:361-363`: a contributor counts as having left
after not committing for at least five months following window `t`, which separates a
departure from a seasonal absence [3].

Line 97 applies the constant as follows:

```python
buf_cut = CUTOFF_DATE - timedelta(days=BUFFER_MONTHS * 30)
```

Run the cell below and read the two dates it prints.

#%% code
from datetime import datetime, timedelta

cutoff = datetime(2024, 10, 31, 23, 59, 59)
as_coded = cutoff - timedelta(days=5 * 30)
as_calendar = datetime(2024, 5, 31, 23, 59, 59)

print("cutoff             ", cutoff)
print("cutoff minus 150 d ", as_coded)
print("five calendar months back", as_calendar)
print("difference:", (as_coded - as_calendar).days, "days")

#%% md
Five times thirty is 150 days. Five calendar months back from 31 October 2024 is 31 May
2024, which is 153 days. The boundary sits three days later than the sentence in the paper
describes.

Three days out of 150 will not move a project between quadrants. The defect is one of form:
a constant named in months, applied in days, at a fixed thirty days per month. The same file
defines an `add_months` helper on line 36 and uses it for the window boundaries, so the
calendar arithmetic was available and was not used here.

State a rule in the units it is applied in, or convert it in one named place.

## 217 rows, how many projects

Count the rows before taking any median over them.

#%% code
print("rows:           ", len(df))
print("distinct repos: ", df["Repo"].nunique())

repeated = df[df["Repo"].duplicated(keep=False)].sort_values("Repo")
print(repeated.to_string(index=False))

#%% md
Seven names appear twice, so 217 rows describe 210 repositories. Five of the seven pairs are
byte-identical rows in the same ecosystem, a duplication notebook 00 met in a different file
and notebook 08 traces. A sixth, `platform`, appears twice in OSS4SG with two different
pairs of rates, so one of those rows measures something the other does not.

The seventh differs. `scratch-blocks` appears once with `SG = 1` and once with `SG = 0`,
carrying the same join rate and the same leave rate in both rows. One repository occupies
both ecosystems at once, contributing a dot to the OSS4SG side of every figure below and
another to the conventional OSS side.

That row moves the conventional OSS Unstable share by 0.99 points, from 52 of 73 to 52 of
72, which leaves the quadrant counts on this page intact. It does reach the statistics at
the end of the notebook. A two-sample rank test assumes the two samples share no
observation, and this one observation sits in both; the final section measures how far the
effect size moves once it is removed. The defect is visible only by counting rows before
using them.

### If you see this

```
ValueError: cannot reindex on an axis with duplicate labels
```

`Repo` was set as the index and pandas was then asked to align on it. Seven labels are not
unique, so there is no single row to align to. Either deduplicate with
`drop_duplicates(subset="Repo")` or keep the default integer index and select with a boolean
mask.

#%% code
df[df["Repo"] == "scratch-blocks"]

#%% md
## Two formulas with the same name

The retention ratio compresses the two rates into one signed number. The paper defines it
at `paper.txt:384-386` as

```
Retention Ratio(i) = (Join Rate(i) - Leave Rate(i)) / (Join Rate(i) + Leave Rate(i))
```

`scott_knott.py` computes exactly that on line 19, stores it in a column named `JoinRatio`,
and plots it under the y-axis label `Retention Ratio`: one quantity under two names inside a
96-line file.

A sibling script in the same repository uses `J / (J + L)` instead, which is a different
number. The next cell computes both on the same 217 rows. Expect the signed version to run
from about -0.24 to about 0.59, and the share version from about 0.38 to about 0.80.

#%% code
signed = (df[JOIN] - df[LEAVE]) / (df[JOIN] + df[LEAVE])
share = df[JOIN] / (df[JOIN] + df[LEAVE])

print(f"(J-L)/(J+L)  min {signed.min():>7.4f}  median {signed.median():>7.4f}  max {signed.max():>7.4f}")
print(f"J/(J+L)      min {share.min():>7.4f}  median {share.median():>7.4f}  max {share.max():>7.4f}")

#%% md
The paper states that the metric "ranges from -1 (indicating more contributors left than
joined) to +1 (indicating more contributors joined than left), with values near zero
suggesting a balanced turnover" (`paper.txt:387-389`). A quantity bounded at 0 and 1 and
centred at 0.5 cannot be that quantity. The stated range identifies the signed formula.

The two are not independent. Dividing numerator and denominator of `J/(J+L)` by `J+L` and
comparing against the signed version gives `share = (signed + 1) / 2`, an affine map, which
the next cell checks.

#%% code
print("share == (signed + 1) / 2 ?", np.allclose(share, (signed + 1) / 2, equal_nan=True))
print("largest disagreement:", float((share - (signed + 1) / 2).abs().max()))

#%% md
The largest disagreement across the 216 rows where both are defined is 1.1e-16, which is
floating-point agreement.

The two formulas therefore rank those 216 projects identically, and any test sensitive only
to order, Mann-Whitney U for instance, returns the same answer under either. What changes is
where zero sits, and therefore what a sign means. Under `(J-L)/(J+L)` a negative number
states that the project lost more contributors than it gained: `boost` scores -0.2414, the
lowest in the file, and the sign carries the finding. The same project under `J/(J+L)`
scores 0.3793, which announces nothing about which side of balance it falls on.

Prefer the formula whose zero has a meaning.

#%% code
print("rows where (J-L)/(J+L) is undefined:", int(signed.isna().sum()))
print(df[(df[JOIN] + df[LEAVE]) == 0].to_string(index=False))

#%% md
One row divides by zero. `HandBrake`, a conventional OSS project, has an average join rate
of exactly 0.0 and an average leave rate of exactly 0.0, so the denominator vanishes and
pandas returns `NaN`.

Zero on both rates does not indicate a dead project. It indicates that no contributor
arrived and none departed across every window measured, the signature of a small stable
team. The retention ratio is undefined for it, and `scott_knott.py` line 25 drops it with
`.dropna()` before clustering. Notebook 12 counts the consequences.

The quadrant classification below uses the two raw rates rather than the ratio, so
`HandBrake` survives into every count on this page.

## Figure: the two formulas side by side

Two panels carry the same 216 defined values as histograms with the meaningful centre
marked. The left panel's centre line is 0, the right panel's is 0.5.

#%% code
fig, axes = plt.subplots(1, 2, figsize=(10, 4))

for ax, values, centre, name in [
    (axes[0], signed, 0.0, "(J - L) / (J + L)"),
    (axes[1], share, 0.5, "J / (J + L)"),
]:
    ax.hist(values.dropna(), bins=30, color=OSS4SG, alpha=0.75)
    ax.axvline(centre, color="#1E293B", linewidth=1.6, linestyle="--")
    finish(ax, title=name, xlabel="Retention ratio", ylabel="Projects (of 216)")
    ax.set_ylim(0, 38)

fig.tight_layout()

#%% code
savefig(fig, "../figures/10-two-formulas.png")

#%% md
The two distributions have the same shape, shifted and rescaled. The dashed line marks the
point at which joins balance leaves. On the left it is a boundary from which a sign can be
read; on the right it is 0.5, a value the reader has to be told about. That difference
accounts for the paper's own prose committing to a range of -1 to +1.

## Predict before you split

The paper classifies stability with a median split, `paper.txt:364-365`:

> We then classify a project's stability by using the median join and leave rates as
> thresholds per category.

"Per category" means one median pair computed inside OSS4SG and a different pair computed
inside conventional OSS.

The published OSS4SG sticky share, the paper's name for a low leave rate, is 63.4%. State
whether the per-category rule is expected to land above that figure, below it, or on it
before running anything below.

#%% md
## The global split first

The rule the paper does not state computes a single median pair once across all 217
projects and applies it to both ecosystems.

Both comparisons use `>` on both axes, so a project sitting exactly on a median counts as
low, and that case occurs here. 217 is odd, so each median is an observed value:
`liberapay.com` sits exactly on the global join median and `sugar` exactly on the global
leave median. Under `>=` both leave Stable, but only one costs a sticky point:
`liberapay.com` becomes Attractive, which is still sticky, while `sugar` becomes
Unattractive, which is not. The OSS4SG sticky count falls from 91 to 90, that is, from 63.2%
to 62.5%.

A tie-handling rule costs one sentence in a methods section and accounts for 0.7 points of
a published percentage.

`.median()` on a Series returns the median of that column [6]. Expect a join median near
0.1812 and a leave median near 0.1688.

#%% code
median_join = df[JOIN].median()
median_leave = df[LEAVE].median()

print(f"global median join rate:  {median_join:.6f}")
print(f"global median leave rate: {median_leave:.6f}")

#%% code
print(df.groupby("ecosystem")[[JOIN, LEAVE]].median().round(6).to_string())

#%% md
Three median pairs are now available, and the global one is not near halfway between the
other two.

The global join median of 0.181235 sits above OSS4SG's 0.159412 and below conventional
OSS's 0.267308, closer to the OSS4SG value because 144 of the 217 rows are OSS4SG. Pooling
two groups of unequal size draws the pooled median toward the larger one, which is why the
choice of rule changes the answer.

### Exercise 1

Recompute the global median join rate into `my_median_join` and check it to six decimals.
One line of pandas, over the whole table rather than one ecosystem.

#%% code
my_median_join = df[JOIN].median()

close_to(
    my_median_join,
    0.181235,
    1e-6,
    "The global median join rate over all 217 rows is 0.181235. If you got 0.159412 you "
    "filtered to OSS4SG first, and if you got 0.267308 you filtered to conventional OSS. "
    "The word global means every row in the file, both ecosystems together.",
)

#%% md
<details><summary>Solution</summary>

```python
my_median_join = df[JOIN].median()
```

The two per-ecosystem medians are 0.159412 for OSS4SG and 0.267308 for conventional OSS,
and neither is the global one. The median of a pooled sample is not the average of the two
sub-medians, and with 144 rows on one side and 73 on the other the pooled value sits nearer
the larger group.

</details>

## Four profiles from two medians

Two binary comparisons produce four boxes. `np.select` picks one result per row from a list
of conditions, evaluated in order, with a fallback for rows no condition matched [7]. The
paper names all four at `paper.txt:366-368`: Stable is low join and low leave, Unstable is
high join and high leave, Attractive is high join and low leave, Unattractive is low join
and high leave. The model comes from Ferreira et al.'s work on turnover among core
developers [4].

Two further labels are derived rather than measured. Magnetic means high join rate, so
Unstable plus Attractive. Sticky means low leave rate, so Stable plus Attractive. Attractive
projects are both, which is why the two shares can sum past 100.

#%% code
def classify(frame, join_cut, leave_cut):
    """Assign the four Ferreira profiles. Ties on a median count as low."""
    hi_join = frame[JOIN] > join_cut
    hi_leave = frame[LEAVE] > leave_cut
    return np.select(
        [~hi_join & ~hi_leave, hi_join & hi_leave, hi_join & ~hi_leave],
        ["Stable", "Unstable", "Attractive"],
        default="Unattractive",
    )

#%% code
df["profile"] = classify(df, median_join, median_leave)
df["profile"].value_counts().to_frame("projects")

#%% md
## Predict before you count

Every one of the 217 rows now carries a profile.

State which quadrant holds the most conventional OSS projects and roughly what share, then
state the same for OSS4SG. The paper's headline claim is that OSS4SG communities keep their
people while conventional OSS replaces them; reason from that claim, and afterwards note
whether the share was close or only the direction.

`pd.crosstab` counts rows for every combination of two columns [8]. Expect four columns of
counts and two rows in the cell below.

#%% code
counts = pd.crosstab(df["ecosystem"], df["profile"])
shares = (counts.div(counts.sum(axis=1), axis=0) * 100).round(1)

print(counts.to_string())
print()
print(shares.to_string())

#%% md
The two diagonal corners carry the result. 86 of 144 OSS4SG projects are Stable, which is
59.7%. 52 of 73 conventional OSS projects are Unstable, which is 71.2%. The paper reports
60% and 74% (`paper.txt:573-574`).

The middle two quadrants are nearly empty on both sides: 5 Attractive and 4 Unattractive
among the OSS4SG rows, 2 and 3 among the conventional ones, nine and five projects out of
144 and 73. The paper does not report this. Join rate and leave rate move together tightly
enough that almost nothing lands off the diagonal, so the four-box model performs a
one-dimensional split with extra steps.

#%% code
df["sticky"] = df["profile"].isin(["Stable", "Attractive"])
df["magnetic"] = df["profile"].isin(["Unstable", "Attractive"])

derived = df.groupby("ecosystem")[["sticky", "magnetic"]].mean().mul(100).round(1)
derived["n"] = df.groupby("ecosystem").size()
print(derived.to_string())

#%% md
63.2% of OSS4SG projects are sticky and 74.0% of conventional OSS projects are magnetic.

The next cell places all four beside what the paper prints. `compare_to_paper` writes the
two numbers on one line and ends in `matches` or `DIFFERS`, and it takes a tolerance because
these are percentages and exact agreement is not expected.

#%% code
published = [
    ("OSS4SG Stable", shares.loc["OSS4SG", "Stable"], 60.0),
    ("OSS Unstable", shares.loc["OSS", "Unstable"], 74.0),
    ("OSS4SG sticky", derived.loc["OSS4SG", "sticky"], 63.4),
    ("OSS magnetic", derived.loc["OSS", "magnetic"], 75.4),
]

for label, computed, paper in published:
    compare_to_paper(label, computed, paper, tol=1.0)

#%% md
Two of the four sit within a point and print `matches`. The other two print `DIFFERS`, by
2.8 points on OSS Unstable and 1.4 on OSS magnetic.

That gap cannot be closed from this file. The published percentages are computed over the
paper's full project set, which `paper.txt:213` states as 91 OSS and 198 OSS4SG and Table 1
confirms on its Remaining row (`paper.txt:256`). This file holds 144 and 73. Different
denominators produce different percentages from the same rule, and no amount of threshold
tuning changes that.

The sticky figure settles it outright. 63.4% of 144 projects would be 91.3 projects, and a
project count is an integer. The next cell prints the three integer counts nearest to it.

#%% code
for k in [90, 91, 92]:
    print(f"{k:>3} of 144 = {k / 144 * 100:.4f}%")

print("\npaper publishes 63.4%")
print(f"63.4% of 144 = {0.634 * 144:.2f} projects")

#%% md
91 projects out of 144 is 63.1944%, and 92 is 63.8889%. No integer lies between them, so
no subset of these 144 projects, under any threshold rule whatsoever, produces 63.4%. The
published figure comes from a project set that is not in this repository.

## The rule the paper actually states

The next cell runs the per-category split described at `paper.txt:364-365`: two medians
inside OSS4SG, two different medians inside conventional OSS, each ecosystem cut against its
own. Compare the direction it produces against the direction predicted above.

#%% code
per_cat = df.copy()
per_cat["profile"] = ""

for eco, group in per_cat.groupby("ecosystem"):
    per_cat.loc[group.index, "profile"] = classify(group, group[JOIN].median(), group[LEAVE].median())

per_cat["sticky"] = per_cat["profile"].isin(["Stable", "Attractive"])
per_cat["magnetic"] = per_cat["profile"].isin(["Unstable", "Attractive"])

print(per_cat.groupby("ecosystem")[["sticky", "magnetic"]].mean().mul(100).round(1).to_string())

#%% md
50.7% sticky for OSS4SG, and 49.3% magnetic for conventional OSS.

Both sit within a point of half, which is what a median split does by definition when it is
applied inside the group it then describes: a share derived from one median lands at 50%,
give or take the projects sitting between two medians. Under this rule the two ecosystems
return nearly the same number, and the paper's stability finding disappears.

Set beside the four published values, this rule reproduces nothing: 50.7 against 63.4, and
49.3 against 75.4. The global rule reproduces all four within 2.8 points. The sentence at
`paper.txt:364-365` therefore does not describe the computation that produced the numbers at
`paper.txt:573-577`. That is the finding, and reporting it is more useful than tuning it
away.

### If the quadrant counts come back empty

A `crosstab` or a `value_counts` that returns nothing, or a share of 0.0 in every cell,
almost always means the comparison ran against a different frame than the one that was
filtered. The cell above builds `per_cat` and loops over `per_cat.groupby("ecosystem")`,
writing back through `per_cat.loc[group.index, ...]`. Writing `df.loc[...]` there instead
lands the profiles on the wrong table and leaves `per_cat["profile"]` as the empty strings
it was initialised with. No error is raised; there is only a column of `""`.

Check with `per_cat["profile"].value_counts()` before taking any share of it.

#%% md
### Exercise 2

Assert the per-category sticky share for OSS4SG. The assertion passes and the paper's number
still does not appear.

#%% code
per_category_sticky = round(per_cat.loc[per_cat.ecosystem == "OSS4SG", "sticky"].mean() * 100, 1)

close_to(
    per_category_sticky,
    50.7,
    0.05,
    "The paper's stated rule gives 50.7% sticky for OSS4SG, not the published 63.4%. If you "
    "got 63.2 you used the global medians instead of the per-category ones. If you got 49.3, "
    "your comparison is >= rather than >, which moves every project sitting exactly on a "
    "median into the high group.",
)

#%% md
<details><summary>Solution</summary>

```python
per_category_sticky = round(
    per_cat.loc[per_cat.ecosystem == "OSS4SG", "sticky"].mean() * 100, 1
)
```

73 of 144 OSS4SG projects. The equivalent global-median count is 91 of 144, so switching the
threshold rule moves 18 projects across the leave-rate line, which accounts for the whole
distance between 50.7% and 63.2%.

</details>

### Exercise 3

Classify one project by hand. `SORMAS-Project` is an OSS4SG row with a join rate of 0.216195
and a leave rate of 0.146582. Compare each against the global medians printed earlier and
put the resulting profile name in `sormas_profile`, spelled exactly as the four names are
spelled above.

#%% code
sormas = df[df["Repo"] == "SORMAS-Project"].iloc[0]
sormas_profile = "Attractive"

check(
    sormas_profile == sormas["profile"],
    "Compare 0.216195 against the global median join rate 0.181235, and 0.146582 against "
    "the global median leave rate 0.168802. High join and low leave is Attractive. If you "
    "answered Unstable you read the leave rate as above its median; if you answered Stable "
    "you read the join rate as below its median.",
)

#%% md
<details><summary>Solution</summary>

```python
sormas_profile = "Attractive"
```

Join 0.216195 is above 0.181235, so high join. Leave 0.146582 is below 0.168802, so low
leave. High join and low leave is Attractive, which makes this project both magnetic and
sticky, and one of only five OSS4SG rows in that quadrant.

</details>

## Figure: the paper's Figure 3, rebuilt

One panel per ecosystem, join rate on the y-axis and leave rate on the x-axis, the two
global medians drawn as lines, the four quadrants shaded in the series colours and named in
their corners. A kernel density estimate under the dots shows where the mass sits, which a
scatter of 144 overlapping points does not, and `seaborn.kdeplot` draws one from a pair of
coordinates [9].

Two cells build the figure: the first draws and titles the panels, the second adds the
median lines and the quadrant names. Both axes are fixed to run from 0 to 0.62 so that the
two panels share a scale. A fixed frame can exclude a project, so the first cell counts the
rows falling outside it, names them, and writes the count into the panel title.

#%% code
fig3, axes3 = plt.subplots(1, 2, figsize=(11, 5), sharex=True, sharey=True)
limit = 0.62

for ax, eco, colour in [(axes3[0], "OSS4SG", OSS4SG), (axes3[1], "OSS", OSS)]:
    sub = df[df["ecosystem"] == eco]
    off = sub[(sub[LEAVE] > limit) | (sub[JOIN] > limit)]
    sns.kdeplot(x=sub[LEAVE], y=sub[JOIN], ax=ax, fill=True, levels=6,
                color=colour, alpha=0.45, warn_singular=False)
    ax.scatter(sub[LEAVE], sub[JOIN], s=16, color=colour, edgecolor="white", linewidth=0.4)
    ax.set_xlim(0, limit)
    ax.set_ylim(0, limit)
    caption = f"{eco} ({len(sub)} projects)"
    if len(off):
        caption = f"{eco} ({len(sub)} projects, {len(off)} outside the frame)"
    finish(ax, title=caption, xlabel="Average leave rate", ylabel="Average join rate")
    for name, x, y in off[["Repo", LEAVE, JOIN]].itertuples(index=False):
        print(f"{eco}: {name} at leave {x:.4f}, join {y:.4f} is outside the 0 to {limit} frame")

#%% code
corners = {"Stable": (0.02, 0.02), "Unattractive": (0.60, 0.02),
           "Attractive": (0.02, 0.60), "Unstable": (0.60, 0.60)}

for ax in axes3:
    ax.axvline(median_leave, color="#1E293B", linewidth=1.2, linestyle="--")
    ax.axhline(median_join, color="#1E293B", linewidth=1.2, linestyle="--")
    for name, (x, y) in corners.items():
        ax.text(x, y, name, color=QUADRANT_COLORS[name], fontsize=9, weight="bold",
                ha="left" if x < 0.3 else "right", va="bottom" if y < 0.3 else "top")

fig3.suptitle("Project stability quadrants, global median thresholds", x=0.02, ha="left")
fig3.tight_layout()
savefig(fig3, "../figures/10-quadrants.png")
fig3

#%% md
The two clouds sit on the same diagonal at different points along it. OSS4SG accumulates
below both median lines, in the Stable corner, and conventional OSS above both, in the
Unstable corner. Almost nothing in either panel is off the diagonal, which restates the
near-empty middle quadrants counted earlier.

Both axes start at zero, which matters more here than on a bar chart. Rescaling each axis to
the range of its own data would place the median lines near the middle of the frame and make
the two clouds appear far apart, when the distance between the two ecosystems is about 0.1.

The frame stops at 0.62, and one project falls past it. `hibernate-orm`, a conventional OSS
row with an average leave rate of 0.8818 and an average join rate of 0.8750, is clipped out
of the right-hand panel, which is why that title reads 73 projects with 1 outside the frame.
The density estimate is still fitted on all 73 rows, so the clipped project shapes the
contours without appearing as a dot: it raises the conventional OSS standard deviation of
the leave rate from 0.1264 to 0.1452 and of the join rate from 0.1200 to 0.1387, and
`seaborn.kdeplot` sets its bandwidth from those. An axis limit removes a point from the
scatter and leaves it in every statistic drawn underneath. Report the limit whenever data
sits beyond it.

#%% code
order = ["Stable", "Attractive", "Unattractive", "Unstable"]
x = np.arange(len(order))

fig4, ax4 = plt.subplots(figsize=(8, 4.5))
ax4.bar(x - 0.19, shares.loc["OSS4SG", order], 0.38, label="OSS4SG (144)", color=OSS4SG)
ax4.bar(x + 0.19, shares.loc["OSS", order], 0.38, label="Conventional OSS (73)", color=OSS)
ax4.set_xticks(x, order)
ax4.set_ylim(0, 85)
label_bars(ax4, fmt="{:.1f}")
finish(ax4, title="Share of projects in each stability profile",
       xlabel="Profile (global median thresholds)", ylabel="Projects (%)", legend=True)
savefig(fig4, "../figures/10-profiles.png")

#%% md
The gap at Stable is 37.8 points and the gap at Unstable is 37.2, and the two middle
profiles hold under 7% of either ecosystem.

A reader given only the two published sentences, 60% Stable and 74% Unstable, would picture
four populated quadrants with the mass leaning two ways. The bar chart shows two live
categories and two vestigial ones on this data.

## Is the difference real

Two shares out of a median split are not a test. The paper claims the stability difference
carries "strong statistical significance (p < 0.001) and a large effect size"
(`paper.txt:571-572`), and the rates themselves are what to test. Notebook 11 builds
Mann-Whitney U and Cliff's delta properly; here `scipy.stats.mannwhitneyu` [10] and the
lab's own `cliffs_delta` are imported and run.

The cell below runs the comparison on two frames. The first is the 217 rows as shipped. The
second holds one row per repository per ecosystem and drops `scratch-blocks` from both,
because a two-sample rank test assumes the two samples share no observation and that
repository is filed under each. Expect four p-values far below 0.001 and four deltas beyond
the paper's large threshold of 0.474 [5].

#%% code
from scipy.stats import mannwhitneyu
from scripts.stats_tests import cliffs_delta, magnitude

disjoint = df[df["Repo"] != "scratch-blocks"].drop_duplicates(subset=["Repo", "SG"])

for tag, frame in [("as shipped", df), ("one row per repository", disjoint)]:
    a = frame[frame.ecosystem == "OSS4SG"]
    b = frame[frame.ecosystem == "OSS"]
    print(f"{tag}: {len(a)} OSS4SG rows against {len(b)} conventional OSS rows")
    for column in [JOIN, LEAVE]:
        _, p = mannwhitneyu(a[column], b[column], alternative="two-sided")
        d = cliffs_delta(a[column].values, b[column].values)
        print(f"  {column:<20} p = {p:.3g}   Cliff's delta = {d:+.4f} ({magnitude(d)})")

#%% md
All four p-values sit below 1e-8 and all four effect sizes are large. The join rate is where
the two frames separate. On the rows as shipped its delta is -0.4835, which clears the 0.474
boundary by 0.0095; on the disjoint frame it is -0.4935, which clears by 0.0195. Deleting
six repeated rows and both copies of one repository therefore moves the delta by 0.0100,
more than the margin the shipped frame reports. The magnitude label survives, but a margin
smaller than the shift its own duplicates produce is not a quantity to quote on its own. The
leave rate has room either way, -0.5081 clearing by 0.0341 and -0.5126 by 0.0386.

The disjoint frame is itself a choice, not a deduction. Five of the six repeated rows are
byte-identical, so collapsing them changes nothing; the `platform` pair carries two
different rate pairs, and `drop_duplicates` keeps the earlier one for no reason beyond its
position in the file.

The deltas are negative, which under this argument order places OSS4SG lower on both rates.
A lower leave rate is the sticky half of the paper's claim. The lower join rate is the part
the summary sentence omits: OSS4SG projects are not only losing fewer people, they are
taking in fewer. The medians show the same thing, 0.159412 for OSS4SG against 0.267308 for
conventional OSS.

## The scripted equivalent

Everything above is implemented in `scripts/join_leave.py`, which takes a stage and a
threshold rule on the command line and prints the comparison table. Import it here rather
than shelling out, so the numbers come from the same kernel.

#%% code
from scripts.join_leave import load, classify as script_classify, summarise

script_output = summarise(script_classify(load("all"), thresholds="global"))
print(script_output.to_string(index=False))

#%% code
from pathlib import Path

keep = ["Repo", "ecosystem", JOIN, LEAVE, "profile", "sticky", "magnetic"]
out = Path("../data/derived/quadrants.csv")
out.parent.mkdir(parents=True, exist_ok=True)
df[keep].to_csv(out, index=False)

print(f"wrote {out}, {len(df)} rows")

#%% md
The same four percentages come from a file that runs in a terminal as
`python scripts/join_leave.py`, and `--thresholds per-category` reruns the whole computation
under the paper's stated rule. Two flags and one command produce in five lines of output the
discrepancy this notebook took fifty-seven cells to establish.

Notebook 12 takes the retention ratio built here, cuts the projects into early, mid and late
life stages, and runs the lab's own Scott-Knott implementation over the six groups. That
notebook reproduces the paper exactly.

#%% md
## References

[1] M. Ouf, S. Noei, Z. Van Iterson, M. Guizani, and Y. Zou, "An Empirical Analysis of
Community and Coding Patterns in OSS4SG vs. Conventional OSS," 2026. ACM, New York, NY,
USA, 13 pages. Replication package: https://doi.org/10.5281/zenodo.16337983

[2] T. Bock, A. Schmid, and S. Apel, "Measuring and modeling group dynamics in open-source
software development: A tensor decomposition approach," *ACM Transactions on Software
Engineering and Methodology*, vol. 31, no. 2, pp. 1-50, 2021.

[3] J. Jamieson, N. Yamashita, and E. Foong, "Predicting open source contributor turnover
from value-related discussions: An analysis of GitHub issues," in *Proceedings of the 46th
IEEE/ACM International Conference on Software Engineering*, 2024, pp. 1-13.

[4] F. Ferreira, L. L. Silva, and M. T. Valente, "Turnover in Open-Source Projects: The Case
of Core Developers," in *Proceedings of the XXXIV Brazilian Symposium on Software
Engineering (SBES)*, ACM, 2020, pp. 447-456.

[5] G. Macbeth, E. Razumiejczyk, and R. D. Ledesma, "Cliff's Delta Calculator: A
non-parametric effect size program for two groups of observations," *Universitas
Psychologica*, vol. 10, no. 2, pp. 545-555, 2011.

[6] pandas development team, "pandas.Series.median." [Online]. Available:
https://pandas.pydata.org/docs/reference/api/pandas.Series.median.html

[7] NumPy developers, "numpy.select." [Online]. Available:
https://numpy.org/doc/stable/reference/generated/numpy.select.html

[8] pandas development team, "pandas.crosstab." [Online]. Available:
https://pandas.pydata.org/docs/reference/api/pandas.crosstab.html

[9] Seaborn developers, "seaborn.kdeplot." [Online]. Available:
https://seaborn.pydata.org/generated/seaborn.kdeplot.html

[10] SciPy developers, "scipy.stats.mannwhitneyu." [Online]. Available:
https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.mannwhitneyu.html
