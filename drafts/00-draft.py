#%% md
# 00. Hello, Jupyter

Thirty minutes from now there will be a bar chart on your screen with two bars on it, one
green and one indigo, saved as a PNG file you can open from your file browser. The green
bar is the median star count over the 193 open source for social good rows in this
dataset. The indigo bar is the median star count of 90 conventional open source projects.
Both numbers come out of the dataset behind a 2026 paper from this lab [1], and the gap
between the two bars is the first finding that paper reports, on your screen because you
computed it.

Five ideas get you there and no more: a cell, a kernel, a DataFrame, a median, and a
saved figure. No statistics and no terminal.

If something breaks, it will almost certainly be one of three errors. Each one has a box
in this notebook with the exact text you will see and the exact fix.

## Running a cell

The grey box below this paragraph is a code cell. Click once anywhere inside it. A
coloured border appears around it, which means the cell has the keyboard and anything you
type goes into that cell.

Now hold Shift and press Enter.

Jupyter takes the contents of the cell, hands them to a separate program called the
kernel, waits while the kernel runs them, and prints whatever comes back underneath.

The cell below prints two things by two different routes. Anything handed to `print` is
written out as the cell runs, and on top of that Jupyter displays the value of the last
expression in the cell, which is why a bare `2 + 2` produces a `4` labelled `Out` with no
`print` anywhere near it.

Two modes are worth knowing on day one. Pressing Enter puts you in edit mode, where the
keyboard types into the selected cell. Pressing Esc puts you in command mode, where the
keyboard operates on the notebook instead: `a` inserts a cell above, `b` inserts one
below, `m` turns the selected cell into text, `y` turns it back into code, and `z` undoes
the last cell operation [2].

#%% code
print("the kernel is awake")
2 + 2

#%% md
## The number in the square brackets

Look to the left of the cell you ran. Before you ran it, it read `In [ ]`. Now it reads
`In [1]`.

That number is not the cell's position on the page. It is the order in which cells have
been run since the kernel started [3]. Run the cell above a second time and it becomes
`In [2]`. Run it once more and it becomes `In [3]`, because the counter records runs and
not cells.

| What you see | What it means |
|---|---|
| `In [ ]` | this cell has not run since the kernel started |
| `In [*]` | the kernel is busy running this cell right now |
| `In [7]` | this was the seventh cell run in this session |

The counter matters because a notebook is not a script. A script runs top to bottom once
and forgets everything when it exits. A notebook runs one cell at a time, in whatever
order you press Shift+Enter, and the kernel keeps every variable you made until you
restart it.

The next two cells make that concrete. Run the first one once. Then run the second one
three times in a row, watching both the bracket number and the printed line.

#%% code
runs = 0
print(f"counter set to {runs}")

#%% code
runs = runs + 1
print(f"this cell has run {runs} time(s) since the counter was set")

#%% md
### What the counter proves

If you ran that second cell three times, the printed number climbed to 3 while the code in
the cell never changed. The output saved in this file reads 1, because the run that
produced it was a restart and run all, and a run all executes every cell exactly once. The
value of `runs` does not live in the notebook file. It lives in the kernel's memory, and
the kernel is a separate running process that executes your code and holds your variables
[4].

One consequence catches every beginner. Delete the cell that created `runs`, or edit it
into something else, and `runs` is still there. The kernel does not forget on your behalf.
A notebook can therefore look, on the page, like something that could never have produced
the output shown, because the output came from a cell that no longer exists. The canonical
reference on this hidden state is Joel Grus's 2018 JupyterCon talk [5], and it is the most
common reason a notebook that works on one machine fails on the next.

There is one honest test, and you should run it before showing anyone your work: the
Restart Kernel and Run All Cells command, which sits on the Kernel menu in the classic
Notebook and on the Run menu in JupyterLab. Restarting throws away every variable the
kernel holds [6], and running all cells then executes them in page order. That is the only
workflow where the order you see and the order the machine used are the same order.

## Which Python is this, exactly

