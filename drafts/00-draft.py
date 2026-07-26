#%% md
# 00. Hello, Jupyter

A Jupyter notebook holds prose, code, and the output of that code in one file, and runs the
code through a separate process that keeps its state between cells. That arrangement is what
allows a notebook to be read in an order the machine never used.

The material comes from the dataset behind a 2026 paper from this lab [1]. Two files ship with
this repository: 193 rows of open source for social good projects and 90 rows of conventional
open source projects. This notebook loads both, takes the median star count of each group, and
writes the comparison to `figures/00-median-stars.png`. The difference between the two bars is
the first finding the paper reports.

Three failures account for most of what goes wrong at this stage: `ModuleNotFoundError`,
`FileNotFoundError`, and `NameError`. Each has a section below stating the exact message and
the fix.

## Running a cell

The grey box below this paragraph is a code cell. Click inside it; a coloured border marks the
cell holding the keyboard. Hold Shift and press Enter. Jupyter passes the contents of the cell
to a separate process called the kernel and prints the result underneath.

The cell below produces output by two routes. Anything passed to `print` is written as the cell
runs, and Jupyter also displays the value of the last expression, which is why a bare `2 + 2`
produces a `4` labelled `Out`.

Enter selects edit mode, in which typing goes into the selected cell. Esc selects command mode,
in which the keyboard operates on the notebook: `a` inserts a cell above, `b` inserts one below,
`m` converts the selected cell to text, `y` converts it back to code, and `z` undoes the last
cell operation [2].

#%% code
print("the kernel is awake")
2 + 2

#%% md
## The number in the square brackets

To the left of the cell executed above, the label read `In [ ]` before the run and reads
`In [1]` after it. That number is not the cell's position on the page. It is the order in which
cells have been run since the kernel started [3]. A second run produces `In [2]`, and a third
produces `In [3]`, because the counter records runs rather than cells.

| Label | Meaning |
|---|---|
| `In [ ]` | this cell has not run since the kernel started |
| `In [*]` | the kernel is busy running this cell right now |
| `In [7]` | this was the seventh cell run in this session |

The counter matters because a notebook is not a script. A script runs top to bottom once and
discards its state on exit. A notebook runs one cell at a time, in whatever order Shift+Enter is
pressed, and the kernel retains every variable defined until it is restarted.

Run the first of the next two cells once, then the second three times, observing both the
bracket number and the printed line.

#%% code
runs = 0
print(f"counter set to {runs}")

#%% code
runs = runs + 1
print(f"this cell has run {runs} time(s) since the counter was set")

#%% md
### What the counter proves

Three runs of the second cell print a value climbing to 3 while the code in the cell is
unchanged. The output saved in this file reads 1, because the run that produced it was a restart
and run all, which executes every cell exactly once. The value of `runs` is not stored in the
notebook file. It is held in the memory of the kernel, a separate process that executes the code
and holds its variables [4].

Deleting the cell that created `runs`, or editing it into something else, leaves `runs` defined.
A notebook can therefore appear, on the page, incapable of producing the output it displays,
because that output came from a cell that no longer exists. The reference on this hidden state
is Joel Grus's 2018 JupyterCon talk [5], and hidden state is the most common reason a notebook
that works on one machine fails on the next.

One test settles the question:
Restart Kernel and Run All Cells, on the Kernel menu in the classic Notebook and on the Run menu
in JupyterLab. Restarting discards every variable the kernel holds [6], and running all cells
then executes them in page order. That is the only workflow in which the order on the page and
the order the machine used are the same.

## Which Python is this

A kernel is one specific Python interpreter, fixed when the notebook was opened. Under an
installation performed by `setup.sh`, that interpreter is in a folder named `msr-tutorials` on
the internal disk, and it holds pandas and matplotlib.

The next cell names it. Run `print(sys.executable)` in a separate cell for the full path on this
machine; that line is the first thing to check when an import fails [7].

### If you see this

```
ModuleNotFoundError: No module named 'pandas'
```

The attached kernel is not the environment pandas was installed into: the install succeeded and
the import fails because the two operations addressed different interpreters [7].

The fix is to switch kernels rather than to install pandas again. Open the kernel picker, select
`MSR Tutorials (Python 3.13)`, the name `setup.sh` registers for this series, and run the cell
below again.

