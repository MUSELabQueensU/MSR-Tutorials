#%% md
# 11. Mann-Whitney and effect sizes

Table 3 of the paper [1] holds 23 rows. Each row is one metric, a p-value, a letter, and a
ratio. By the end of this page you will have rebuilt seven of those rows from the two CSV
files in `data/sample/`, and you will be able to say, for each one, whether your number
agrees with the published one and what it would take to close the gap where it does not.

Three of the seven reproduce cleanly. Four do not, and one of the four reverses: on
Contributor Count the paper reports no significant difference and the shipped data reports
a vanishing p-value with a medium effect. That reversal is the most useful thing in this
notebook, because tracking down why it happens teaches more statistics than a row that
matches on the first try.

Five ideas carry the whole page. A distribution and what skew looks like. Ranks, and the
U statistic built from them. A p-value, stated as what it is rather than what people wish
it were. Multiple comparisons and Bonferroni. Effect size, as a count of winning pairs.

No prior statistics. Notebooks 00 and 08 are the prerequisites.

#%% code
import sys

sys.path.insert(0, "..")

import numpy as np
import pandas as pd
import scipy
import matplotlib.pyplot as plt
from scipy import stats

from tutorial.style import OSS4SG, OSS, MUTED, apply_style, label_bars, finish, savefig
from tutorial.checks import check, close_to, compare_to_paper, ensure_dirs

apply_style()
ensure_dirs()
print("scipy", scipy.__version__, "ready")

#%% md
## The two files

One row per project, 27 columns per row, one file per ecosystem. These are the same two
files notebook 00 opened, already past the five filters notebook 08 rebuilds.

Expect `(193, 27)` for the social-good side and `(90, 27)` for the conventional side.

#%% code
oss4sg = pd.read_csv("../data/sample/Filtered-OSS4SG-Project-Info.csv")
oss = pd.read_csv("../data/sample/Filtered-OSS-Project-Info.csv")

print("OSS4SG          ", oss4sg.shape)
print("conventional OSS", oss.shape)

#%% md
### If you see this

```
KeyError: 'numStarss'
```

pandas is telling you that no column by that name exists. Column names in these files are
camel case with a `num` prefix and no plural on the prefix, so the star column is
`numStars` and the fork column is `numForks`. Print `list(oss4sg.columns)` and copy the
name out of the list rather than typing it.

## Predict before you run

Star counts in these projects run from double digits to six figures. Sketch the histogram
you expect on paper before the next cell prints anything. Is it symmetric, with most
projects near the middle and a matching tail on each side? Or is it piled against the left
edge with a long thin tail to the right?

Write down your prediction, then read the eight numbers `.describe()` returns for each
group. The two that settle the question are `mean` and `50%`.

#%% code
summary = pd.DataFrame({
    "OSS4SG": oss4sg["numStars"].describe(),
    "conventional OSS": oss["numStars"].describe(),
})

print(summary.round(1).to_string())

#%% md
The OSS4SG mean is 863.7 and its median is 217.0, a factor of four apart. On the
conventional side the mean is 14,062.0 against a median of 5,393.5, a factor of 2.6.

A symmetric distribution puts the mean and the median in nearly the same place. When the
mean sits four times above the median, a small number of very large values are dragging it
there, and the shape is skewed right. `.skew()` puts a number on that: zero is symmetric,
positive means the long tail points right.

Two panels make the same point visually. A histogram shows the pile and the tail. A
quantile-quantile plot ranks your values against the values a normal distribution would
have produced and draws them against each other; if the data were normal the points would
sit on the straight reference line [10].

#%% code
print("skew, OSS4SG          ", round(oss4sg["numStars"].skew(), 2))
print("skew, conventional OSS", round(oss["numStars"].skew(), 2))

fig, axes = plt.subplots(1, 2, figsize=(11, 4))
axes[0].hist(oss4sg["numStars"], bins=40, color=OSS4SG)
finish(axes[0], title="OSS4SG star counts (193 projects)",
       xlabel="Stars", ylabel="Projects")
axes[1].hist(oss["numStars"], bins=40, color=OSS)
finish(axes[1], title="Conventional OSS star counts (90 projects)",
       xlabel="Stars", ylabel="Projects")
for ax in axes:
    ax.set_xlim(0, None)
    ax.set_ylim(0, None)
fig.tight_layout()
savefig(fig, "../figures/11-star-count-histograms.png")

#%% code
fig_qq, axes_qq = plt.subplots(1, 2, figsize=(11, 4))
for ax, values, colour, name in [
    (axes_qq[0], oss4sg["numStars"], OSS4SG, "OSS4SG"),
    (axes_qq[1], oss["numStars"], OSS, "Conventional OSS"),
]:
    stats.probplot(values, dist="norm", plot=ax)
    ax.get_lines()[0].set(marker="o", markersize=3, color=colour, linestyle="none")
    ax.get_lines()[1].set(color=MUTED, linewidth=1.5)
    ax.set_title("")  # probplot writes its own centred title over the one finish() sets
    finish(ax, title=f"{name}: star counts against a normal",
           xlabel="Theoretical quantile of a normal distribution",
           ylabel="Observed star count")