A kernel is one specific Python interpreter, chosen when you opened the notebook. If you
installed this series with `setup.sh`, that interpreter lives in a folder called
`msr-tutorials` on your internal disk, and it is the one holding pandas and matplotlib.

The next cell names it. To see the full path on your own machine, run
`print(sys.executable)` in a cell of your own; that one line is the first thing to check
whenever an import fails [7].

### If you see this

```
ModuleNotFoundError: No module named 'pandas'
```

the kernel you are attached to is not the environment pandas was installed into. This
happens to almost everyone once: you install a package into one Python, the notebook is
running a different one, so the install succeeds and the import still fails [7].

The fix is to switch kernels, not to install pandas again. Open the kernel picker, choose
`MSR Tutorials (Python 3.13)`, which is the name `setup.sh` registers for this series, and
run the cell below again.

#%% code
import sys
from pathlib import Path

kernel = Path(sys.executable)
# folder name only, so this notebook never commits anyone's home directory
print(f"Python {sys.version.split()[0]} from the {kernel.parents[1].name} environment")

#%% md
## Where the kernel thinks it is

Every path in this notebook is relative. `../data/sample/Filtered-OSS4SG-Project-Info.csv`
means go up one folder from here, then down into `data`, then into `sample`. Relative to
what, though? Relative to the kernel's working directory, which is not always the folder
the notebook file sits in. Published sources disagree about the rule, so the cell below
prints the answer for your machine instead of asserting one.

That cell also adds the repository root to the list of places Python searches for
importable code, which is what makes `import tutorial` work from inside `notebooks/`. The
repository root is the folder you downloaded, the one holding `notebooks/`, `data/`,
`tutorial/` and `setup.sh`. Expect the two printed lines to read `notebooks` and `True`.

### If you see this

```
FileNotFoundError: [Errno 2] No such file or directory: '../data/sample/Filtered-OSS4SG-Project-Info.csv'
```

the path is correct relative to `notebooks/`, so the kernel is not in `notebooks/`. Read
what the cell below printed. If it names the repository root rather than `notebooks`, drop
the `../` from every path in this notebook. If it names somewhere else entirely, close the
notebook, open a terminal, and start JupyterLab from the repository root:

```
cd MSR-Tutorials
jupyter lab
```

Then open `notebooks/00-hello-jupyter.ipynb` through the file browser down the left side.

Software Carpentry's introduction to pandas hits the same error with a different filename
[8]. The shape to recognise is `[Errno 2] No such file or directory:` followed by the
exact path you asked for.

#%% code
print("working directory:", Path.cwd().name)
sys.path.insert(0, "..")

sample = Path("../data/sample")
print("data folder reachable:", sample.is_dir())

#%% md
## The tools

Four imports. `pandas` is the table library and `matplotlib` is the drawing library, and
between them they do almost everything in this series. `tutorial.style` and
`tutorial.checks` are two small files inside this repository: the first holds the palette
and the figure defaults so that every chart in the series looks like it came from the same
paper, and the second holds the assertion helpers so that a failed exercise tells you what
went wrong instead of printing `AssertionError` and stopping.

Open `tutorial/style.py` whenever you are curious. It is 124 lines long and holds no
surprises.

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

or the same message about `fig`, or about any other name you are certain you defined. The
kernel is telling you the truth: in this session, that name was never assigned. A cell was
skipped, or run before the cell that defines the name, or the kernel restarted in between
[9].

Every cell from here on depends on names the cells above it created, which is what makes
this the error you are most likely to meet. The fix is not to hunt for the missing cell. It
is Restart Kernel and Run All Cells, on the Kernel menu in the classic Notebook and on the
Run menu in JupyterLab. A restart and run all of this notebook takes about four seconds end
to end, so the fix costs you almost nothing and it settles the question rather than
narrowing it.

#%% md
## Predict before you load

Two files ship with this repository, one per group of projects. Each holds one row per
project and 27 columns of metadata scraped from GitHub. `Filtered-` in the name means
these projects already passed the five quality filters the paper applies, which notebook
08 rebuilds from the unfiltered data.

Before you run anything, predict three of the 27 column names. Write them down, on paper
or in a text cell of your own. Anything you would want to know about a software project
counts as a guess.