#%% code
import sys
from pathlib import Path

kernel = Path(sys.executable)
# folder name only, so this notebook never commits anyone's home directory
print(f"Python {sys.version.split()[0]} from the {kernel.parents[1].name} environment")

#%% md
## Where the kernel is

Every path in this notebook is relative. `../data/sample/Filtered-OSS4SG-Project-Info.csv`
resolves one folder up, then into `data`, then into `sample`, relative to the working directory
of the kernel, which is not always the folder holding the notebook file. Published sources
disagree on the rule, so the cell below prints the answer for this machine.

That cell also adds the repository root to the list of locations Python searches for importable
code, which is what makes `import tutorial` work from inside `notebooks/`. The repository root is
the downloaded folder, the one holding `notebooks/`, `data/`, `tutorial/` and `setup.sh`. Expect
the two printed lines to read `notebooks` and `True`.

### If you see this

```
FileNotFoundError: [Errno 2] No such file or directory: '../data/sample/Filtered-OSS4SG-Project-Info.csv'
```

The path is correct relative to `notebooks/`, so the kernel is not in `notebooks/`. If the cell
below names the repository root rather than `notebooks`, drop the `../` from every path in this
notebook. If it names another directory, close the notebook, open a terminal, and start
JupyterLab from the repository root:

```
cd MSR-Tutorials
jupyter lab
```

Then open `notebooks/00-hello-jupyter.ipynb` from the file browser on the left.

Software Carpentry's introduction to pandas reaches the same error with a different filename [8].
The pattern to recognise is `[Errno 2] No such file or directory:` followed by the requested
path.

#%% code
print("working directory:", Path.cwd().name)
sys.path.insert(0, "..")

sample = Path("../data/sample")
print("data folder reachable:", sample.is_dir())

#%% md
## The tools

Four imports follow. `pandas` provides the table type and `matplotlib` the drawing functions.
`tutorial.style` and
`tutorial.checks` are two files inside this repository: the first holds the palette and the
figure defaults, so that every chart in the series is drawn to one specification, and the
second holds the assertion helpers, so that a failed exercise reports the likely mistake
rather than a bare `AssertionError`.

`tutorial/style.py` is 124 lines long.

#%% code
import pandas as pd
import matplotlib.pyplot as plt

from tutorial.style import OSS4SG, OSS, apply_style, label_bars, finish, savefig
from tutorial.checks import check, close_to, compare_to_paper

apply_style()
print("imports fine, figure style applied")

#%% md
### If you see this

```
NameError: name 'oss4sg' is not defined
```

The same message may name `fig` or any other identifier. It reports that in this session the
name was never assigned: a cell was skipped, or run before the cell that defines the name, or
the kernel restarted in between [9].

Every cell from here on depends on names created by the cells above it, which is what makes this
the most likely error in the notebook. The fix is not to locate the missing cell. It is Restart
Kernel and Run All Cells, on the Kernel menu in the classic Notebook and on the Run menu in
JupyterLab. A restart and run all of this notebook takes about four seconds, so it settles the
question rather than narrowing it.

#%% md
## Predict before you load

Each of the two files holds one row per project and 27 columns of metadata collected from
GitHub. The `Filtered-` prefix indicates that these
projects already passed the five quality filters the paper applies, which notebook 08 rebuilds
from the unfiltered data.

Before running anything, predict three of the 27 column names. Any attribute of a software
project is a legitimate prediction; the full list prints below.

Expect two files, one per group, at 797 kB and 744 kB.

#%% code
print("looking inside", sample)

for path in sorted(sample.glob("Filtered-*.csv")):
    print(f"  {path.name:<40} {path.stat().st_size / 1000:>6.0f} kB")

#%% md
`pd.read_csv` reads a comma separated file into a DataFrame. pandas describes a DataFrame as
two dimensional, size mutable, potentially heterogeneous tabular data with labelled rows and
columns [10].

The OSS4SG file is 797 kB. Expect the next cell to print
`<class 'pandas.core.frame.DataFrame'>`.

#%% code
oss4sg = pd.read_csv("../data/sample/Filtered-OSS4SG-Project-Info.csv")
print(type(oss4sg))

#%% md
## Three questions to ask of an unfamiliar table

The three are how large the table is, what it contains, and what a single row looks like:
`.shape`, `.columns` and `.head()`.

