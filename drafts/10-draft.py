#%% md
# 10. Join, leave, and the four quadrants

By the end of this page you will have rebuilt Figure 3 of the paper [1] from the dataset
behind it: every project as a dot, join rate on one axis, leave rate on the other, the two
median lines crossing them into four named quadrants. Four percentages come out of that
picture, and the paper publishes all four.

All four land within 2.8 points. None of them lands exactly, and one of them provably
cannot, for a reason you can prove with a division.

The larger point is the method sentence. The paper says, at `paper.txt:364-365`, that the
thresholds are "the median join and leave rates as thresholds per category". You will
apply that rule, watch it produce numbers that match nothing published, then apply a
different rule that reproduces all four. Which one describes what the paper's numbers came
from is a question the data answers and the prose does not.

`paper.txt` is a text extraction of the published PDF and is not redistributable here, so
every `paper.txt:NNN` pointer on this page indexes the authors' own copy rather than a file
you can open from this repository.

Five ideas: a rolling window, a join rate, a leave rate, a retention ratio, and a median
split.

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

This notebook does not build join and leave rates out of raw commits. Notebook 09 got you
to a per-contributor activity table; the study's own
`join_leave_from_contributors.py` turns that table into two per-project averages, and those
averages are what ships in `data/sample/`.

The two rates are defined in the paper at `paper.txt:355-360`. In each three-month window
`t`:

- Join Rate(t) = new contributors in window t, divided by total contributors active in
  window t.
- Leave Rate(t) = contributors leaving in window t, divided by total contributors active in
  window t.

Both share a denominator. That matters more than it looks: a rate of 0.25 means one active
contributor in four, not one contributor in four of everyone who ever touched the project.
A project with three active people and one newcomer scores 0.33, the same as a project
with three hundred active people and a hundred newcomers.

The window is three months because prior work on open source group dynamics uses that
grain [2]. The file averages every window into one number per project.

#%% code
df = pd.read_csv("../data/sample/join_leave_all_stages.csv")
df["ecosystem"] = df["SG"].map({1: "OSS4SG", 0: "OSS"})

print(df.shape)
print(df["ecosystem"].value_counts().to_string())

#%% md
217 rows, 144 of them OSS4SG and 73 conventional OSS. The `SG` column is the group flag,
1 for social good and 0 for conventional, and mapping it to a readable name once at the
top saves writing `SG == 1` forty times.

Look at the column names in the next cell before you type any of them.

### If you see this

```
KeyError: 'Average Join rate'
```

The column is `Average Join Rate`, with a capital R. Column names in this file carry
spaces and title case, and pandas matches them exactly. Two habits kill this error for
good: assign the strings to constants once, as the next cell does, and read the output of
`.columns` rather than remembering it.

#%% code
JOIN = "Average Join Rate"
LEAVE = "Average Leave Rate"

print(list(df.columns))
df.head(3)

#%% md
## The five months that are not five months

Three constants govern the pipeline that produced these numbers, and they are worth
stating in the open because one of them does not do what its name says.

From `join_leave_from_contributors.py`, lines 18, 19 and 22: `BUFFER_MONTHS = 5`,
`WINDOW_MONTHS = 3`, `CUTOFF_DATE = datetime(2024, 10, 31, 23, 59, 59)`. The buffer
implements the paper's departure rule at `paper.txt:361-363`: a contributor counts as
having left if they have not committed for at least five months after window `t`, which is
what separates a real departure from a summer holiday [3].

Line 97 of that file applies the constant like this:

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

Three days out of 150 will not move a project between quadrants, and this notebook does
not claim it did. What is worth carrying forward is the shape of the thing: a constant
named in months, applied in days, at a fixed thirty days per month. The same file defines a
proper `add_months` helper on line 36 and uses it elsewhere for the window boundaries, so
the author had the calendar arithmetic in hand and did not reach for it here.

Write the rule in the units you will apply it in, or convert it in one named place.

## 217 rows, how many projects

Before any median gets taken, count what is being taken over.

#%% code
print("rows:           ", len(df))
print("distinct repos: ", df["Repo"].nunique())

repeated = df[df["Repo"].duplicated(keep=False)].sort_values("Repo")
print(repeated.to_string(index=False))

#%% md
Seven names appear twice, so 217 rows describe 210 repositories. Five of the seven pairs are
byte-identical rows in the same ecosystem, which notebook 00 met in a different file and
notebook 08 chases down. A sixth, `platform`, appears twice in OSS4SG carrying two
different pairs of rates, so one of those two rows is measuring something the other is not.