The real list prints later, in the cell that enumerates the columns of the loaded file.
What you are calibrating is your sense of what this kind of dataset contains, and a wrong
guess costs nothing.

The next cell lists what is on disk. Expect two files, one per group, at 797 kB and 744 kB.

#%% code
print("looking inside", sample)

for path in sorted(sample.glob("Filtered-*.csv")):
    print(f"  {path.name:<40} {path.stat().st_size / 1000:>6.0f} kB")

#%% md
`pd.read_csv` reads a comma separated file into a DataFrame. pandas describes a DataFrame
as two dimensional, size mutable, potentially heterogeneous tabular data with labelled
rows and columns [10]. A spreadsheet, in other words, that Python can do arithmetic on.

The OSS4SG file is 797 kB. Expect the next cell to print
`<class 'pandas.core.frame.DataFrame'>`.

#%% code
oss4sg = pd.read_csv("../data/sample/Filtered-OSS4SG-Project-Info.csv")
print(type(oss4sg))

#%% md
## The three questions you ask a table you have never seen

How big is it, what is in it, and what does one row look like. In pandas those are
`.shape`, `.columns` and `.head()`, and you will type them often enough that they stop
being decisions.

`.shape` returns a tuple of `(rows, columns)`, in that order [11]. Not columns then rows,
which is the mistake everyone makes once. Expect `(193, 27)`.

#%% code
print(oss4sg.shape)

rows, columns = oss4sg.shape
print(f"{rows} projects, {columns} columns per project")

#%% md
193 rows.

Table 1 of the paper reports 198 OSS4SG projects surviving the filters, and this file
carries 193 rows. A gap of five, on the reading that one row is one project, and notebook
08 takes it apart. Hold that reading loosely: a later cell in this notebook tests it, and
the gap moves when it does.

Now the column names, against your prediction. Expect 27 numbered lines.

#%% code
print(f"{len(oss4sg.columns)} columns:\n")

for i, column in enumerate(oss4sg.columns, start=1):
    print(f"{i:>2}. {column}")

#%% md
Some of those you probably guessed. `name`, `language` and `numStars` are the obvious
ones. Others you almost certainly did not.

`numCoreContributors` counts a project's core contributors, and the sentence in the paper
that defines them names two rules at once: the top 20 percent of a project's contributors,
and the contributors responsible for 80 percent of its commits [1]. On most projects those
two rules select different people, and notebook 09 implements both and shows where they
part. Core Contributor Count is one of the metrics in Table 3, which reports RQ1.

`lifespan` is a whole number, and comparing it against `startDate` and `lastContribution`
on any row shows it is the count of days between the two. `SDG` carries a societal
category for the project, and its values in this file look like
`[3, 'Good Health and Well-Being']` or `Unknown`.

The naming convention is camel case with a `num` prefix on every count. That belongs to
the scraper that produced the file, not to pandas, and other datasets will do it
differently.

`.head()` returns the first n rows of a table, five by default [12]. It is a preview and
nothing more: it does not sort, filter, or change the table. Beginners lose afternoons to
this, convinced their data was truncated. Twenty seven columns will not fit across a
screen, so ask for five of them by name.

#%% code
columns_to_show = ["name", "language", "numStars", "numForks", "numCoreContributors"]
oss4sg[columns_to_show].head()

#%% md
A preview that quietly shrank the table would be a trap, so check. The next cell puts the
shape of what `.head()` returned beside the shape of the table it came from. Expect
`(5, 27)` and `(193, 27)`.

#%% code
preview = oss4sg.head()
print("what head handed back:", preview.shape)
print("the table itself:     ", oss4sg.shape)

#%% md
Five rows came back and 193 rows are still there. `.head()` made a copy of the top of the
table for you to look at and left the original alone.

Star count is the first of the paper's three popularity metrics, so it is worth a closer
look before taking any average of it. `.describe()` prints eight summary numbers for a
numeric column at once [13].

#%% code
stars = oss4sg["numStars"]

stars.describe().round(1)