`.shape` returns a tuple of `(rows, columns)`, in that order [11], not columns then rows.
Expect `(193, 27)`.

#%% code
print(oss4sg.shape)

rows, columns = oss4sg.shape
print(f"{rows} projects, {columns} columns per project")

#%% md
The file holds 193 rows.

Table 1 of the paper reports 198 OSS4SG projects surviving the filters, and this file carries
193 rows. The gap is five, on the reading that one row is one project, and notebook 08 takes
it apart. Hold that reading provisionally: a later cell in this notebook tests it, and the gap
changes when it does.

Now the column names, against the prediction. Expect 27 numbered lines.

#%% code
print(f"{len(oss4sg.columns)} columns:\n")

for i, column in enumerate(oss4sg.columns, start=1):
    print(f"{i:>2}. {column}")

#%% md
`name`, `language` and `numStars` are predictable entries; several others are not.

`numCoreContributors` counts a project's core contributors, and the sentence in the paper that
defines them states two rules at once: the top 20 percent of a project's contributors, and the
contributors responsible for 80 percent of its commits [1]. On most projects those two rules
select different people, and notebook 09 implements both and shows where they diverge. Core
Contributor Count is one of the metrics in Table 3, which reports RQ1.

`lifespan` is a whole number, and comparing it against `startDate` and `lastContribution` on any
row identifies it as the count of days between the two. `SDG` carries a societal category, with
values in this file of the form `[3, 'Good Health and Well-Being']` or `Unknown`.

The naming convention is camel case with a `num` prefix on every count. It belongs to the
scraper that produced the file, not to pandas.

`.head()` returns the first n rows of a table, five by default [12]. It is a preview: it does not
sort, filter, or change the table. Twenty seven columns do not fit across a screen, so the next
cell requests five of them by name.

#%% code
columns_to_show = ["name", "language", "numStars", "numForks", "numCoreContributors"]
oss4sg[columns_to_show].head()

#%% md
The next cell places the shape
of what `.head()` returned beside the shape of the table it came from. Expect `(5, 27)` and
`(193, 27)`.

#%% code
preview = oss4sg.head()
print("what head handed back:", preview.shape)
print("the table itself:     ", oss4sg.shape)

#%% md
Five rows returned, and 193 rows remain. `.head()` copied the top of the table and left the
original unchanged.

Star count is the first of the paper's three popularity metrics, and warrants inspection
before any average is taken over it. `.describe()` reports eight summary numbers for a numeric
column [13].

#%% code
stars = oss4sg["numStars"]

stars.describe().round(1)

#%% md
Read the `min`, `max`, `mean` and `50%` rows against each other. The least starred project in
this file has 7 stars and the most starred has 38,359. The mean is 863.7, and the median, which
`.describe()` labels `50%`, is 217.

A mean over a distribution of that shape describes the largest project rather than the typical
one. The median does not move when one project acquires another ten thousand stars. Table 3 of
the paper compares these groups with Mann-Whitney U tests, which operate on ranks rather than raw
magnitudes for the same reason [1]. Notebook 11 builds that test from first principles.

Selecting a single column with square brackets returns a Series, a labelled one dimensional array
of values [14]. Series objects carry the summary methods, so `.median()` on a column returns the
median of that column [15].

#%% code
print(type(stars))
print("first three values:", stars.head(3).tolist())
print("median:            ", stars.median())

#%% md
One further inspection. `.value_counts()` reports how often each distinct
value appears in a column [16]. Applied to `language`, it characterises the corpus in five
lines. Expect JavaScript and Python at the top.

#%% code
languages = oss4sg["language"].value_counts()
missing_language = oss4sg["language"].isna().sum()

print(languages.head(5).to_string())
print()
print(f"rows with no language recorded: {missing_language}")

#%% md
JavaScript and Python tie at 45 rows each. Ruby follows at 21, Java at 20, TypeScript at 15. One
row has no language recorded at all, and pandas represents that absence as `NaN`. Missing values
carry their own hazards, which notebook 09 addresses.

## Predict before you run

The other file holds the conventional OSS projects, matched to the OSS4SG set by the same five
filters. Before running the next cell, write down two predictions: which group has the higher
median star count, and by what factor.