The seventh is different, and it is worth a hard look. `scratch-blocks` appears once with
`SG = 1` and once with `SG = 0`, carrying the same join rate and the same leave rate in
both rows. One repository is sitting in both ecosystems at once, contributing a dot to the
OSS4SG side of every figure below and another to the conventional OSS side. Whatever
produced these rows treated it as two projects.

That one row moves the conventional OSS Unstable share by 0.99 points, from 52 of 73 to 52
of 72, so nothing on this page turns on it. Left in place through a paired test it would
break independence, and that is the kind of thing you find only by counting rows before you
use them.

### If you see this

```
ValueError: cannot reindex on an axis with duplicate labels
```

You set `Repo` as the index and then asked pandas to align on it. Seven of the labels are
not unique, so there is no single row to align to. Either deduplicate first with
`drop_duplicates(subset="Repo")` or keep the default integer index and select with a
boolean mask.

#%% code
df[df["Repo"] == "scratch-blocks"]

#%% md
## Two formulas with the same name

The retention ratio compresses the two rates into one signed number. The paper defines it
at `paper.txt:384-386` as

```
Retention Ratio(i) = (Join Rate(i) - Leave Rate(i)) / (Join Rate(i) + Leave Rate(i))
```

and the lab's `scott_knott.py` computes exactly that on line 19, storing it in a column it
names `JoinRatio` and then plotting it under the y-axis label `Retention Ratio`. One
quantity, two names, in a 96-line file.

A sibling script in the same repository uses `J / (J + L)` instead. That is a different
number, and the next cell computes both on the same 217 rows so the difference is on the
screen rather than in a sentence. Expect the signed version to run from about -0.24 to
about 0.59, and the share version from about 0.38 to about 0.80.

#%% code
signed = (df[JOIN] - df[LEAVE]) / (df[JOIN] + df[LEAVE])
share = df[JOIN] / (df[JOIN] + df[LEAVE])

print(f"(J-L)/(J+L)  min {signed.min():>7.4f}  median {signed.median():>7.4f}  max {signed.max():>7.4f}")
print(f"J/(J+L)      min {share.min():>7.4f}  median {share.median():>7.4f}  max {share.max():>7.4f}")

#%% md
The paper states the metric "ranges from -1 (indicating more contributors left than joined)
to +1 (indicating more contributors joined than left), with values near zero suggesting a
balanced turnover" (`paper.txt:387-389`). A quantity bounded at 0 and 1 and centred at 0.5
cannot be that quantity. The stated range identifies the formula, and it is the signed one.

The two are not independent, though, and the relationship is worth deriving rather than
asserting. Divide the top and bottom of `J/(J+L)` by `J+L`, and compare against the signed
version, and you get `share = (signed + 1) / 2`. An affine map. Check it.

#%% code
print("share == (signed + 1) / 2 ?", np.allclose(share, (signed + 1) / 2, equal_nan=True))
print("largest disagreement:", float((share - (signed + 1) / 2).abs().max()))

#%% md
The largest disagreement across the 216 rows where both are defined is 1.1e-16, which is
floating point saying yes.

So the two formulas rank those 216 projects identically. Any test that only cares about order,
Mann-Whitney U for instance, gives the same answer under either. What changes is where zero
sits, and therefore what a sign means. Under `(J-L)/(J+L)` a negative number says this
project lost more contributors than it gained, which is a sentence you can put in a paper.
`boost` scores -0.2414, the lowest in the file, and the sign carries the finding. Put the
same project through `J/(J+L)` and it scores 0.3793, and nothing about 0.3793 announces
which side of balance it falls on.

Pick the one whose zero means something.

#%% code
print("rows where (J-L)/(J+L) is undefined:", int(signed.isna().sum()))
print(df[(df[JOIN] + df[LEAVE]) == 0].to_string(index=False))

#%% md
One row divides by zero. `HandBrake`, a conventional OSS project, has an average join rate
of exactly 0.0 and an average leave rate of exactly 0.0, so the denominator vanishes and
pandas returns `NaN`.

Zero on both rates does not mean the project is dead. It means no contributor arrived and
none departed across every window that was measured, which is what a small stable team
looks like. The retention ratio has nothing to say about it either way, and
`scott_knott.py` line 25 drops it with `.dropna()` before clustering. Notebook 12 counts the consequences.

The quadrant classification below uses the two raw rates and not the ratio, so `HandBrake`
survives into every count on this page.

## Figure: the two formulas side by side

