# Research pack: `00-hello-jupyter.ipynb`

Audience: absolute beginner (never opened a terminal, never used Python for data, never seen Jupyter). Target: 30 minutes, pure success experience, zero theory beyond what is load-bearing.

All URLs below were fetched and returned HTTP 200 during this research session (2026-07-27) unless flagged otherwise. Verbatim quotes are marked with `>` or quotation marks and are copy-pasted from the fetched page text, not paraphrased.

---

## 1. Jupyter fundamentals for absolute beginners

### What a kernel is, in the project's own words

Two independent primary-source quotes, both from Project Jupyter's own documentation:

> "Kernels are programming language specific processes that run independently and interact with the Jupyter Applications and their user interfaces."
— *Kernels (Programming Languages)*, https://docs.jupyter.org/en/stable/projects/kernels.html

> "Code is run in a separate process called the Kernel."
— *Running Code*, https://jupyter-notebook.readthedocs.io/en/stable/examples/Notebook/Running%20Code.html

A third phrasing, quoted *by* the Software Carpentry lesson and attributed by them to the JupyterLab docs (I did not independently re-verify this exact sentence on jupyterlab.readthedocs.io myself, so treat it as secondhand):

> The JupyterLab docs "define kernels as 'separate processes started by the server that runs your code in different programming languages and environments.'"
— https://swcarpentry.github.io/python-novice-gapminder/01-run-quit.html

**Plain synthesis for the notebook:** a kernel is a separate running process — a specific Python interpreter — that actually executes your code and holds your variables in memory. The notebook document (the `.ipynb` file / what you see in the browser) is not the same thing as the kernel.

### What `In [ ]` / `In [*]` / `In [3]` means

- **`In [ ]`** — cell has not been executed yet. In the underlying notebook file format, this corresponds to `execution_count: null`. Formal spec: "They also have an execution_count, which must be an integer or `null`." — *The Notebook file format*, https://nbformat.readthedocs.io/en/latest/format_description.html
- **`In [3]`** — the cell has finished running, and `3` is *not* the cell's position on the page — it is the order in which this cell was run relative to every other cell run in the *current kernel session*. Real Python states this plainly: "The square braces will auto fill with a number that indicates the order that you ran the cells. For example, if you open a fresh Notebook and run the first cell at the top of the Notebook, the square braces will fill with the number 1." — https://realpython.com/jupyter-notebook-introduction/ (see sourcing note in §5 on this URL). The official docs demonstrate the same behavior by example (`[1]`, `[2]`, `[3]` on successive cells) at https://jupyter-notebook.readthedocs.io/en/stable/examples/Notebook/Running%20Code.html, though that page does not spell the rule out in prose.
- **`In [*]`** — the kernel is currently busy running that cell. **Caveat:** I could not find this asterisk convention documented in Jupyter's own primary docs (checked `docs.jupyter.org`, `jupyter-notebook.readthedocs.io`, `nbformat.readthedocs.io`, `ipython.readthedocs.io` — none define the asterisk explicitly). It is, however, universally and consistently described the same way across secondary/practitioner sources, e.g. bobbyhadz.com's "Jupyter Notebook not running code Stuck on In [*]" troubleshooting page. Treat "busy" as correct but sourced to secondary material, not a project-primary quote.

### Modal editing: command mode vs. edit mode

Verbatim from *Notebook Basics*, https://jupyter-notebook.readthedocs.io/en/stable/examples/Notebook/Notebook%20Basics.html:

> "Starting with IPython 2.0, the Jupyter Notebook has a modal user interface. This means that the keyboard does different things depending on which mode the Notebook is in. There are two modes: edit mode and command mode."
>
> "Edit mode is indicated by a green cell border and a prompt showing in the editor area... When a cell is in edit mode, you can type into the cell, like a normal text editor. Enter edit mode by pressing Enter or using the mouse to click on a cell's editor area."
>
> "Command mode is indicated by a grey cell border with a blue left margin... When you are in command mode, you are able to edit the notebook as a whole, but not type into individual cells. Most importantly, in command mode, the keyboard is mapped to a set of shortcuts... Enter command mode by pressing Esc or using the mouse to click outside a cell's editor area."
>
> "The most important keyboard shortcuts are Enter, which enters edit mode, and Esc, which enters command mode."
>
> "We recommend learning the command mode shortcuts in the following rough order:
> 1. Basic navigation: enter, shift-enter, up/k, down/j
> 2. Saving the notebook: s
> 3. Change Cell types: y, m, 1-6, t
> 4. Cell creation: a, b
> 5. Cell editing: x, c, v, d, z
> 6. Kernel operations: i, 0 (press twice)"