The cell loads the second file and computes both medians. Expect `(90, 27)` for its shape and
`True` for the column check.

#%% code
oss = pd.read_csv("../data/sample/Filtered-OSS-Project-Info.csv")

print("conventional OSS:", oss.shape)
print("OSS4SG:          ", oss4sg.shape)
print("same 27 columns? ", list(oss.columns) == list(oss4sg.columns))

#%% md
The two tables carry the same 27 columns, 193 rows against 90. Expect 217.0 for OSS4SG and
5393.5 for conventional OSS.

#%% code
oss4sg_median_stars = oss4sg["numStars"].median()
oss_median_stars = oss["numStars"].median()

print(f"\nOSS4SG            {oss4sg_median_stars:>9.1f}")
print(f"conventional OSS  {oss_median_stars:>9.1f}")
print(f"factor            {oss_median_stars / oss4sg_median_stars:>9.1f}")

#%% md
## Beside the paper

At the median, a conventional OSS project in this corpus carries about twenty five times the
stars of an OSS4SG one: 217 against 5,393.5.

The paper states:

> conventional OSS projects are significantly more popular than OSS4SG projects across
> all popularity metrics with a large effect size

Table 3 of the paper does not report medians. It reports a ratio, `(OSS4SG / OSS) - 1`, which is
-0.80 for star count, and every metric in that table is first divided by the project's source
code character count so that a large project and a small one can be compared on equal terms [1].
The raw median ratio computed here is -0.96. These are two measurements of two different
quantities, and agreement between them is not expected.

Run the comparison.

#%% code
raw_ratio = round(oss4sg_median_stars / oss_median_stars - 1, 2)

compare_to_paper("Star Count, (OSS4SG/OSS) - 1", raw_ratio, -0.80, tol=0.05)
check(
    oss4sg_median_stars < oss_median_stars,
    "The direction did not reproduce. Check that oss4sg_median_stars came from the OSS4SG "
    "file and oss_median_stars from the OSS file. Swapping the two filenames is the usual "
    "cause, and it flips the sign of everything downstream.",
)

#%% md
Two lines returned from two checks. `compare_to_paper` printed the comparison that ends in
`DIFFERS`, and `check` printed `passed`, because the direction it tests did hold. `DIFFERS` is
the correct outcome here and should not be suppressed.

What reproduced is the sign: both the raw median ratio and the paper's normalised ratio place
OSS4SG below conventional OSS on stars. What did not reproduce is the magnitude, because -0.96
compares raw medians and -0.80 compares the same metric after each project is divided by its
source code character count.

Reproducing a direction is a result, and it is the limit of what four lines of pandas can claim
about a published table. Notebook 11 builds the rest: the Mann-Whitney U test behind the
p-values, Cliff's delta behind the effect sizes, and the normalisation that makes the ratios
comparable.

## The figure

A matplotlib figure is an object built in memory and then saved. `plt.subplots()` returns two
objects: the figure, which is the page, and the axes, which is the pair of scales drawn on.
Matplotlib's documentation recommends this explicit style over the shorter `plt.bar(...)` form
for figures intended to be kept [17].

Building the chart takes two cells, because the figure persists between them. The first draws the
bars, the second labels them. Every figure in this series carries a title and both axis labels.

#%% code
groups = ["OSS4SG", "Conventional OSS"]
medians = [oss4sg_median_stars, oss_median_stars]

fig, ax = plt.subplots(figsize=(6, 4))
ax.bar(groups, medians, color=[OSS4SG, OSS], width=0.55)
fig

#%% code
label_bars(ax, fmt="{:.1f}")
ax.set_ylim(0, max(medians) * 1.15)  # headroom, or the top bar label is clipped
finish(
    ax,
    title="Median star count by project type",
    xlabel="Project type (193 OSS4SG rows, 90 conventional OSS rows)",
    ylabel="Stars (median)",
)
fig

#%% md
The bars start at zero because `set_ylim(0, ...)` specifies it. A bar chart whose axis starts
elsewhere exaggerates the difference it draws.

The figure exists in memory, and writing it to disk is a separate step. `savefig()` from the
series stylesheet writes at 150 dots per inch, creates the `figures/` folder if it is absent,
and prints the destination.

#%% code
figure_path = savefig(fig, "../figures/00-median-stars.png")