fig_qq.tight_layout()
savefig(fig_qq, "../figures/11-star-count-normality.png")

#%% md
Both histograms pile against the left edge. Both QQ plots leave the reference line early
and curve away upward, which is the signature of a right tail heavier than a normal
distribution has.

That rules out a t-test, which assumes the two populations being compared are
approximately normal. A formal check exists as well. Shapiro and Wilk's W statistic tests
the composite hypothesis of normality [9]; scipy returns W and a p-value, and a small
p-value means the data is inconsistent with having come from a normal distribution.

Expect W near 0.23 for OSS4SG and near 0.30 for conventional OSS, with p-values below
1e-18 in both cases.

#%% code
for name, frame in [("OSS4SG", oss4sg), ("conventional OSS", oss)]:
    w, p = stats.shapiro(frame["numStars"].dropna())
    print(f"{name:<18} n={len(frame):>4}  W={w:.4f}  p={p:.3e}")

#%% md
W of 0.2328 at p = 1.450e-27 and W of 0.2976 at p = 9.596e-19. Both reject normality by a
wide margin.

Read that result with one caution attached. Shapiro-Wilk's power to detect any departure
from normality grows with sample size, so at large n it flags departures far too small to
matter for the validity of a t-test. That caution carries no reference number here because
it has no single canonical paper behind it: research pack 11 checked, and reports it as
standard statistical practice rather than a citable finding. A rejection belongs beside the
histogram and the QQ plot, never on its own. Here the visual evidence and the formal test agree, and a skew
of 10.7 is not a small departure, so the conclusion holds: compare these groups with a
test that does not assume normality.

## Ranks

Mann and Whitney's 1947 paper proposes a statistic built from the relative ranks of two
samples' pooled values, testing whether one random variable is stochastically larger than
the other [2]. Pool both groups, sort, number the sorted values 1 upward, and work from
the numbering rather than from the raw values. A project with 38,359 stars contributes the
same rank whether it has 38,359 or 3.8 million.

Work it once by hand on ten numbers before touching scipy. Group A is 5, 8, 12, 15, 20.
Group B is 2, 6, 9, 11, 14. No value appears twice, which keeps every step checkable on
paper.

| Value | 2 | 5 | 6 | 8 | 9 | 11 | 12 | 14 | 15 | 20 |
|---|---|---|---|---|---|---|---|---|---|---|
| Group | B | A | B | A | B | B | A | B | A | A |
| Rank | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |

Sum the ranks within each group. Group A holds ranks 2, 4, 7, 9 and 10, so its rank sum is
32. Group B holds ranks 1, 3, 5, 6 and 8, so its rank sum is 23. The two sums have to come
to 55, because the ranks 1 through 10 always sum to 10 times 11 over 2.

The cell below rebuilds that table in code so you can check the hand version against it.

#%% code
group_a = [5, 8, 12, 15, 20]
group_b = [2, 6, 9, 11, 14]

pooled = sorted([(v, "A") for v in group_a] + [(v, "B") for v in group_b])
ranks = {"A": [], "B": []}
for position, (value, group) in enumerate(pooled, start=1):
    ranks[group].append(position)