Two panels, the same 216 defined values in both, drawn as histograms with the meaningful
centre marked. The left panel's centre line is 0, the right panel's is 0.5.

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
Same shape, same 216 dots' worth of mass, shifted and squashed. The dashed line is where
"joins balance leaves" falls in each. On the left it is a boundary you can read a sign off.
On the right it is an arbitrary-looking 0.5 that a reader has to be told about.

That is the entire practical difference, and it is enough to explain why the paper's own
prose commits to a range of -1 to +1.

## Predict before you split

The paper classifies stability with a median split, `paper.txt:364-365`:

> We then classify a project's stability by using the median join and leave rates as
> thresholds per category.

"Per category" means one median pair computed inside OSS4SG and a different pair computed
inside conventional OSS. Read that sentence twice, then predict.

You know the published figure for the OSS4SG sticky share, the paper's name for a low leave
rate: 63.4%. Write down whether you expect the per-category rule to land above it, below it,
or on it. Commit to a direction before you run anything.

#%% md
## The global split first

Start with the other rule, the one the paper does not state: a single median pair computed
once across all 217 projects, applied to both ecosystems.

Both comparisons use `>` on both axes, so a project sitting exactly on a median counts as
low. That is not a hypothetical. 217 is odd, so each median is an observed value:
`liberapay.com` sits exactly on the global join median and `sugar` exactly on the global
leave median. Switch both comparisons to `>=` and both of them leave Stable, but only one
costs a sticky point: `liberapay.com` becomes Attractive, which is still sticky, while
`sugar` becomes Unattractive, which is not. The OSS4SG sticky count falls from 91 to 90,
which is 63.2% to 62.5%.

Nobody will thank you for a footnote about tie handling. Everybody will notice a number that
moved by 0.7 points for a reason the methods section never mentions.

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
Three median pairs now, and the global one is nowhere near halfway between the other two.

The global join median of 0.181235 sits above OSS4SG's 0.159412 and below conventional
OSS's 0.267308, closer to the OSS4SG value because 144 of the 217 rows are OSS4SG. Pooling
two groups of unequal size drags the pooled median toward the larger one, which is exactly
why the choice of rule changes the answer.

### Exercise 1

Recompute the global median join rate yourself into `my_median_join`, and check it to six
decimals. One line of pandas, over the whole table and not one ecosystem.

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
and neither is the global one. A median of a pooled sample is not the average of the two
sub-medians, and with 144 rows on one side and 73 on the other the pooled value sits nearer
the larger group.

</details>

## Four profiles from two medians

Two binary comparisons make four boxes. `np.select` picks one result per row from a list
of conditions, evaluated in order, with a fallback for rows no condition matched [7], which
is how three comparisons become four labels. The paper names all four at
`paper.txt:366-368`: Stable is low join and low leave, Unstable is high join and high leave,
Attractive is high join and low leave, Unattractive is low join and high leave. The model
comes from Ferreira et al.'s work on turnover among core developers [4].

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

You now have a profile on every one of the 217 rows.

Predict which quadrant holds the most conventional OSS projects, and roughly what share.
Then predict the same for OSS4SG. The paper's headline claim is that OSS4SG communities keep
their people while conventional OSS replaces them, so use that claim to reason with, and
notice afterwards whether your share was close or whether you only got the direction.

`pd.crosstab` counts rows for every combination of two columns [8]. Expect four columns of
counts and two rows in the cell below.

#%% code
counts = pd.crosstab(df["ecosystem"], df["profile"])
shares = (counts.div(counts.sum(axis=1), axis=0) * 100).round(1)

print(counts.to_string())
print()
print(shares.to_string())

#%% md
Read the two diagonal corners. 86 of 144 OSS4SG projects are Stable, which is 59.7%. 52 of
73 conventional OSS projects are Unstable, which is 71.2%. The paper reports 60% and 74%
(`paper.txt:573-574`).

The middle two quadrants are nearly empty on both sides: 5 Attractive and 4 Unattractive
among the OSS4SG rows, 2 and 3 among the conventional ones. Nine and five projects out of
144 and 73. That is the real story of this figure and the paper does not tell it. Join rate
and leave rate move together so tightly that almost nothing lands off the diagonal, so the
four-box model is doing the work of a one-dimensional split with extra steps.

#%% code
df["sticky"] = df["profile"].isin(["Stable", "Attractive"])
df["magnetic"] = df["profile"].isin(["Unstable", "Attractive"])