print("file exists:", figure_path.exists())
print(f"{figure_path.stat().st_size / 1000:.0f} kB on disk")

#%% md
Open `figures/00-median-stars.png` from the file browser. It is a PNG of the size the cell above
reported.

## 193 rows, how many projects

Each row is intended to describe one GitHub repository, meaning one project's code and its
history as github.com holds it. `.nunique()` counts distinct values in a column [18] and
`.duplicated()` returns a boolean Series marking every row whose value has been seen before [19],
so summing it counts the repeats.

Predict the answer before running the next cell. The table has 193 rows; how many distinct
project names does it hold?

#%% code
print("rows:                  ", len(oss4sg))
print("distinct project names:", oss4sg["name"].nunique())
print("difference:            ", len(oss4sg) - oss4sg["name"].nunique())

#%% md
The same question, asked twice more. `.duplicated()` on the `name` column counts rows whose
name has appeared before, which should return the difference the last cell printed.
`.duplicated()` on the whole table counts rows identical to an earlier row across all 27
columns, which is a stronger claim. Expect 7 and 0.

#%% code
print("names appearing twice:    ", oss4sg["name"].duplicated().sum())
print("rows identical throughout:", oss4sg.duplicated().sum())

#%% md
Seven names appear twice, so 193 rows describe 186 repositories. The second line reports that
none of the 193 rows is a copy of another across all 27 columns.

The next cell lists the seven and prints both rows of one of them beside a count of the columns
whose values differ.

#%% code
repeated = sorted(oss4sg.loc[oss4sg["name"].duplicated(), "name"])
for name in repeated:
    print(name)

pair = oss4sg[oss4sg["name"] == "medic/cht-core"]
differing = [c for c in oss4sg.columns if pair[c].nunique(dropna=False) > 1]
print(f"\n{len(differing)} of the 27 columns differ between the two rows:")
print(differing)

pair[["name", "lastContribution", "numCommits", "numStars", "SDG"]]

#%% md
Ten of the 27 columns differ between the two `medic/cht-core` rows. `lastContribution` records
when the project last received a commit, not when the row was written, and it moves from 13:22:12
to 20:12:45 on 2024-10-25, six hours and fifty minutes apart. The commit count moves from 11,891
to 11,892, five issue and pull request counts move by one or two, the two contributor lists
differ by one commit against one contributor's name, and `SDG` moves from
`[3, 'Good Health and Well-Being']` to `Unknown`. Nothing in the file records when either row was
collected, so which came first is inference and not measurement. Another of the seven,
`tidepool-org/uploader`, differs in the `SDG` column and in nothing else.

What this means for the dataset is not settled here. Two passes of the same scraper landing in
one file would produce it, and so would a merge that was intended to deduplicate and did not.
Both are consistent with the output and neither is demonstrated by it. Notebook 08 rebuilds the
filtering funnel from the unfiltered files, where the question is answered rather than
conjectured. Carrying seven unexplained rows into an analysis is how a paper acquires an erratum.

The repeats also change what the medians above counted. Every median so far was taken over 193
rows, and 186 of those rows is one row per project. `drop_duplicates` keeps the first row for
each name and drops the rest [20].

It also settles the arithmetic against Table 1. The paper reports 198 OSS4SG projects, this
file holds 193 rows, and those rows describe 186 projects, so the gap is five rows or twelve
projects depending on which is being counted.

Expect the star median to move from 217.0 to 222.5, the fork median from 144.0 to 145.0, and the
subscriber median to remain at 33.0.

#%% code
deduplicated = oss4sg.drop_duplicates(subset="name")

for column in ["numStars", "numForks", "numSubscribers"]:
    print(f"{column:<16} 193 rows: {oss4sg[column].median():>7.1f}"
          f"    186 projects: {deduplicated[column].median():>7.1f}")

#%% md
The saved bar chart carries the 193 row median, 217.0, because that is the number the cell above
it computed. The 186 project median is 222.5. Neither is wrong, and which one belongs in a paper
depends on whether the unit of analysis is a row or a project, a choice that has to be made and
stated rather than inherited from the file.

## How this series checks the work

Every exercise from here to notebook 14 ends in an assertion. A correct value prints one word. An
incorrect one prints a message naming the most likely mistake, because `AssertionError` alone
reports nothing useful.