#%% md
Read the `min`, `max`, `mean` and `50%` rows against each other. The least starred project
in this file has 7 stars and the most starred has 38,359. The mean sits at 863.7, and the
median, which `.describe()` labels `50%`, at 217.

A mean over a distribution shaped like that describes the largest project more than the
typical one. The median, the value with half the projects above it and half below, does
not move when one project acquires another ten thousand stars. Table 3 of the paper
compares these groups with Mann-Whitney U tests, which work on ranks rather than raw
magnitudes for the same reason [1]. Notebook 11 builds that test from first principles.

Pull a single column out with square brackets and you get a Series, a labelled one
dimensional array of values [14]. Series objects carry the summary methods, so `.median()`
on a column returns the median of that column [15].

#%% code
print(type(stars))
print("first three values:", stars.head(3).tolist())
print("median:            ", stars.median())

#%% md
One more inspection worth the keystrokes before moving on. `.value_counts()` reports how
often each distinct value appears in a column [16]. Run it on `language` and the shape of
this corpus arrives in five lines. Expect JavaScript and Python at the top.

#%% code
languages = oss4sg["language"].value_counts()
missing_language = oss4sg["language"].isna().sum()

print(languages.head(5).to_string())
print()
print(f"rows with no language recorded: {missing_language}")

#%% md
JavaScript and Python tie at 45 rows each. Ruby follows at 21, Java at 20, TypeScript at
15. One row has no language recorded at all, and pandas represents that absence as `NaN`.
Missing values have their own hazards and notebook 09 gives them proper attention.

## Predict before you run

The other file holds the conventional OSS projects, matched to the OSS4SG set by the same
five filters. Before you run the next cell, predict two things and write them down.

Which group has the higher median star count, and by what factor? A factor of two would
mean one group is twice as visible as the other. Write your number down before the cell
prints its own.

The cell loads the second file and then computes both medians. Expect `(90, 27)` for its
shape and `True` for the column check.

#%% code
oss = pd.read_csv("../data/sample/Filtered-OSS-Project-Info.csv")

print("conventional OSS:", oss.shape)
print("OSS4SG:          ", oss4sg.shape)
print("same 27 columns? ", list(oss.columns) == list(oss4sg.columns))

#%% md
Two tables, the same 27 columns, 193 rows against 90. Now the number itself.
Expect 217.0 for OSS4SG and 5393.5 for conventional OSS.

#%% code
oss4sg_median_stars = oss4sg["numStars"].median()
oss_median_stars = oss["numStars"].median()

print(f"\nOSS4SG            {oss4sg_median_stars:>9.1f}")
print(f"conventional OSS  {oss_median_stars:>9.1f}")
print(f"factor            {oss_median_stars / oss4sg_median_stars:>9.1f}")

#%% md
## Beside the paper

217 against 5,393.5. At the median, a conventional OSS project in this corpus carries
about twenty five times the stars of an OSS4SG one.

The paper puts it this way:

> conventional OSS projects are significantly more popular than OSS4SG projects across
> all popularity metrics with a large effect size

Here is the part a tutorial usually skips. Table 3 of the paper does not report medians.
It reports a ratio, `(OSS4SG / OSS) - 1`, which is -0.80 for star count, and every metric
in that table is first divided by the project's source code character count so that a
large project and a small one can be compared on equal terms [1]. Your raw median ratio
is -0.96. Those are two different measurements of two different quantities, and there is
no reason to expect them to agree.

Run the comparison anyway, and read what it prints.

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
Two lines came back from two different checks. `compare_to_paper` printed the comparison
that ends in `DIFFERS`, and `check` printed `passed`, because the direction it tests did
hold. `DIFFERS` is the correct outcome here and you should not try to make it go away.

What reproduced is the sign. Both your raw median ratio and the paper's normalised ratio
put OSS4SG below conventional OSS on stars, which is the direction the sentence you quoted
claims. What did not reproduce is the magnitude, because -0.96 compares raw medians and
-0.80 compares the same metric after each project is divided by its source code character
count.