Note the source's exact phrasing is "d" (pressed twice, i.e. "dd") under Cell editing, and "0 (press twice)" — i.e. "00" — under Kernel operations; the docs describe these as key-presses, not literally spelling "dd"/"00" as tokens. A secondary source (a Jupyter shortcuts cheat sheet cross-checked via search) confirms the conventional shorthand: **dd** = delete selected cell, **z** = undo last cell deletion, **00** = restart the kernel. These are consistent with, but not verbatim from, the official page.

Software Carpentry's lesson gives a second, independently-worded but consistent explanation, plus an active-practice exercise:

> "If you press Esc and Return alternately, the outer border of your code cell will change from gray to blue. These are the Command (gray) and Edit (blue) modes of your notebook. Command mode allows you to edit notebook-level features, and Edit mode changes the content of cells."
— https://swcarpentry.github.io/python-novice-gapminder/01-run-quit.html

### Kernel > Restart and Run All

The classic Notebook docs describe the two halves of this action separately rather than as one combined menu item:

> "The kernel maintains the state of a notebook's computations. You can reset this state by restarting the kernel."
— *Running Code*, https://jupyter-notebook.readthedocs.io/en/stable/examples/Notebook/Running%20Code.html

> "The 'Cell' menu has a number of menu items for running code in different ways. These includes: Run and Select Below, Run and Insert Below, Run All, Run All Above, Run All Below"
— same page