Each exercise cell arrives with a working reference line already in it. Write an independent
version in a scratch cell first, then compare.

### Exercise 1

The conventional OSS table is loaded as `oss`. Put its row count into `oss_rows`, using the same
attribute applied to `oss4sg` above and noting which element of that tuple is which.

#%% code
oss_rows = oss.shape[0]

check(
    oss_rows == 90,
    "The file on disk has 90 rows. If you got 27 you read shape[1], the column count. "
    "If you got 91, that is the number Table 1 of the paper reports for conventional OSS "
    "after filtering, and the one row of difference between the paper and this file is "
    "part of what notebook 08 investigates.",
)

#%% md
<details><summary>Solution</summary>

```python
oss_rows = oss.shape[0]
```

`.shape` is a tuple, so `shape[0]` is the row count and `shape[1]` is the column count.
`len(oss)` returns the same number, because the length of a DataFrame is defined as its row
count. `oss.shape[1]` returns 27, and both tables carry the same 27 columns.

</details>

### Exercise 2

Fork count is the second of the paper's three popularity metrics. Compute the median number of
forks for OSS4SG and assign it to `oss4sg_median_forks`. `close_to` checks a number against an
expected value within a tolerance, which is how this series compares results that come back as
floating point.

#%% code
oss4sg_median_forks = oss4sg["numForks"].median()

close_to(
    oss4sg_median_forks,
    144.0,
    0.5,
    "The median fork count for OSS4SG is 144.0. If you got 1223.5 you took the median of "
    "the oss table instead of the oss4sg one. If you got 491.9 you took the mean, which "
    "five projects with more than 3,000 forks each pull upward.",
)

#%% md
<details><summary>Solution</summary>

```python
oss4sg_median_forks = oss4sg["numForks"].median()
```

144 forks against the conventional side's 1,223.5, a factor of 8.5, where stars gave 24.9. The
magnitudes are far apart; the direction is the same.

</details>

### Exercise 3

Redraw the bar chart with subscriber counts instead of stars and save it as
`figures/00-median-subscribers.png`. Copy the two figure cells from above and change four
things: the medians, the y axis label, the title, and the filename.

The assertion at the end checks that the file reached the disk, which is a different question
from whether a chart appeared on screen.

#%% code
subscriber_medians = [oss4sg["numSubscribers"].median(), oss["numSubscribers"].median()]
fig2, ax2 = plt.subplots(figsize=(6, 4))
ax2.bar(groups, subscriber_medians, color=[OSS4SG, OSS], width=0.55)
label_bars(ax2, fmt="{:.1f}")
ax2.set_ylim(0, max(subscriber_medians) * 1.15)
finish(ax2, title="Median subscriber count by project type", xlabel="Project type",
       ylabel="Subscribers (median)")
subscriber_path = savefig(fig2, "../figures/00-median-subscribers.png")
fig2

#%% code
check(
    subscriber_path.exists(),
    "Nothing arrived at figures/00-median-subscribers.png. A chart on screen is not a file "
    "on disk, and savefig is the step that writes one. Check the filename for a typo, and "
    "check the path starts with ../ because you are inside notebooks/.",
)

#%% md
<details><summary>Solution</summary>

```python
subscriber_medians = [oss4sg["numSubscribers"].median(), oss["numSubscribers"].median()]

fig2, ax2 = plt.subplots(figsize=(6, 4))
ax2.bar(groups, subscriber_medians, color=[OSS4SG, OSS], width=0.55)
label_bars(ax2, fmt="{:.1f}")
ax2.set_ylim(0, max(subscriber_medians) * 1.15)
finish(ax2, title="Median subscriber count by project type",
       xlabel="Project type", ylabel="Subscribers (median)")
savefig(fig2, "../figures/00-median-subscribers.png")
```

33 against 180.5, a factor of 5.5. Subscribers and watchers are two terms GitHub uses in this
area, and they do not carry the same meaning everywhere the API states them; notebook 04 takes
that confusion apart on the raw response.

</details>

All three of the metrics the paper groups under popularity are now computed. The quoted claim
covered all of them together, so the next cell places all three beside Table 3 at once.

#%% code
published = {"numStars": -0.80, "numForks": -0.76, "numSubscribers": -0.70}