Reproducing a direction is a real result, and it is the honest limit of what four lines of
pandas can claim about a published table. Notebook 11 builds the rest: the Mann-Whitney U
test behind the p-values, Cliff's delta behind the effect sizes, and the normalisation
that makes the ratios comparable in the first place.

## The figure

A matplotlib figure is an object you build in memory and then save. `plt.subplots()` hands
back two of them: the figure, which is the page, and the axes, which is the pair of scales
you draw on. Matplotlib's own documentation recommends this explicit style over the
shorter `plt.bar(...)` form for anything you intend to keep [17].

Building the chart takes two cells here, because the figure survives between them. The
first draws the bars and shows you an unlabelled chart. The second labels it. Every figure
in this series gets a title and both axis labels; a chart without them is a decoration,
not a result.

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
The bars start at zero because `set_ylim(0, ...)` says so. A bar chart whose axis starts
somewhere else exaggerates whatever difference it is drawing.

The figure exists in memory. Writing it to disk is a separate step. `savefig()` from the
series stylesheet does that at 150 dots per inch, creates the `figures/` folder if it is
missing, and prints where the file landed.

#%% code
figure_path = savefig(fig, "../figures/00-median-stars.png")

print("file exists:", figure_path.exists())
print(f"{figure_path.stat().st_size / 1000:.0f} kB on disk")

#%% md
Open `figures/00-median-stars.png` from your file browser. It is a real PNG, the size the
cell above printed, and it will still be there tomorrow whether or not this kernel is
running. That file, made from a published paper's own dataset by code you ran yourself, is
the thirty minute promise at the top of this notebook, delivered.

## 193 rows, how many projects

One more thing about this file, and it is the kind of thing you find only by looking.

Each row is meant to describe one GitHub repository, meaning one project's code and its
history as github.com holds it. `.nunique()` counts distinct values in a column [18] and
`.duplicated()` returns a boolean Series marking every row whose value has been seen
before [19], so summing it counts the repeats.

Predict the answer before you run the next cell. The table has 193 rows, so how many
distinct project names does it hold?

#%% code
print("rows:                  ", len(oss4sg))
print("distinct project names:", oss4sg["name"].nunique())
print("difference:            ", len(oss4sg) - oss4sg["name"].nunique())

#%% md
The same question, asked twice more. `.duplicated()` on the `name` column counts rows
whose name has appeared before, which should return the difference the last cell printed.
`.duplicated()` on the whole table counts rows identical to an earlier row across all 27
columns, which is a different and much stronger claim. Expect 7 and 0.

#%% code
print("names appearing twice:    ", oss4sg["name"].duplicated().sum())
print("rows identical throughout:", oss4sg.duplicated().sum())

#%% md
Seven names appear twice, so 193 rows describe 186 repositories. The second line says none
of the 193 rows is a copy of another across all 27 columns.

Here are the seven, and then both rows of one of them beside a count of the columns whose
values moved.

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
Ten of the 27 columns differ between the two `medic/cht-core` rows. `lastContribution`
records when the project last received a commit, not when the row was written, and it
moves from 13:22:12 to 20:12:45 on 2024-10-25, six hours and fifty minutes apart. The commit
count moves from 11,891 to 11,892, five issue and pull request counts move by one or two,
the two contributor lists differ by one commit against one contributor's name, and `SDG`
moves from `[3, 'Good Health and Well-Being']` to `Unknown`. Nothing in the file records
when either row was collected, so which came first is inference and not measurement.
Another of the seven, `tidepool-org/uploader`, differs in the `SDG` column and in nothing
else at all.

What that means for the dataset is not settled in this notebook. Two passes of the same
scraper landing in one file would produce this. So would a merge that was supposed to
deduplicate and did not. Both are consistent with what is on the screen and neither is
demonstrated by it, and the difference between those two sentences is most of what
empirical software engineering is. Notebook 08 rebuilds the filtering funnel from the
unfiltered files, which is where the question gets answered rather than guessed at.

Write the question down. Carrying seven unexplained rows into an analysis is how a paper
acquires an erratum.

The repeats also change what the medians above counted. Every median in this notebook so
far was taken over 193 rows, and 186 of those rows is one row per project.
`drop_duplicates` keeps the first row for each name and drops the rest [20], which is
enough to measure how far the repeats moved the answer.

