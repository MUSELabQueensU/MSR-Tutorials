# Writer brief — binding for every notebook draft

Read this in full before writing a line. It is the style contract from
`GOAL.md` section 6, plus the sizing rules from section 7, plus what this
series has learned.

## Output format

A plain text file. Cells separated by a line that is EXACTLY `#%% md` or
`#%% code`. Nothing before the first separator.

```
#%% md
# Heading

Prose.

#%% code
import pandas as pd
```

A build script converts this to `.ipynb`. Do not write JSON.

## Sizing, hard limits

| Dimension | Limit |
|---|---|
| Cells | 30 to 60 |
| Markdown share of cells | 40 to 50 percent |
| Lines per code cell | 5 to 15 typical, 30 absolute ceiling |
| New concepts | 3 to 5 |
| Restart-and-run-all wall time | under 5 minutes |
| Self-checking exercises | at least 3 |
| Predict-before-run prompts | at least 2, using the word "predict" |

## Banned, checked mechanically

- **Banner comments in code.** No `# ===== SETUP =====`, no
  `# ----- Load Data -----`, no `####`, no decorative comment block of any
  kind. This is the most-hated tell in the series.
- **Em dashes.** Zero. Commas, periods, parentheses instead.
- **Comments that narrate the obvious.** No `# import pandas`, no
  `# loop over the projects`. A comment appears only where a human would
  genuinely leave one: a real why, a warning, a unit. The prose cells carry
  the teaching, not the comments.
- **This vocabulary in prose:** delve, dive in, explore, leverage, robust,
  seamless, comprehensive, crucial, essential, additionally, furthermore,
  moreover, in summary, in conclusion, let's, simply, just, easy, easily,
  straightforward, powerful.
- **Openers:** "In this notebook we will", "Now that we have", "Have you ever
  wondered". No recap cells that restate what was already covered.
- Emoji. Rule-of-three adjective lists. Bullet lists where flowing prose
  belongs. Bold-word-colon-explanation bullet patterns.

## Required

- Markdown before every code cell, saying what is about to happen and why.
- Markdown after any surprising output, interpreting it.
- Stated expected output before result cells: a shape, a first row, a number.
- Exercises end in an assertion whose failure message TEACHES. Use `check`,
  `close_to`, `shape_is`, `has_columns` from `tutorial/checks.py`, or a bare
  `assert` with a full message. Solutions in
  `<details><summary>Solution</summary>` blocks.
- Error-recovery boxes with the LITERAL error text the learner will see.
- A `## References` section at the end, numbered, IEEE style, contiguous
  numbering, every in-text `[N]` matching an entry.
- Figures from `tutorial/style.py`: call `apply_style()`, use the `OSS4SG` and
  `OSS` colours, title and both axis labels on every figure, zero-based axes,
  values labelled on bars.

## Register

Academic and rigorous, but warm. The best-written methods section you ever
read, turned into a class. Not chatty, not bureaucratic, no fluff.

Second person for actions the learner takes ("you will load"). "We" only for
the lab's published choices ("we exclude projects younger than one year").

Vary sentence and paragraph length deliberately. Single-sentence paragraphs
are welcome. Specific numbers beat adjectives everywhere: write "this cell
takes about four seconds", never "this may take a while".

Every concept gets at least one concrete example.

## Truth rules, absolute

- **Never write a number you have not computed yourself this session.** Run
  `~/.venvs/msr-tutorials/bin/python` against the actual file and read the
  output. Do not copy a number from a spec without checking it.
- Every factual claim must trace to the notebook's research pack in
  `research/`, or to `paper.txt`, or to a value you computed.
- When the data disagrees with the paper, show both and name the gap. Never
  adjust a computation to make a published number appear.
- If a value does not exist, write `[author: ...]` rather than inventing one.

## Paths

Notebooks live in `notebooks/`, so they need `sys.path.insert(0, '..')` and
read `../data/sample/...`, write `../data/derived/...` and
`../figures/...`. No absolute paths, ever. Nothing under `/Users/`.

## Security

No token in any cell. Use `get_token()` from `tutorial/github_api.py`. Never
write a string starting `ghp_` or `github_pat_`.

## Before you finish

Read your own file back and check it against every rule above. Report the
cell count, the markdown percentage, the em-dash count, and confirm zero
banned words.