The combined "Restart Kernel and Run All Cells" action (JupyterLab's Run-menu command, internal id `runmenu:restart-and-run-all` per JupyterLab community/GitHub discussion — I did not find a single doc sentence stating the internal id, so treat the id as secondary-sourced) does both at once: it throws away all kernel memory, then executes every cell from the top in page order. **Why this is the only honest test:** it is the only workflow that forces the *visible* order of cells (top to bottom) and the *actual execution* order (whatever the kernel remembers) to be identical. Any other way of "it runs on my machine" can be true only because of leftover state from cells you ran out of order, edited, or deleted — exactly the hidden-state failure mode in §2 below.

---

## 2. Classic beginner failure modes, with literal error text

For each error I reproduced the exact Python exception text locally (Python 3.14, `/opt/homebrew/opt/python@3.14/bin/python3.14`, via `python3 -c "..."`, this session) and cross-checked the message format against an independent, official source where one exists. The *exception type and message* are identical in Jupyter (IPython only changes the traceback framing around them, e.g. showing `Cell In[3], line 1` instead of `File "<string>", line 1` — I do not have IPython installed on this machine to reproduce that framing verbatim, so the framing text below is the plain-Python framing, not the IPython one; the error line itself is unaffected by that difference).

### `ModuleNotFoundError: No module named 'pandas'`

Locally reproduced exact text:
```
Traceback (most recent call last):
  File "<string>", line 2, in <module>
    import pandas
ModuleNotFoundError: No module named 'pandas'
```

**Mechanism:** the notebook is attached to one specific kernel = one specific Python interpreter/environment. If `pandas` was installed into a *different* Python (e.g. via a terminal `pip install pandas` that targeted a different environment than the one Jupyter's kernel is running), the import fails inside the notebook even though the install "succeeded." Practitioner summary (secondary source, not official docs): "pandas is almost always installed somewhere — just not in the interpreter or kernel that ran your code... your notebook's kernel is a completely different Python, so the import fails inside Jupyter even though the terminal works." — Saturn Cloud, https://saturncloud.io/blog/jupyter-notebook-no-module-named-pandas/

**The diagnostic the learner needs:** `import sys; sys.executable` prints the absolute path of the Python interpreter the running kernel is actually using. Verified locally this session: `python3 -c "import sys; print(sys.executable)"` printed `/opt/homebrew/opt/python@3.14/bin/python3.14` on this machine — i.e., this is a real, working diagnostic line, not merely a claim about what it should print; the actual value will of course differ per learner/machine.

### `FileNotFoundError: [Errno 2] No such file or directory: '...'`

Locally reproduced (arbitrary filename):
```
FileNotFoundError: [Errno 2] No such file or directory: 'data/does_not_exist.csv'
```

Independently confirmed in an official teaching context with the *exact same message shape*, using a real filename, in the Software Carpentry lesson:

> "If you forget to include `data/`, or if you include it but your copy of the file is somewhere else, you will get a runtime error that ends with a line like this:
> `FileNotFoundError: [Errno 2] No such file or directory: 'data/gapminder_gdp_oceania.csv'`"
— https://swcarpentry.github.io/python-novice-gapminder/07-reading-tabular.html

**What the notebook's cwd actually is:** sources are not fully consistent, and I flag that disagreement rather than picking one silently. One secondary source states plainly: "In a Jupyter notebook, the working directory is the directory where the notebook file is located." Another, more careful secondary source disagrees: "`os.getcwd()` returns the current working directory where the Python process is running, which is not necessarily the same as the notebook file's location... the current process is the Jupyter Notebook server, and the CWD is the directory where the Jupyter Notebook [server] is located" — i.e., it can be wherever the server was launched from, not wherever you clicked to open a particular notebook, especially once you've navigated into a subfolder in the file browser. Both quotes are from practitioner blog posts (Saturn Cloud style sources found via search), not from Jupyter's own docs — I did not find an authoritative Jupyter-project statement pinning this down exactly. **Safest true statement for the notebook:** cwd is whatever `import os; os.getcwd()` says it is, checked in the running kernel — don't assume, check.

### `NameError: name 'df' is not defined`

Locally reproduced exact text:
```
NameError: name 'df' is not defined
```

**Cause:** running cells out of order, or restarting the kernel and then running only *some* cells, so a name used later was never actually assigned in the current kernel session — even though it appears earlier on the page. Secondary/pedagogical framing (not official Python docs, which only define the message itself): "NameErrors occur when a code cell refers to a name that has not yet been defined, which usually happens when a student forgets to run a cell, runs cells out of order, or restarts work on another day." — Berkeley DataHub curriculum guide, https://curriculum-guide.datahub.berkeley.edu/support/troubleshooting/python (also mirrored at https://ds-modules.github.io/curriculum-guide/technology/jupyter/python-errors.html)

### The "hidden state" problem

Canonical reference: **Joel Grus, "I Don't Like Notebooks," JupyterCon 2018** (New York, presented August 21, 2018).

- Talk video: https://www.youtube.com/watch?v=7jiPeIFXb6U
- Conference/talk record page: https://pyvideo.org/jupytercon-2018/i-dont-like-notebooks-joel-grus-allen-institute-for-artificial-intelligence.html
- Slides: https://docs.google.com/presentation/d/1n2RlMdmv1p25Xy5thJUhkKGvjtV-dkAIsUXP-AL4ffI/edit

I have not watched the talk or read the slides directly this session (video/slide content is outside what I can fetch as text); the argument below is reconstructed from multiple independent secondary descriptions of the talk found via search, which agree with each other closely: notebooks let you execute cells in any order and delete a cell after running it, but the *kernel* keeps whatever that cell defined in memory regardless. The notebook you're looking at (the code on the page) can therefore diverge from the true state of the running kernel — a variable can exist and work perfectly, with no cell on the page that would produce it if run top-to-bottom. This is exactly the failure mode that "Restart and Run All" (§1) exists to catch.

---

## 3. pandas first contact (from pandas.pydata.org)

All quotes below are the literal one-line docstring summaries fetched directly from the current stable pandas docs.

| Function/attribute | Official one-line description | Source URL |
|---|---|---|
| `pd.read_csv` | "Read a comma-separated values (csv) file into DataFrame." | https://pandas.pydata.org/docs/reference/api/pandas.read_csv.html |
| `.shape` | "Return a tuple representing the dimensionality of the DataFrame." (docs add: "Unlike the len() method, which only returns the number of rows, shape provides both row and column counts...") | https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.shape.html |
| `.columns` | "The column labels of the DataFrame." | https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.columns.html |
| `.head()` | "Return the first n rows." (docs add: "It is useful for quickly checking if your object has the right type of data in it.") | https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.head.html |
| `.median()` | "Return the median of the values over the requested axis." | https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.median.html |
| `.value_counts()` | "Return a Series containing the frequency of each distinct row in the DataFrame." | https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.value_counts.html |
| `.duplicated()` | "Return boolean Series denoting duplicate rows." | https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.duplicated.html |

### What a DataFrame IS, in pandas's own words

> "Two-dimensional, size-mutable, potentially heterogeneous tabular data. Data structure also contains labeled axes (rows and columns). Arithmetic operations align on both row and column labels. Can be thought of as a dict-like container for Series objects. The primary pandas data structure."
— https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html

### The two most common beginner confusions

1. **`.head()` is a preview, not a filter.** It returns the first `n` rows (default 5) as a *new* view for you to look at; it does not delete, hide, sort, or otherwise change the underlying DataFrame. Confirmed by the docs' own framing: "useful for quickly checking if your object has the right type of data in it" — i.e., it's explicitly a look-see tool, not a data-modification tool.
2. **`.shape` returns `(rows, columns)`, in that order** — not columns-then-rows. Confirmed by the worked examples in the docs themselves: a 2-row, 2-column frame gives `(2, 2)`; a 2-row, 3-column frame gives `(2, 3)` (https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.shape.html).

---

## 4. matplotlib first bar chart (from matplotlib.org)

### `fig, ax = plt.subplots()` vs. `plt.bar()` — matplotlib's own guidance

Source: *Matplotlib Application Interfaces (APIs)*, https://matplotlib.org/stable/users/explain/figure/api_interfaces.html (verified against the current "stable" doc build; content matches the pinned 3.6.2 build I also checked, so this guidance has been stable across versions).

> "Matplotlib has two major application interfaces, or styles of using the library: An explicit 'Axes' interface that uses methods on a Figure or Axes object to create other Artists, and build a visualization step by step. This has also been called an 'object-oriented' interface. An implicit 'pyplot' interface that keeps track of the last Figure and Axes created, and adds Artists to the object it thinks the user wants."
>
> "We call this an 'explicit' interface because each object is explicitly referenced, and used to make the next object. Keeping references to the objects is very flexible, and allows us to customize the objects after they are created, but before they are displayed."
>
> On the pyplot/implicit style: "This can be convenient, particularly when doing interactive work or simple scripts."
>
> Closing recommendation (§"Summary"): "Overall, it is useful to understand the explicit 'Axes' interface since it is the most flexible and underlies the other interfaces... While the explicit interface can be a bit more verbose to setup, complicated plots will often end up simpler than trying to use the implicit 'pyplot' interface."

This is matplotlib's own basis for teaching `fig, ax = plt.subplots()` (explicit/OO) rather than bare `plt.bar()` (implicit/pyplot): the OO form is what the library recommends once you're writing real code rather than typing one-off exploratory commands at a prompt.

### API doc URLs for the specific calls this notebook will use

| Call | Official one-line description | Source URL |
|---|---|---|
| `ax.bar(...)` | "Make a bar plot." | https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.bar.html |
| `ax.set_title(...)` | "Set a title for the Axes." | https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.set_title.html |
| `ax.set_xlabel(...)` | "Set the label for the x-axis." | https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.set_xlabel.html |
| `ax.bar_label(...)` | "Label a bar plot." (docs add: "Adds labels to bars in the given BarContainer.") | https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.bar_label.html |
| `fig.savefig(...)` | "Save the current figure as an image or vector graphic to a file." | https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.savefig.html |

Note on fetch mechanics: `matplotlib.org` returned HTTP 403 to the automated WebFetch tool (likely bot-protection) but returned HTTP 200 to a plain `curl` request with a standard browser User-Agent, from which all matplotlib quotes above were extracted and verified.

---

## 5. Teaching quality: three existing "first notebook" tutorials, evaluated critically

### A. Software Carpentry — *Plotting and Programming in Python* (`python-novice-gapminder`)

- Overview: https://swcarpentry.github.io/python-novice-gapminder/
- Episode 1: https://swcarpentry.github.io/python-novice-gapminder/01-run-quit.html
- Episode 7 (first pandas contact): https://swcarpentry.github.io/python-novice-gapminder/07-reading-tabular.html
- **Dataset:** Gapminder GDP-per-capita by country/region/year (e.g. `gapminder_gdp_oceania.csv`), distributed as a downloadable `python-novice-gapminder-data.zip` learners must fetch before class.
- **First ~20 minutes, as sequenced:** Episode 1 ("Running and Quitting") requires installing the full Anaconda distribution, then opening a Terminal (macOS) or Anaconda Prompt (Windows) and typing `jupyter lab` to start the server — before the learner ever sees a notebook. It then tours the JupyterLab menu bar (defining "kernel" inline as a callout box), has the learner create a plain-text `.py` file *and* a `.ipynb` notebook side by side to contrast them, then teaches command/edit mode via an immediate hands-on "Challenge" (switch modes, create a cell, delete a cell, undo). Data/pandas doesn't appear until episode 7, well past the 20-minute mark.
- **One thing to borrow:** the mode-switching lesson is not just explained, it's rehearsed on the spot — "In the Jupyter notebook page are you currently in Command or Edit mode? Switch between the modes. Use the shortcuts to generate a new cell. Use the shortcuts to delete a cell. Use the shortcuts to undo the last cell operation you performed." This converts a passive-reading concept into a 30-second physical habit before moving on.
- **One thing to avoid:** for *this* audience specifically, episode 1 assumes and requires a terminal (`jupyter lab` command) and a multi-hundred-MB Anaconda install before "hello world." Our learner has "never opened a terminal" — this lesson's very first move is exactly the thing we cannot do. It also delays any error message or "gotcha" (the `FileNotFoundError` example) until episode 7 — far outside a 30-minute session.

### B. Data Carpentry — *Data Analysis and Visualization in Python for Ecologists* (`python-ecology-lesson`)

- Overview: https://datacarpentry.github.io/python-ecology-lesson/
- Jupyter-mechanics episode: https://datacarpentry.github.io/python-ecology-lesson/jupyter_notebooks.html
- First-data episode: https://datacarpentry.github.io/python-ecology-lesson/02-starting-with-data.html
- **Dataset:** `surveys.csv` from the Portal Teaching data — ~35,549 records of small-animal captures at a long-term ecological research site (Ernst et al., Chihuahuan Desert, Portal, Arizona), columns for record ID, date fields, plot ID, species ID, sex, hindfoot length, and weight.
- **Sequencing:** the Jupyter-mechanics episode explains the server/browser split directly — "The Jupyter Notebook server runs locally on your machine only and does not use an internet connection" and "The Jupyter Notebook server does the work and calculations, and the web browser renders the notebook" — then Code vs. Markdown cells, Shift+Return, the `.ipynb`-as-JSON fact, and command/edit mode. The following episode loads `surveys.csv` via `pd.read_csv`, prints the full output, assigns to a variable, then walks `.head()` → `type()` → `.dtypes` → `.shape` → `.columns`, in that order.
- **One thing to borrow:** the DataFrame is introduced with an analogy the learner already owns, rather than jargon: "A DataFrame is a 2-dimensional data structure that can store data of different types (including strings, numbers, categories and more) in columns. It is similar to a spreadsheet or an SQL table or the `data.frame` in R." Grounding a new abstraction in "it's a spreadsheet" is exactly the kind of zero-theory bridge this notebook needs.
- **One thing to avoid:** per this lesson's own "Overview of Jupyter Notebooks" episode, the word **kernel is never introduced at all** — it teaches Shift+Enter, command/edit mode, and the file format, but skips the one concept (a separate running process holding your variables) that explains *why* Restart exists and *why* ModuleNotFoundError happens. A learner can finish this episode fluent in the UI and still have no model for why their code "remembers" things, which is precisely the gap this notebook must not leave.

### C. Real Python — *Jupyter Notebook: An Introduction*

- URL: https://realpython.com/jupyter-notebook-introduction/
- **Sourcing note:** this page returned HTTP 403 to both the WebFetch tool and a direct `curl` request (site-level bot protection), so I could not fetch it live. I confirmed it is a real, current, non-404 page via the Wayback Machine's most recent capture, http://web.archive.org/web/20260605155108/https://realpython.com/jupyter-notebook-introduction/, and all quotes below come from that mirrored capture (fetched successfully).
- **Dataset used:** none. The entire tutorial's "payload" is one line: `print('Hello Jupyter!')`.
- **Sequencing:** Install (pip or Anaconda) → start `jupyter notebook` from a terminal → create and rename a notebook → run one `print` cell → tour every menu in the UI (File, Edit, View, Insert, Cell, Kernel, Widgets, Help) → start a terminal-in-the-browser → Markdown/headers/lists/code blocks → exporting via `nbconvert` → notebook extensions.
- **One thing to borrow:** it explains the execution-count brackets at the exact moment the learner would first notice them and be confused, in one clean sentence: "When you run a cell, you will notice that there are some square braces next to the word In... The square braces will auto fill with a number that indicates the order that you ran the cells." That's the right concept, at the right moment, in the right amount of detail.
- **One thing to avoid:** there is no data, no plot, no error message, and no mention anywhere of hidden state, execution order problems, or Restart-and-Run-All — the single biggest trap for a beginner. Instead it spends substantial space on `nbconvert`/exporting formats and notebook extensions, which are advanced, rarely-needed-on-day-one topics. For a 30-minute zero-theory *success experience*, this is mechanics without a payoff: the learner finishes knowing every menu item and nothing about why any of it matters.

---

## 6. Beginner misconceptions about notebooks (general)

1. **"Cells run in the order they appear on the page."** Correction: cells run in whatever order *you* execute them; the number in `In [n]` records that order, not position on the page (§1, §2).
2. **"Deleting a cell undoes what it did."** Correction: whatever a cell defined stays in the kernel's memory until the kernel is restarted — even after that cell is edited or deleted (the "hidden state" problem, §2).
3. **"If it ran for me once, top to bottom, it will run for anyone."** Correction: only Kernel > Restart and Run All proves that; anything else can be true purely because of leftover state from cells run out of order (§1).
4. **"The notebook remembers my variables when I reopen it."** Correction: the `.ipynb` file stores your code and the *last-seen outputs* as JSON text (per the nbformat spec, §1) — not live Python objects. Reopening a saved notebook requires re-running cells to repopulate the kernel's memory.
5. **"`pip install pandas` in a terminal means pandas is available in my notebook."** Correction: the notebook talks to whichever kernel (specific Python environment) it is attached to, which can be a different Python than the one your terminal's `pip` targeted — producing `ModuleNotFoundError` despite an apparently successful install (§2).
6. **"`.head()` shows the whole dataset, just abbreviated."** Correction: `.head()` returns only the first `n` rows (default 5) and does not filter, sort, or modify the underlying data at all (§3).
7. **"`.shape` gives (columns, rows)."** Correction: pandas returns `(rows, columns)`, confirmed by the docs' own worked examples (§3).
8. **"A notebook is basically a prettier Python script."** Correction: a script executes top-to-bottom exactly once per run with no state carried between runs; a notebook's unit of execution is the individual cell, with kernel-resident state persisting across cells in whatever order they are run — a fundamentally different execution model, and the root cause of every failure mode in §2.

---

## 7. Explanatory images for the kernel/cell model

I looked for existing diagrams rather than only proposing to redraw. Findings:

- **`notebook_components.png`** — direct image URL: https://docs.jupyter.org/en/latest/_images/notebook_components.png (HTTP 200, confirmed a real PNG, 13,749 bytes) — lives on https://docs.jupyter.org/en/latest/projects/architecture/content-architecture.html
- **`ipy_kernel_and_terminal.png`** — direct image URL: https://docs.jupyter.org/en/latest/_images/ipy_kernel_and_terminal.png (HTTP 200, confirmed a real PNG, 19,638 bytes) — same page

**Licence:** the docs page itself shows only a generic Sphinx footer, "Copyright 2015, Jupyter Team, https://jupyter.org." — no explicit licence name or per-image licence statement is shown on the page. The page is built from the `jupyter/jupyter` GitHub repository, whose top-level `LICENSE` file is **BSD 3-Clause** (copyright Project Jupyter Contributors): https://github.com/jupyter/jupyter/blob/master/LICENSE. **This is an inference, not a directly-observed per-image statement** — I'm reading the repo-wide LICENSE file as covering the repo's image assets in the absence of any separate media licence, which is standard practice for that repo type but was not spelled out asset-by-asset anywhere I found. If BSD 3-Clause does hold, reuse (with attribution, no false endorsement claim) is permitted.

**Recommendation: redraw ourselves.** Both diagrams are simple schematics (boxes and arrows for browser/server/kernel, or terminal-vs-kernel), well within reach of a few `matplotlib` `Rectangle`/`FancyArrow`/`annotate` calls. Redrawing sidesteps the licence-inference gap above entirely, guarantees visual consistency with the rest of the notebook's own matplotlib figure later in the lesson, and lets the diagram be trimmed to only the two or three boxes this specific notebook needs (browser, kernel, "your variables live here") rather than the fuller architecture Jupyter's own diagram documents (which also covers nbconvert and multi-kernel scenarios this notebook doesn't touch).

---

## Facts this notebook may assert

Each numbered claim below is licensed by a specific source cited above; do not extend past what's written here without going back to a primary source.

1. A kernel is a separate running process that executes your code and holds your variables in memory (docs.jupyter.org kernels page; jupyter-notebook.readthedocs.io Running Code page — §1).
2. `In [ ]` means the cell has not been run in this kernel session (execution_count is `null` in the underlying file format — nbformat spec, §1).
3. `In [3]` means this cell was the 3rd cell run in the current kernel session — not that it is the 3rd cell on the page (Real Python + jupyter-notebook.readthedocs.io worked examples, §1).
4. `In [*]` means the kernel is currently busy executing that cell (secondary sources only — §1 caveat).
5. Jupyter has two input modes, edit (green border, typing) and command (grey border with blue margin, shortcuts) — jupyter-notebook.readthedocs.io Notebook Basics, §1.
6. Enter opens edit mode; Esc opens command mode — same source, §1.
7. Shift+Enter runs the current cell — jupyter-notebook.readthedocs.io Running Code, §1.
8. In command mode: `a`/`b` create cells above/below, `dd` deletes the selected cell, `z` undoes the last cell operation, `m`/`y` toggle Markdown/Code, `00` restarts the kernel — jupyter-notebook.readthedocs.io Notebook Basics (exact key list), cross-checked shorthand via secondary cheat-sheet sources, §1.
9. Restarting the kernel clears all of its memory/state — jupyter-notebook.readthedocs.io Running Code, §1.
10. "Restart and Run All" (or "Restart Kernel and Run All Cells") is the only way to confirm a notebook truly runs top to bottom, because it forces displayed order and execution order to match — synthesized from §1/§2 sourcing.
11. `ModuleNotFoundError: No module named 'pandas'` happens when the kernel's Python environment is not the one pandas was installed into — locally reproduced exact text; mechanism per Saturn Cloud, §2.
12. `import sys; sys.executable` reveals which Python the running kernel actually is — locally verified this session, §2.
13. `FileNotFoundError: [Errno 2] No such file or directory: '...'` happens when a relative path doesn't match the notebook's actual working directory — locally reproduced text, independently matched by Software Carpentry's own lesson text, §2.
14. The notebook's working directory should be checked with `os.getcwd()`, not assumed — §2 (sources disagree on the default rule, so "check, don't assume" is the only claim that's safe to assert).
15. `NameError: name 'df' is not defined` typically means a cell was skipped or run out of order — locally reproduced text; cause per Berkeley DataHub curriculum guide, §2.
16. Deleting or editing a cell after running it does not remove its effect from the kernel's memory — the "hidden state" problem, canonical reference Joel Grus's "I Don't Like Notebooks" (JupyterCon 2018) — §2.
17. `pd.read_csv(...)` reads a CSV file into a DataFrame — pandas docs, §3.
18. A DataFrame is pandas's own description: two-dimensional, size-mutable, potentially heterogeneous tabular data with labeled row and column axes — pandas docs, §3.
19. `.shape` returns `(rows, columns)`, in that order — pandas docs worked examples, §3.
20. `.columns` gives the column labels of the DataFrame — pandas docs, §3.
21. `.head()` returns the first n rows (default 5) without modifying the underlying data — it is a preview, not a filter — pandas docs, §3.
22. `.median()` returns the median of the values over the requested axis — pandas docs, §3.
23. `.value_counts()` returns the frequency of each distinct row/value — pandas docs, §3.
24. `.duplicated()` returns a boolean Series flagging duplicate rows — pandas docs, §3.
25. Matplotlib itself recommends the explicit `fig, ax = plt.subplots()` (object-oriented) interface over the implicit `plt.bar()`-style pyplot interface for anything beyond quick interactive one-liners — matplotlib.org Application Interfaces page, §4.
26. `ax.bar(...)` makes a bar plot; `ax.set_title(...)` sets the Axes title; `ax.set_xlabel(...)` sets the x-axis label; `ax.bar_label(...)` labels the bars; `fig.savefig(...)` saves the figure to a file — matplotlib docs, §4.

---

## Source list (all URLs, deduplicated)

- https://docs.jupyter.org/en/stable/projects/kernels.html
- https://jupyter-notebook.readthedocs.io/en/stable/examples/Notebook/Notebook%20Basics.html
- https://jupyter-notebook.readthedocs.io/en/stable/examples/Notebook/Running%20Code.html
- https://nbformat.readthedocs.io/en/latest/format_description.html
- https://swcarpentry.github.io/python-novice-gapminder/
- https://swcarpentry.github.io/python-novice-gapminder/01-run-quit.html
- https://swcarpentry.github.io/python-novice-gapminder/07-reading-tabular.html
- https://datacarpentry.github.io/python-ecology-lesson/
- https://datacarpentry.github.io/python-ecology-lesson/jupyter_notebooks.html
- https://datacarpentry.github.io/python-ecology-lesson/02-starting-with-data.html
- https://realpython.com/jupyter-notebook-introduction/ (fetched via Wayback mirror; live URL 403s to automated fetchers, not a 404 — see §5C)
- http://web.archive.org/web/20260605155108/https://realpython.com/jupyter-notebook-introduction/
- https://www.youtube.com/watch?v=7jiPeIFXb6U
- https://pyvideo.org/jupytercon-2018/i-dont-like-notebooks-joel-grus-allen-institute-for-artificial-intelligence.html
- https://docs.google.com/presentation/d/1n2RlMdmv1p25Xy5thJUhkKGvjtV-dkAIsUXP-AL4ffI/edit
- https://saturncloud.io/blog/jupyter-notebook-no-module-named-pandas/
- https://curriculum-guide.datahub.berkeley.edu/support/troubleshooting/python
- https://ds-modules.github.io/curriculum-guide/technology/jupyter/python-errors.html
- https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html
- https://pandas.pydata.org/docs/reference/api/pandas.read_csv.html
- https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.head.html
- https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.shape.html
- https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.columns.html
- https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.median.html
- https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.value_counts.html
- https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.duplicated.html
- https://matplotlib.org/stable/users/explain/figure/api_interfaces.html
- https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.bar.html
- https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.set_title.html
- https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.set_xlabel.html
- https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.bar_label.html
- https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.savefig.html
- https://docs.jupyter.org/en/latest/projects/architecture/content-architecture.html
- https://docs.jupyter.org/en/latest/_images/notebook_components.png
- https://docs.jupyter.org/en/latest/_images/ipy_kernel_and_terminal.png
- https://github.com/jupyter/jupyter/blob/master/LICENSE

**404 check:** none of the URLs above returned 404. The only non-200 result was `realpython.com` returning 403 to automated fetchers (bot protection), noted explicitly wherever that URL is used.