print("ranks held by A:", ranks["A"], "sum", sum(ranks["A"]))
print("ranks held by B:", ranks["B"], "sum", sum(ranks["B"]))
print("total          ", sum(ranks["A"]) + sum(ranks["B"]), "and 10 * 11 / 2 =", 10 * 11 // 2)

#%% md
32 and 23. A rank sum on its own is not comparable across groups of different sizes,
because a larger group collects more ranks whatever its values are. Subtracting the
smallest rank sum the group could possibly have removes that:

U_A = R_A - n_A(n_A + 1) / 2 = 32 - (5 x 6) / 2 = 32 - 15 = 17

U_B = R_B - n_B(n_B + 1) / 2 = 23 - (5 x 6) / 2 = 23 - 15 = 8

The two U values sum to n_A times n_B, which is 25 here, and 17 + 8 = 25.

#%% code
n_a, n_b = len(group_a), len(group_b)

u_a = sum(ranks["A"]) - n_a * (n_a + 1) / 2
u_b = sum(ranks["B"]) - n_b * (n_b + 1) / 2

print(f"U_A = {u_a:.0f}   U_B = {u_b:.0f}   U_A + U_B = {u_a + u_b:.0f}   n_A * n_B = {n_a * n_b}")

#%% md
## What U counts

The rank arithmetic hides what U actually is. Take every pair made of one A value and one
B value, 25 pairs in total, and count the pairs where the A value is the larger one.

5 beats only 2, which is one pair. 8 beats 2 and 6, two pairs. 12 beats 2, 6, 9 and 11,
four pairs. 15 and 20 each beat all five B values, five pairs apiece. That is
1 + 2 + 4 + 5 + 5 = 17, the same 17 the rank formula gave.

U is a count of winning pairs. Hold onto that, because Cliff's delta at the end of this
notebook counts the same pairs and divides by a different number.

#%% code
wins = sum(1 for a in group_a for b in group_b if a > b)
losses = sum(1 for a in group_a for b in group_b if a < b)

print(f"pairs where A wins:  {wins}")
print(f"pairs where A loses: {losses}")
print(f"total pairs:         {wins + losses} out of {n_a * n_b}")

#%% md
## The same thing from scipy

`scipy.stats.mannwhitneyu(x, y)` returns the U statistic belonging to whichever array is
passed first, and its `method='auto'` default picks the exact permutation calculation
whenever one sample has eight or fewer observations and no ties are present [3]. Both
conditions hold here, so the p-value below is exact rather than approximated.

Expect `U = 17.0` for A against B, `U = 8.0` for B against A, and a p-value of 0.4206.

#%% code
result_ab = stats.mannwhitneyu(group_a, group_b, alternative="two-sided")
result_ba = stats.mannwhitneyu(group_b, group_a, alternative="two-sided")

print(f"scipy U(A, B) = {result_ab.statistic}   your hand value = {u_a:.0f}")
print(f"scipy U(B, A) = {result_ba.statistic}   your hand value = {u_b:.0f}")
print(f"p = {result_ab.pvalue:.4f}")

#%% md
17.0 and 8.0, matching the hand computation exactly, and p = 0.4206.

Group A wins 17 of 25 pairs and the test still returns a p-value of 0.42. Five against
five is not enough evidence to distinguish these two groups from a pair of samples drawn
from the same distribution, and the test says so.

One correction to a definition you will meet everywhere. Mann-Whitney is commonly
described as a test of medians, and that is accurate only when the two distributions have
the same shape and differ purely by a shift in location. Without that assumption the
honest description is Mann and Whitney's own: it tests whether one distribution is
stochastically larger than the other [2], a claim about the whole distribution. Research
pack 11 traces this point to the medical-statistics literature and reports that two groups
with identical medians but different spreads can produce a significant result [11]. scipy
states the general two-sided hypothesis as the distributions being unequal, that is F(u)
not equal to G(u) for at least one u [3].

The figure below draws the ten toy values on one axis with their pooled ranks written
above them, so the interleaving the test measures is visible rather than asserted.

#%% code
fig_dots, ax_dots = plt.subplots(figsize=(9, 3))
for value, group in pooled:
    y = 1 if group == "A" else 0
    colour = OSS4SG if group == "A" else OSS
    rank = pooled.index((value, group)) + 1
    ax_dots.scatter(value, y, s=110, color=colour, zorder=3)
    ax_dots.annotate(f"rank {rank}", (value, y), textcoords="offset points",
                     xytext=(0, 12), ha="center", fontsize=9)

ax_dots.set_yticks([0, 1], ["Group B", "Group A"])
ax_dots.set_xlim(0, 22)
ax_dots.set_ylim(-0.6, 1.6)
finish(ax_dots, title="Ten toy values, pooled and ranked (U_A = 17 of 25 pairs)",
       xlabel="Value", ylabel="Group")
savefig(fig_dots, "../figures/11-toy-ranks.png")

#%% md
## What a p-value is, and what it is not

The American Statistical Association issued a statement in 2016 for exactly this purpose,
and its informal definition is worth having word for word [4]:

> "Informally, a p-value is the probability under a specified statistical model that a
> statistical summary of the data (e.g., the sample mean difference between two compared
> groups) would be equal to or more extreme than its observed value."

Two of its six principles matter directly here. Principle 2:

> "P-values do not measure the probability that the studied hypothesis is true, or the
> probability that the data were produced by random chance alone. [...] It is a statement
> about data in relation to a specified hypothetical explanation, and is not a statement
> about the explanation itself."

And principle 5, which is the reason the second half of this notebook exists:

> "A p-value, or statistical significance, does not measure the size of an effect or the
> importance of a result. [...] Smaller p-values do not necessarily imply the presence of
> larger or more important effects."

## Predict before you run

The paper tests 23 metrics at a nominal threshold of 0.05. Suppose every one of those 23
metrics were pure noise, identical between the two ecosystems, and each test were
independent of the others.

Predict two numbers before running the next cell. How many of the 23 would come out
significant by chance? And what is the probability that at least one does?

#%% code
n_metrics, alpha = 23, 0.05

print(f"expected false positives: {n_metrics} * {alpha} = {n_metrics * alpha:.2f}")
print(f"P(at least one):          1 - {1 - alpha}^{n_metrics} = {1 - (1 - alpha) ** n_metrics:.4f}")

#%% md
1.15 false positives expected, and a 69.3 percent chance of at least one. Testing 23
things at 0.05 is not 23 times as safe as testing one thing at 0.05; it is a coin flip
weighted toward finding something.

Bonferroni's answer is blunt. Divide the threshold by the number of tests. It has a real
cost, stated plainly by Perneger: reducing type I errors "cannot decrease [...] without
inflating type II errors" [5], so a threshold 23 times stricter makes a genuine difference
correspondingly harder to detect. Benjamini and Hochberg's false discovery rate is the
standard less conservative alternative, controlling the expected proportion of false
positives among the results called significant rather than the probability of any false
positive at all [12].

### Exercise 1

Compute the corrected threshold the paper uses. `n_metrics` and `alpha` are already
defined above.

This is the one exercise on the page that ships with its answer in place, because every
cell after it compares a p-value against `bonferroni`. Cover the first line, work the
division out on paper, then uncover it.

#%% code
bonferroni = alpha / n_metrics  # answered, because every later significance test reads it

print(f"{alpha} / {n_metrics} = {bonferroni:.6f}, which rounds to {round(bonferroni, 4)}")
close_to(
    round(bonferroni, 4),
    0.0022,
    1e-9,
    "The paper states a threshold of p < 0.0022 at paper.txt:275. If you got 0.000435 you "
    "used 0.01 as the family alpha instead of 0.05. If you got 0.05 you divided by 1. The "
    "family alpha is the 0.05 you would have used for a single test, and the divisor is the "
    "number of tests in the family.",
)

#%% md
<details><summary>Solution</summary>

```python
bonferroni = alpha / n_metrics
```

0.002173913..., which the paper rounds to 0.0022. Every p-value in the rest of this
notebook gets compared against that number rather than against 0.05.

</details>

## Is the divisor right?

The correction divides by 23 because Table 3 has 23 rows. That is worth checking rather
than assuming, and the check takes one line.

Two of Table 3's rows are Open PR Count and Merged PR Count. In these files those are
`numOpenPullRequests` and `numMergedPullRequests`. `Series.equals` returns `True` only
when two columns match value for value along their whole length.

Expect `True` twice.

#%% code
for name, frame in [("OSS4SG", oss4sg), ("conventional OSS", oss)]:
    identical = frame["numOpenPullRequests"].equals(frame["numMergedPullRequests"])
    matching_rows = int((frame["numOpenPullRequests"] == frame["numMergedPullRequests"]).sum())
    print(f"{name:<18} open == merged: {identical}   ({matching_rows} of {len(frame)} rows)")

#%% md
Byte for byte identical, in both files, on every row.

Table 3 lists them as two separate metrics and gives them the same p-value, 0.15, and the
same effect letter, S. It also gives them different ratios: -0.20 for Open PR Count and
0.15 for Merged PR Count [1]. Two identical columns cannot produce two different ratios.
Either the files shipped with the replication package are not the columns the table was
computed from, or one of those two ratios belongs to something else.

Whichever it is, the count of distinct metrics in Table 3 is at most 22, so the Bonferroni
divisor is wrong. The cell below shows what the threshold would have been.

#%% code
for divisor in (23, 22):
    corrected = alpha / divisor
    print(f"0.05 / {divisor} = {corrected:.6f}  rounds to {round(corrected, 4)}")

#%% md
0.0023 rather than 0.0022, a difference too small to move any row in Table 3 from one side
of the line to the other. The arithmetic consequence is nil and the bookkeeping
consequence is not: a paper that says 23 and means at most 22 has a column in its own
table that nobody re-read.

## The caveat that has to come first

The paper normalises every metric by `code_characters`, the count of source code
characters per project, before testing, so that a large project and a small one compare on
equal terms [1]. The two CSV files carry raw counts and no code-character column, so the
normaliser is not in this repository.

That has a specific consequence for what follows. Direction and significance can be
compared. The ratio column cannot be reproduced at all, and no amount of arithmetic on
these files will produce it.

There is a second problem with the normalisation as the paper describes it, and Table 3
contains its own counter-example. The table lists Code Character Count as one of its 23
metrics, with a ratio of 0.31 at p = 0.17 (`paper.txt:429`). If every metric were divided
by code characters, then that row would be code characters divided by code characters,
which is 1.0 for every project in both groups. The cell below runs that test.

#%% code
ones_a = np.ones(len(oss4sg))
ones_b = np.ones(len(oss))

u_stat, p_self = stats.mannwhitneyu(ones_a, ones_b, alternative="two-sided")
print(f"a column divided by itself, both groups: p = {p_self:.2f}")
print(f"median ratio (OSS4SG / OSS) - 1        : {np.median(ones_a) / np.median(ones_b) - 1:.2f}")
print("Table 3 prints p = 0.17 and ratio 0.31 for Code Character Count")

#%% md
p = 1.00 and a ratio of 0.00, against the printed 0.17 and 0.31.

The sentence describing the normalisation and the table it describes cannot both be right.
Either Code Character Count was left unnormalised while the other 22 rows were divided by
it, or the normalisation was not applied the way the sentence says. The paper does not say
which, so neither does this notebook.

## One row of Table 3

Everything needed for a row is now in place: a Mann-Whitney U test, a corrected threshold,
and the two medians. The helper below is the same code that ships as
`scripts/stats_tests.py`, which is what you would run over all the metrics at once.

### If you see this

```
TypeError: ufunc 'isnan' not supported for the input types, and the inputs could not be
safely coerced to any supported types according to the casting rule ''safe''
```

you handed a text column to `mannwhitneyu`. Ten of the 27 columns in the OSS4SG file hold
strings, `name` and `language` among them, and the error arrives from deep inside numpy
rather than from scipy, so it names no column. Print `frame[metric].dtype` for the metric
you passed; anything reading `object` is the culprit.

#%% code
def compare(metric, label):
    a = oss4sg[metric].dropna().values
    b = oss[metric].dropna().values
    u_value, p_value = stats.mannwhitneyu(a, b, alternative="two-sided")
    return {
        "metric": label,
        "median OSS4SG": float(np.median(a)),
        "median OSS": float(np.median(b)),
        "U": float(u_value),
        "p": float(p_value),
        "significant": bool(p_value < bonferroni),
    }

print(compare("numStars", "Star Count"))

#%% md
The three popularity metrics come first because they are the rows that reproduce. Table 3
gives all three a p-value printed as 0.00 and an effect letter L.

Expect medians of 217.0 against 5,393.5 for stars, 33.0 against 180.5 for subscribers, and
144.0 against 1,223.5 for forks, with every p-value below 1e-21.

#%% code
popularity = [("numStars", "Star Count"), ("numSubscribers", "Subscriber Count"),
              ("numForks", "Fork Count")]

rows = pd.DataFrame([compare(column, label) for column, label in popularity])
rows["p"] = rows["p"].map(lambda v: f"{v:.2e}")
print(rows.to_string(index=False))

#%% md
Three rows, three p-values below 1e-21, three significant results in the same direction
the paper reports. Conventional OSS projects carry more stars, more subscribers and more
forks at the median, and the gap is not something a resampling of the same population
would produce.

The remaining four rows are where the shipped data and the published table part company.
Contributor Count is the sharpest of them, so take it on its own.

Table 3 gives Contributor Count a p-value of 0.58 and an effect letter S, and the prose
reads "the total number of contributors normalized shows no statistically significant
difference between OSS and OSS4SG projects" (`paper.txt:489-491`).

#%% code
contributors = compare("numContributors", "Contributor Count")

print(f"median OSS4SG      {contributors['median OSS4SG']:.1f}")
print(f"median OSS         {contributors['median OSS']:.1f}")
print(f"p                  {contributors['p']:.3e}")
print(f"below {bonferroni:.6f}?  {contributors['significant']}")
compare_to_paper("Contributor Count p", round(contributors["p"], 2), 0.58, tol=0.01)

#%% md
p = 6.129e-09 against a published 0.58.

That is not a rounding gap and it is not a matter of degree. Raw, these two ecosystems
differ on contributor count with a p-value nine orders of magnitude below the corrected
threshold. Normalised by code characters, the paper reports a result that would not
survive a threshold of 0.05, let alone 0.0022.

Dividing every project's contributor count by its source code size does not shade this
result. It reverses it. Whatever the normaliser is doing, it is doing enough work to turn
one of the strongest raw differences in the file into the table's clearest null, and the
notebook cannot check that work because the code-character column is not here.

The other three rows move by less, in the same direction.

#%% code
rest = [("numCoreContributors", "Core Contributor Count"), ("numCommits", "Commit Count"),
        ("numClosedPullRequests", "Closed PR Count")]

more = pd.DataFrame([compare(column, label) for column, label in rest])
more["p"] = more["p"].map(lambda v: f"{v:.2e}")
print(more.to_string(index=False))

#%% md
Core Contributor Count comes out at p = 7.623e-06, significant, in the direction the paper
reports: OSS4SG projects carry more core contributors at the median, 4.0 against 3.0.

Commit Count comes out at p = 3.400e-03, which sits above the corrected threshold of
0.002174 and below the uncorrected 0.05. The paper prints 0.00 and shades the row as
significant. On this data, the Bonferroni correction the paper itself applies is what
takes the row out.

Closed PR Count comes out at p = 1.716e-01. The paper prints 0.00 with a medium effect and
a ratio of 2.80. There is no reading of this file under which that row reproduces.

## Effect size

Every p-value above says something about how surprising the data would be if the two
ecosystems were identical. None of them says how far apart the ecosystems are. That is a
separate measurement and it needs a separate statistic, which is principle 5 of the ASA
statement made operational [4].

Cliff's delta is the ordinal one [6]. Take the same 25 pairs from the toy example, count
the pairs where A wins, subtract the pairs where A loses, and divide by the number of
pairs:

delta = (#(x1 > x2) - #(x1 < x2)) / (n1 x n2)

which for the toy groups is (17 - 8) / 25 = 0.36. The formula is the one Macbeth,
Razumiejczyk and Ledesma print as their Equation 1 [7]. Note that the numerator's two
counts are the same two counts U was built from, so a Mann-Whitney U and a Cliff's delta
computed on tie-free data are two readings of one tally.

#%% code
delta_toy = (wins - losses) / (n_a * n_b)

print(f"wins {wins}, losses {losses}, pairs {n_a * n_b}")
print(f"delta = ({wins} - {losses}) / {n_a * n_b} = {delta_toy}")

#%% md
0.36. Delta runs from -1, meaning every B value beats every A value, through 0, meaning
the two groups overlap completely, to +1, meaning every A value wins.

The paper's four bands are negligible below 0.147, small below 0.33, medium below 0.474,
and large at 0.474 and above (`paper.txt:277-278`). It cites Macbeth et al. (2011) for
them [7].

Research pack 11 read that paper in full, all eleven pages including its reference list,
and reports that it contains no numeric thresholds anywhere in its text; its own
interpretation guidance is qualitative, covering only the meanings of 0, +1 and -1 [11].
The pack traces the four numbers instead to Romano, Kromrey, Coraggio and Skowronek
(2006), a conference presentation cited by name for exactly these brackets in the
documentation of the R `effsize` package [8, 11]. The pack also notes it could not obtain
Romano et al.'s own full text, so the attribution rests on the secondary citation.

The thresholds are still the ones to use here, because they are the ones the paper used.
Where they came from is a separate question from whether the arithmetic below is right.

#%% code
def magnitude(delta):
    d = abs(delta)
    if d < 0.147:
        return "negligible"
    if d < 0.33:
        return "small"
    if d < 0.474:
        return "medium"
    return "large"

print(f"delta {delta_toy} classifies as {magnitude(delta_toy)}")

#%% md
### Exercise 2

Compute Cliff's delta for the star counts, OSS4SG against conventional OSS, using the
pairwise definition. A double loop over 193 by 90 values is 17,370 comparisons, which
Python handles in well under a second.

The assertion compares your answer against the same quantity computed by
`scripts.stats_tests.cliffs_delta`, which reaches it by sorting instead of looping.

Each `...` below is a blank for you to fill. Leave one in place and the cell says so and
skips its own check, which is why a fresh copy of this notebook runs clean without having
answered anything.

#%% code
from scripts.stats_tests import cliffs_delta

a_stars = oss4sg["numStars"].dropna().values
b_stars = oss["numStars"].dropna().values

star_wins = ...    # your turn
star_losses = ...  # your turn

if star_wins is ... or star_losses is ...:
    print("blanks not filled, so the check below is skipped")
else:
    delta_stars = (star_wins - star_losses) / (len(a_stars) * len(b_stars))
    close_to(
        delta_stars,
        cliffs_delta(a_stars, b_stars),
        1e-9,
        "Your delta does not match the library's. If yours is the same magnitude with the "
        "opposite sign, you counted B beating A instead of A beating B: the first group "
        "named is the one whose wins go in the numerator, and OSS4SG is the first group "
        "here, so a negative delta is correct. If yours is roughly half the right size you "
        "divided by 193 + 90 instead of 193 * 90.",
    )

#%% md
<details><summary>Solution</summary>

```python
star_wins = sum(1 for a in a_stars for b in b_stars if a > b)
star_losses = sum(1 for a in a_stars for b in b_stars if a < b)
```

-0.8078. Negative, because conventional OSS wins most of the pairs, and large by the
paper's bands, which is the L the table prints for Star Count.

</details>

### Exercise 3

A colleague hands you a delta of 0.4 with no label attached. Classify it.

#%% code
supplied_delta = 0.4
label = ...  # your turn

if label is ...:
    print("blank not filled, so the check below is skipped")
else:
    check(
        label == "medium",
        "0.4 is not in the bracket you named. The four bands are negligible below 0.147, "
        "small from 0.147 up to but not including 0.33, medium from 0.33 up to but not "
        "including 0.474, and large at 0.474 and above. Which bracket contains 0.4? Check "
        "also that you took the absolute value first, since the bands are symmetric about "
        "zero.",
    )

#%% md
<details><summary>Solution</summary>

```python
label = magnitude(supplied_delta)
```

0.4 sits between 0.33 and 0.474, so it is medium. The nearest boundary is 0.474 and it is
0.074 away, which is close enough that a slightly different dataset would move the label.
Effect-size bands are conventions, not measurements, and a delta near a boundary should be
reported as a number rather than as a letter.

</details>

The next figure puts the seven metrics' deltas against those bands at once.

#%% code
seven = popularity + [("numContributors", "Contributor Count")] + rest
deltas = [(name, cliffs_delta(oss4sg[c].dropna().values, oss[c].dropna().values))
          for c, name in seven]

for name, d in deltas:
    print(f"{name:<24} {d:+.4f}  {magnitude(d)}")

#%% code
fig_d, ax_d = plt.subplots(figsize=(9, 5))
for low, high, band in [(0, 0.147, "negligible"), (0.147, 0.33, "small"),
                        (0.33, 0.474, "medium"), (0.474, 1.0, "large")]:
    for sign in (1, -1):
        ax_d.axhspan(sign * low, sign * high, color=MUTED, alpha=0.10)
        ax_d.annotate(band, xy=(0.995, sign * (low + high) / 2),
                      xycoords=("axes fraction", "data"), fontsize=8, color=MUTED,
                      ha="right", va="center")

ax_d.bar([n for n, _ in deltas], [d for _, d in deltas],
         color=[OSS4SG if d > 0 else OSS for _, d in deltas])
ax_d.axhline(0, color=MUTED, linewidth=1)
ax_d.set_ylim(-1, 1)
ax_d.set_xlim(-0.7, len(deltas) - 0.3 + 1.3)  # right margin, or the band labels land on a bar
label_bars(ax_d, fmt="{:+.3f}")
plt.setp(ax_d.get_xticklabels(), rotation=30, ha="right")
finish(ax_d, title="Cliff's delta, OSS4SG against conventional OSS, raw metrics",
       xlabel="Metric (Table 3 row)", ylabel="Cliff's delta")
savefig(fig_d, "../figures/11-cliffs-delta.png")

#%% md
Green bars are metrics where OSS4SG wins more pairs, indigo bars where conventional OSS
does. The band names are written down both sides of the panel, because the shading is
mirrored about zero and four of the seven bars point downward.

The three popularity metrics land in the large band with the sign the paper reports.
Contributor Count lands at -0.429, medium, against the paper's S. Core Contributor Count
lands at +0.326, small, against the paper's M. Commit Count lands at +0.216, small, again
against M. Closed PR Count lands at +0.101, negligible, against M.

Three decimals on those labels rather than two, for one reason. Core Contributor Count is
0.326137, and the small band ends at 0.33. Printed as +0.33 the bar sits on the boundary
while the sentence beside it says small, which reads as a contradiction until you see the
third decimal.

## Reading the ratio column

Table 3's caption defines its last column as `(OSS4SG/OSS -1)` (`paper.txt:400-402`).
Under that definition a printed 1.80 means the OSS4SG value is 2.8 times the OSS value,
because 1.80 is what remains after the 1 was subtracted.

The prose reads the same 1.80 differently. At `paper.txt:493` it says OSS4SG projects have
"a significantly larger core contributor base, 1.8 times higher than conventional OSS",
and the RQ1 summary box at `paper.txt:522` repeats "OSS4SG projects have 1.8x more core
contributors".

### Exercise 4

Compute both readings of the printed 1.80 and assert they disagree.

#%% code
printed = 1.80

caption_reading = ...  # your turn
prose_reading = ...    # your turn

print(f"raw medians in this file: {4.0 / 3.0:.2f} times")
if caption_reading is ... or prose_reading is ...:
    print("blanks not filled, so the check below is skipped")
else:
    print(f"caption, (OSS4SG/OSS - 1) = {printed}, so OSS4SG/OSS = {caption_reading}")
    print(f"prose,   1.8 times higher, so OSS4SG/OSS = {prose_reading}")
    check(
        caption_reading != prose_reading,
        "These two readings came out equal, which they cannot be: the caption subtracts 1 "
        "and the prose does not. Set caption_reading to printed + 1 and prose_reading to "
        "printed, then read the two printed lines and decide which one the table's own "
        "caption supports.",
    )

#%% md
<details><summary>Solution</summary>

```python
caption_reading = printed + 1
prose_reading = printed
```

2.8 against 1.8. There is no arithmetic that reconciles them, because they are two
different claims about the same printed number, and only one of them can be what the
column contains.

The caption is the definition of the column, so 2.8 is what the table says. The prose says
1.8 twice, in the body and in the summary box, so whichever is the error, it is the more
repeated one. Neither number can be checked against these files, because both are
computed on the code-character-normalised metric and this repository ships raw counts:
the raw medians give 4.0 against 3.0, a factor of 1.33.

That is the answer to the exercise. Not a value, but the observation that the paper is
internally inconsistent here and that saying so is the finding.

</details>

## The scoreboard

Seven rows attempted. The last cell writes them to disk with the published values beside
them, so the disagreements are recorded rather than remembered.

#%% code
scoreboard = pd.DataFrame([compare(c, label) for c, label in seven])
scoreboard["cliffs delta"] = [d for _, d in deltas]
scoreboard["effect"] = scoreboard["cliffs delta"].map(magnitude)
scoreboard["paper p"] = [0.00, 0.00, 0.00, 0.58, 0.00, 0.00, 0.00]
scoreboard["paper effect"] = ["L", "L", "L", "S", "M", "M", "M"]

#%% code
out = "../data/derived/11_table3_seven_rows.csv"
scoreboard.to_csv(out, index=False)
print(scoreboard[["metric", "p", "significant", "cliffs delta", "effect",
                  "paper p", "paper effect"]].to_string(index=False))
print(f"\nwrote {out}")

#%% md
Three rows agree on both p-value and effect letter. One agrees on neither and points the
opposite way. Three sit somewhere between.

Every one of those disagreements has the same candidate explanation, and this notebook
cannot test it: the paper divides each metric by source code characters and these files do
not carry that column. What the notebook can say is which rows survive the missing
normaliser, which is a smaller claim than reproduction and a more honest one.

Notebook 12 takes up Scott-Knott, which is how the paper ranks six groups at once instead
of running fifteen pairwise Mann-Whitney tests and correcting for all of them. Notebook 13
moves to RQ2 and to time series, where the reproducibility question comes back in a
different shape.

## References

[1] M. Ouf, S. Noei, Z. Van Iterson, M. Guizani, and Y. Zou, "An Empirical Analysis of
Community and Coding Patterns in OSS4SG vs. Conventional OSS," 2026. ACM, New York, NY,
USA, 13 pages. Replication package: https://doi.org/10.5281/zenodo.16337983

[2] H. B. Mann and D. R. Whitney, "On a Test of Whether one of Two Random Variables is
Stochastically Larger than the Other," *Annals of Mathematical Statistics*, vol. 18, no. 1,
pp. 50-60, 1947. https://doi.org/10.1214/aoms/1177730491

[3] SciPy developers, "scipy.stats.mannwhitneyu." [Online]. Available:
https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.mannwhitneyu.html

[4] R. L. Wasserstein and N. A. Lazar, "The ASA's Statement on p-Values: Context, Process,
and Purpose," *The American Statistician*, vol. 70, no. 2, pp. 129-133, 2016.
https://doi.org/10.1080/00031305.2016.1154108

[5] T. V. Perneger, "What's wrong with Bonferroni adjustments," *BMJ*, vol. 316, no. 7139,
pp. 1236-1238, 1998. https://doi.org/10.1136/bmj.316.7139.1236

[6] N. Cliff, "Dominance Statistics: Ordinal Analyses to Answer Ordinal Questions,"
*Psychological Bulletin*, vol. 114, no. 3, pp. 494-509, 1993.
https://doi.org/10.1037/0033-2909.114.3.494

[7] G. Macbeth, E. Razumiejczyk, and R. D. Ledesma, "Cliff's Delta Calculator: A
Non-parametric Effect Size Program for Two Groups of Observations," *Universitas
Psychologica*, vol. 10, no. 2, pp. 545-555, 2011.

[8] J. Romano, J. D. Kromrey, J. Coraggio, and J. Skowronek, "Appropriate statistics for
ordinal level data: Should we really be using t-test and Cohen's d for evaluating group
differences on the NSSE and other surveys?" Annual meeting of the Florida Association of
Institutional Research, Cocoa Beach, FL, 2006.

[9] S. S. Shapiro and M. B. Wilk, "An Analysis of Variance Test for Normality (Complete
Samples)," *Biometrika*, vol. 52, no. 3/4, pp. 591-611, 1965.
https://doi.org/10.2307/2333709

[10] SciPy developers, "scipy.stats.probplot." [Online]. Available:
https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.probplot.html

[11] MSR Tutorials series, "Research Pack 11: Mann-Whitney U and Effect Sizes,"
`research/11-research.md`, sections 1.2, 3.3, 4.2, 4.3 and 5.2, 2026. An unpublished file
in this repository, not a citable source, and named as such wherever it is cited.

[12] Y. Benjamini and Y. Hochberg, "Controlling the False Discovery Rate: A Practical and
Powerful Approach to Multiple Testing," *Journal of the Royal Statistical Society, Series B
(Methodological)*, vol. 57, no. 1, pp. 289-300, 1995.
https://doi.org/10.1111/j.2517-6161.1995.tb02031.x