for column, table3 in published.items():
    raw = round(oss4sg[column].median() / oss[column].median() - 1, 2)
    compare_to_paper(f"{column}, (OSS4SG/OSS) - 1", raw, table3, tol=0.05)

#%% md
Three metrics produced three negative ratios and three lines reading `DIFFERS`.

Direction reproduced three times out of three. Magnitude reproduced zero times out of three, and
every raw ratio sits below the published one, which is the expected outcome if the published
figures were computed on a normalised quantity and these were not.

## Where this goes

Run Restart Kernel and Run All Cells once, and check that the bracket numbers count from 1 to the
foot of the page with no gaps.

Notebook 01 leaves Python aside and opens github.com, so that a commit, a branch, a pull request
and a fork become objects rather than terms. From notebook 02 the GitHub API begins producing the
data this file was scraped from. Notebook 08 rebuilds the filter that reduced 1,039 candidate
repositories to the set these two files came from, and the five missing rows are resolved there.

#%% md
## References

[1] M. Ouf, S. Noei, Z. Van Iterson, M. Guizani, and Y. Zou, "An Empirical Analysis of
Community and Coding Patterns in OSS4SG vs. Conventional OSS," 2026. ACM, New York, NY,
USA, 13 pages. Replication package: https://doi.org/10.5281/zenodo.16337983

[2] Project Jupyter, "Notebook Basics." [Online]. Available:
https://jupyter-notebook.readthedocs.io/en/stable/examples/Notebook/Notebook%20Basics.html

[3] Real Python, "Jupyter Notebook: An Introduction." [Online]. Available:
https://realpython.com/jupyter-notebook-introduction/

[4] Project Jupyter, "Kernels (Programming Languages)." [Online]. Available:
https://docs.jupyter.org/en/stable/projects/kernels.html

[5] J. Grus, "I Don't Like Notebooks," JupyterCon, New York, NY, USA, Aug. 21, 2018.
[Online]. Available:
https://pyvideo.org/jupytercon-2018/i-dont-like-notebooks-joel-grus-allen-institute-for-artificial-intelligence.html

[6] Project Jupyter, "Running Code." [Online]. Available:
https://jupyter-notebook.readthedocs.io/en/stable/examples/Notebook/Running%20Code.html

[7] Saturn Cloud, "Jupyter Notebook: No Module Named Pandas." [Online]. Available:
https://saturncloud.io/blog/jupyter-notebook-no-module-named-pandas/

[8] Software Carpentry, "Reading Tabular Data into DataFrames," *Plotting and Programming
in Python*. [Online]. Available:
https://swcarpentry.github.io/python-novice-gapminder/07-reading-tabular.html

[9] UC Berkeley DataHub, "Troubleshooting Python Errors," *Curriculum Guide*. [Online].
Available: https://curriculum-guide.datahub.berkeley.edu/support/troubleshooting/python

[10] pandas development team, "pandas.DataFrame." [Online]. Available:
https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html

[11] pandas development team, "pandas.DataFrame.shape." [Online]. Available:
https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.shape.html

[12] pandas development team, "pandas.DataFrame.head." [Online]. Available:
https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.head.html

[13] pandas development team, "pandas.Series.describe." [Online]. Available:
https://pandas.pydata.org/docs/reference/api/pandas.Series.describe.html

[14] pandas development team, "pandas.Series." [Online]. Available:
https://pandas.pydata.org/docs/reference/api/pandas.Series.html

[15] pandas development team, "pandas.Series.median." [Online]. Available:
https://pandas.pydata.org/docs/reference/api/pandas.Series.median.html

[16] pandas development team, "pandas.Series.value_counts." [Online]. Available:
https://pandas.pydata.org/docs/reference/api/pandas.Series.value_counts.html

[17] Matplotlib development team, "Matplotlib Application Interfaces (APIs)." [Online].
Available: https://matplotlib.org/stable/users/explain/figure/api_interfaces.html

[18] pandas development team, "pandas.Series.nunique." [Online]. Available:
https://pandas.pydata.org/docs/reference/api/pandas.Series.nunique.html

[19] pandas development team, "pandas.DataFrame.duplicated." [Online]. Available:
https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.duplicated.html

[20] pandas development team, "pandas.DataFrame.drop_duplicates." [Online]. Available:
https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.drop_duplicates.html