derived = df.groupby("ecosystem")[["sticky", "magnetic"]].mean().mul(100).round(1)
derived["n"] = df.groupby("ecosystem").size()
print(derived.to_string())

#%% md
63.2% of OSS4SG projects are sticky and 74.0% of conventional OSS projects are magnetic.

Now put all four beside what the paper prints. `compare_to_paper` writes the two numbers on
one line and ends in `matches` or `DIFFERS`, and it takes a tolerance because these are
percentages and nobody expects them to agree bit for bit.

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

Do not close that gap. Here is why it cannot be closed from this file.

The published percentages are computed over the paper's full project set, which
`paper.txt:213` states as 91 OSS and 198 OSS4SG and Table 1 confirms on its Remaining row
(`paper.txt:256`). This file holds 144 and 73. Different
denominators produce different percentages from the same rule, and no amount of threshold
tuning changes that.

The sticky figure proves it outright. 63.4% of 144 projects would be 91.3 projects, and a
project count is an integer. The next cell prints the three integer counts nearest to it.

#%% code
for k in [90, 91, 92]:
    print(f"{k:>3} of 144 = {k / 144 * 100:.4f}%")

print("\npaper publishes 63.4%")
print(f"63.4% of 144 = {0.634 * 144:.2f} projects")

#%% md
91 projects out of 144 is 63.1944%, and 92 is 63.8889%. There is no integer in between,
so no subset of these 144 projects, under any threshold rule whatsoever, produces 63.4%.
The published figure comes from a project set that is not in this repository.

That is a stronger statement than "the numbers are close". It converts a vague mismatch
into a proof, and it costs three lines of arithmetic.

## The rule the paper actually states

Now run the per-category split, the one `paper.txt:364-365` describes. Two medians inside
OSS4SG, two different medians inside conventional OSS, each ecosystem cut against its own.

Compare the direction that comes out against the one you predicted a few cells ago.

#%% code
per_cat = df.copy()
per_cat["profile"] = ""

for eco, group in per_cat.groupby("ecosystem"):
    per_cat.loc[group.index, "profile"] = classify(group, group[JOIN].median(), group[LEAVE].median())

per_cat["sticky"] = per_cat["profile"].isin(["Stable", "Attractive"])
per_cat["magnetic"] = per_cat["profile"].isin(["Unstable", "Attractive"])

print(per_cat.groupby("ecosystem")[["sticky", "magnetic"]].mean().mul(100).round(1).to_string())

#%% md
50.7% sticky for OSS4SG. 49.3% magnetic for conventional OSS.

Both sit within a point of half, which is what a median split does by definition when you
apply it inside the group you are then describing. A median cuts its own group in two, so a
share derived from one median lands at 50% give or take the projects sitting between two
medians. Under this rule the answer for OSS4SG and the answer for conventional OSS are
almost the same number, and the paper's entire stability finding disappears.

Beside the four published values, this rule reproduces nothing: 50.7 against 63.4, and 49.3
against 75.4. The global rule reproduces all four within 2.8 points.

So the sentence at `paper.txt:364-365` does not describe the computation that produced the
numbers at `paper.txt:573-577`. That is the finding. It is not a bug in your code and it is
not something to tune away, and reporting it is more useful than either.

### If your quadrant counts come back empty

A `crosstab` or a `value_counts` that returns nothing, or a share of 0.0 in every cell,
almost always means the comparison ran against a different frame than the one you filtered.
The cell above builds `per_cat` and then loops over `per_cat.groupby("ecosystem")`, writing
back through `per_cat.loc[group.index, ...]`. Write `df.loc[...]` there instead and the
profiles land on the wrong table, leaving `per_cat["profile"]` as the empty strings it was
initialised with. There is no error message; there is only a column of `""`.

Check with `per_cat["profile"].value_counts()` before you take any share of it.

#%% md
### Exercise 2

Assert the per-category sticky share for OSS4SG. The point of this exercise is that the
assertion passes and the paper's number still does not appear.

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
threshold rule moves 18 projects across the leave-rate line, and that is the whole distance
between 50.7% and 63.2%.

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

One panel per ecosystem, join rate up the y-axis and leave rate along the x, the two global
medians drawn as lines, the four quadrants shaded in the series colours and named in their
corners. A kernel density estimate underneath the dots shows where the mass actually sits, which a
scatter of 144 overlapping points does not, and `seaborn.kdeplot` draws one from a pair of
coordinates [9].

This takes two cells. The first draws and titles the panels, the second adds the median
lines and the quadrant names, and the figure object survives in between.