It settles the arithmetic against Table 1 as well. The paper reports 198 OSS4SG projects,
this file holds 193 rows, and those rows describe 186 projects, so the gap is five rows or
twelve projects depending on which you are counting.

Expect the star median to move from 217.0 to 222.5, the fork median from 144.0 to 145.0,
and the subscriber median to stay at 33.0.

#%% code
deduplicated = oss4sg.drop_duplicates(subset="name")

for column in ["numStars", "numForks", "numSubscribers"]:
    print(f"{column:<16} 193 rows: {oss4sg[column].median():>7.1f}"
          f"    186 projects: {deduplicated[column].median():>7.1f}")

#%% md
The bar chart you saved carries the 193 row median, 217.0, because that is the number the
cell above it computed. The 186 project median is 222.5. Neither is wrong, and which one
belongs in a paper depends on whether the unit of analysis is a row or a project, a choice
you have to make and state rather than inherit from the file.

## How this series checks your work

Every exercise from here to notebook 14 ends in an assertion. If the value you produced is
right, one word prints. If it is wrong, the message names the mistake you most likely made,
because `AssertionError` on its own has never helped anybody.

Each exercise cell arrives with a working reference line already in it. Cover it with your
hand, write your own version in a scratch cell first, then compare.

### Exercise 1

The conventional OSS table is loaded as `oss`. Put its row count into `oss_rows`, using
the same attribute you used on `oss4sg` and remembering which element of that tuple is
which.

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
`len(oss)` returns the same number, because the length of a DataFrame is defined as its
row count. `oss.shape[1]` returns 27, and both tables carry the same 27 columns, which is
what makes them comparable at all.

</details>

### Exercise 2

Fork count is the second of the paper's three popularity metrics. Compute the median
number of forks for OSS4SG and put it in `oss4sg_median_forks`. `close_to` checks a number
against an expected value within a tolerance, which is how this series compares results
that come back as floating point.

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

144 forks against the conventional side's 1,223.5, a factor of 8.5, where stars gave 24.9.
The two magnitudes are far apart and the direction is the same in both.

</details>

### Exercise 3

Redraw the bar chart with subscriber counts instead of stars and save it as
`figures/00-median-subscribers.png`. Copy the two figure cells from above and change four
things: the medians, the y axis label, the title, and the filename.

The assertion at the end checks that the file reached the disk, which is a different
question from whether a chart appeared on your screen.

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

33 against 180.5, a factor of 5.5. Subscribers and watchers are two words GitHub uses in
this area and they do not mean the same thing everywhere the API says them; notebook 04
takes that confusion apart on the raw response.

</details>

You have now computed all three of the metrics the paper groups under popularity. The
claim you quoted earlier was about all of them together, so put all three next to Table 3
at once.

#%% code
published = {"numStars": -0.80, "numForks": -0.76, "numSubscribers": -0.70}

for column, table3 in published.items():
    raw = round(oss4sg[column].median() / oss[column].median() - 1, 2)
    compare_to_paper(f"{column}, (OSS4SG/OSS) - 1", raw, table3, tol=0.05)

#%% md
Three metrics, three negative ratios, three lines reading `DIFFERS`.

Direction reproduced three times out of three. Magnitude reproduced zero times out of
three, and every raw ratio sits below the published one, which is what you would expect if
the published figures were computed on a normalised quantity and yours were not. That is
the whole result an unnormalised median can support.

## Where this goes

As the last thing you do here, run Restart Kernel and Run All Cells once and watch the
bracket numbers count from 1 to the foot of the page with no gaps in the sequence. That run
is the one that settles whether this page does what it claims.

Notebook 01 leaves Python alone entirely and opens github.com, so that a commit, a branch,
a pull request and a fork stop being words and become things you have pointed at. From
notebook 02 the GitHub API starts producing the data this file was scraped from. By
notebook 08 you rebuild the filter that took 1,039 candidate repositories down to the set
these two files came from, and the five missing rows stop being a note in the margin.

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