#%% code
fig3, axes3 = plt.subplots(1, 2, figsize=(11, 5), sharex=True, sharey=True)
limit = 0.62

for ax, eco, colour in [(axes3[0], "OSS4SG", OSS4SG), (axes3[1], "OSS", OSS)]:
    sub = df[df["ecosystem"] == eco]
    sns.kdeplot(x=sub[LEAVE], y=sub[JOIN], ax=ax, fill=True, levels=6,
                color=colour, alpha=0.45, warn_singular=False)
    ax.scatter(sub[LEAVE], sub[JOIN], s=16, color=colour, edgecolor="white", linewidth=0.4)
    ax.set_xlim(0, limit)
    ax.set_ylim(0, limit)
    finish(ax, title=f"{eco} ({len(sub)} projects)", xlabel="Average leave rate",
           ylabel="Average join rate")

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
The two clouds sit on the same diagonal and at different points along it. OSS4SG piles up
below both median lines, in the Stable corner. Conventional OSS piles up above both, in the
Unstable corner. Almost nothing in either panel is off the diagonal, which is the same
observation the near-empty middle quadrants made numerically.

Both axes start at zero, which matters here more than on a bar chart. Cropping the axes to
the data would put the median lines near the middle of the frame and make the two clouds
look far apart, when the real distance between the two ecosystems is about 0.1 on a scale
that runs to 0.6.

## Figure: the four profiles as bars

The scatter shows where projects sit. A grouped bar shows how many, which is the form the
four published percentages actually take.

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
Two tall bars in opposite corners, two mid-height ones facing them, and four stubs between.
The gap at Stable is 37.8 points and the gap at Unstable is 37.2, and the two middle
profiles hold under 7% of either ecosystem.

A reader who sees only the two published sentences, 60% Stable and 74% Unstable, would
picture four populated quadrants with the mass leaning two ways. The bar chart says the
model has two live categories and two vestigial ones on this data.

## Is the difference real

Two shares out of a median split are not a test. The paper claims the stability difference
carries "strong statistical significance (p < 0.001) and a large effect size"
(`paper.txt:571-572`), and the rates themselves are what to test. Notebook 11 builds
Mann-Whitney U and Cliff's delta properly; here `scipy.stats.mannwhitneyu` [10] and the
lab's own `cliffs_delta` get imported and run.

Expect two p-values far below 0.001 and two deltas beyond the paper's large threshold of
0.474 [5].

#%% code
from scipy.stats import mannwhitneyu
from scripts.stats_tests import cliffs_delta, magnitude

a = df[df.ecosystem == "OSS4SG"]
b = df[df.ecosystem == "OSS"]

for column in [JOIN, LEAVE]:
    _, p = mannwhitneyu(a[column], b[column], alternative="two-sided")
    d = cliffs_delta(a[column].values, b[column].values)
    print(f"{column:<20} p = {p:.3g}   Cliff's delta = {d:+.4f} ({magnitude(d)})")

#%% md
Both rates differ with p below 1e-8 and both effect sizes are large, though the join rate
clears the boundary by 0.0095: its delta is -0.4835 against a large threshold of 0.474,
where the leave rate's -0.5081 clears by 0.0341. Report the margin when it is that thin, or
a reader has no way to know the letter would survive a slightly different sample. The deltas
are negative, which under this argument order means OSS4SG sits lower on both. Lower leave rate
is the sticky half of the paper's claim. Lower join rate is the part the summary sentence
leaves out: OSS4SG projects are not only losing fewer people, they are taking in fewer.

That is a different community than "stable" alone suggests, and it is visible in the medians
too. OSS4SG's median join rate is 0.159412 against conventional OSS's 0.267308.

## The one-click version

Everything above lives in `scripts/join_leave.py`, which takes a stage and a threshold rule
on the command line and prints the comparison table. Import it here rather than shelling
out, so the numbers come from the same kernel.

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
The same four percentages, from a file you can run from a terminal with
`python scripts/join_leave.py`, and `--thresholds per-category` reruns the whole thing under
the paper's stated rule. Two flags, one command, and the discrepancy this notebook took
fifty-seven cells to establish comes out in five lines of output.

That is what the scripts in this repository are for. The notebook is where you learn why a
number is what it is; the script is where you get it again next month without rereading
anything.

Notebook 12 takes the retention ratio you built here, cuts the projects into early, mid and
late life stages, and runs the lab's own Scott-Knott implementation over the six groups.
That one reproduces the paper exactly, which after this page will feel like a surprise.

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
