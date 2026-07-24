"""Turn a plain-text cell script into a .ipynb, and lint it against the style contract.

Build tooling for this series, not learner-facing material.

Source format: one file per notebook, cells separated by a line that is exactly
`#%% md` or `#%% code`. Everything until the next separator is that cell's body.

    #%% md
    # A heading

    Some prose.

    #%% code
    import pandas as pd

Usage:
    python review/tools/build_nb.py source.py notebooks/00-hello-jupyter.ipynb
    python review/tools/build_nb.py --lint notebooks/00-hello-jupyter.ipynb
"""

import json
import re
import sys
from pathlib import Path

KERNEL = {
    "display_name": "MSR Tutorials (Python 3.13)",
    "language": "python",
    "name": "msr-tutorials",
}

BANNED_WORDS = [
    "delve", "dive in", "diving in", "leverage", "robust", "seamless",
    "comprehensive", "crucial", "essential", "additionally", "furthermore",
    "moreover", "in summary", "in conclusion", "let's", "simply",
    "straightforward", "powerful", "underscore", "realm", "testament",
    "intricate", "boasts", "paradigm", "it is worth noting", "notably",
]

# "explore", "just" and "easy" are checked separately: they have legitimate
# uses ("Explorer", "just under") that a bare substring match would flag.
BANNED_WORD_BOUNDARY = ["explore", "explores", "exploring", "just", "easy", "easily"]

BANNED_OPENERS = [
    "in this notebook we will", "in this notebook, we will", "now that we have",
    "have you ever wondered", "in this section we will", "by the end of this notebook",
]

BANNER_PATTERNS = [
    re.compile(r"#\s*={3,}"),
    re.compile(r"#\s*-{3,}"),
    re.compile(r"#{4,}"),
    re.compile(r"#\s*\*{3,}"),
]


def parse_source(text):
    """Split the cell-script text into (kind, body) pairs."""
    cells = []
    kind = None
    buf = []
    for line in text.splitlines():
        stripped = line.strip()
        if stripped in ("#%% md", "#%% markdown", "#%% code"):
            if kind is not None:
                cells.append((kind, "\n".join(buf).strip("\n")))
            kind = "markdown" if stripped != "#%% code" else "code"
            buf = []
            continue
        if kind is not None:
            buf.append(line)
    if kind is not None:
        cells.append((kind, "\n".join(buf).strip("\n")))
    return [(k, b) for k, b in cells if b.strip()]


def build(cells):
    """Assemble the notebook JSON structure."""
    out = []
    for kind, body in cells:
        lines = body.splitlines(keepends=True)
        cell = {"cell_type": kind, "metadata": {}, "source": lines}
        if kind == "code":
            cell["outputs"] = []
            cell["execution_count"] = None
        out.append(cell)
    return {
        "cells": out,
        "metadata": {
            "kernelspec": KERNEL,
            "language_info": {"name": "python", "version": "3.13.7"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }


def lint(nb, path=""):
    """Return a list of style-contract violations, each as one string."""
    problems = []
    cells = nb["cells"]
    md = [c for c in cells if c["cell_type"] == "markdown"]
    code = [c for c in cells if c["cell_type"] == "code"]

    n = len(cells)
    if not 30 <= n <= 60:
        problems.append(f"SIZING: {n} cells, contract says 30 to 60")
    if n:
        share = 100 * len(md) / n
        if not 40 <= share <= 50:
            problems.append(f"SIZING: markdown is {share:.0f}% of cells, contract says 40 to 50")

    md_words = sum(len("".join(c["source"]).split()) for c in md)
    code_words = sum(len("".join(c["source"]).split()) for c in code)
    if code_words and md_words / code_words < 1.8:
        problems.append(f"DENSITY: text:code word ratio is {md_words/code_words:.1f}:1, contract says near 3:1")

    all_text = "\n".join("".join(c["source"]) for c in cells)

    # Banned-word checks skip the references. A cited paper's real title is not
    # ours to edit, and several genuinely contain words on the list, for example
    # "Mann-Whitney test is not just a test of medians" and Benjamini and
    # Hochberg's "a Practical and Powerful Approach to Multiple Testing".
    # A references heading can sit partway through a cell, so cut from the
    # heading onward rather than skipping whole cells.
    prose_cells = []
    for c in md:
        body = "".join(c["source"])
        cut = re.search(r"^#+\s*references\b", body, re.I | re.M)
        prose_cells.append(body[: cut.start()] if cut else body)
    md_text = "\n".join(prose_cells).lower()

    em = all_text.count("—")
    if em > 1:
        problems.append(f"BANNED: {em} em-dashes, contract allows at most 1")

    if "\U0001F300" <= min(all_text, default="a") or any(ord(ch) > 0x1F000 for ch in all_text):
        problems.append("BANNED: emoji present")

    for w in BANNED_WORDS:
        if w in md_text:
            problems.append(f"BANNED WORD: '{w}'")
    for w in BANNED_WORD_BOUNDARY:
        if re.search(rf"\b{re.escape(w)}\b", md_text):
            problems.append(f"BANNED WORD: '{w}'")
    for o in BANNED_OPENERS:
        if o in md_text:
            problems.append(f"BANNED OPENER: '{o}'")

    for i, c in enumerate(code):
        src = "".join(c["source"])
        for pat in BANNER_PATTERNS:
            if pat.search(src):
                problems.append(f"BANNER COMMENT in code cell {i}: {pat.pattern}")
        lines = [ln for ln in src.splitlines() if ln.strip()]
        if len(lines) > 30:
            problems.append(f"SIZING: code cell {i} is {len(lines)} lines, hard ceiling is 30")

    # tutorial.checks helpers raise AssertionError with a teaching message, so
    # they count as self-checking exercises alongside a bare assert.
    n_assert = len(re.findall(r"\bassert\b|\b(?:check|close_to|shape_is|has_columns)\(", all_text))
    if n_assert < 3:
        problems.append(f"REQUIRED: {n_assert} assertions, contract wants at least 3 self-checking exercises")

    n_open = all_text.count("<details>")
    n_close = all_text.count("</details>")
    if n_open == 0:
        problems.append("REQUIRED: no <details><summary>Solution</summary> block")
    elif n_open != n_close:
        # An unclosed block swallows every cell after it into a collapsed
        # section, and the notebook still executes, so nothing else catches it.
        problems.append(f"BROKEN MARKUP: {n_open} <details> against {n_close} </details>")
    if "## References" not in all_text and "## references" not in all_text.lower():
        problems.append("REQUIRED: no References section")
    if "predict" not in md_text:
        problems.append("REQUIRED: no predict-before-run prompt found")

    n_predict = len(re.findall(r"predict", md_text))
    if 0 < n_predict < 2:
        problems.append(f"REQUIRED: only {n_predict} predict-before-run prompt, contract wants at least 2")

    for bad in ("ghp_", "github_pat_", "/Users/mohamadashraf"):
        if bad in all_text:
            problems.append(f"SECURITY: '{bad}' appears in {path}")

    return problems


def main():
    args = sys.argv[1:]
    if args and args[0] == "--lint":
        for p in args[1:]:
            nb = json.loads(Path(p).read_text())
            problems = lint(nb, p)
            print(f"\n{p}: {len(problems)} problem(s)")
            for x in problems:
                print("  -", x)
        return

    src, dest = Path(args[0]), Path(args[1])
    cells = parse_source(src.read_text())
    nb = build(cells)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(nb, indent=1))
    md = sum(1 for c in nb["cells"] if c["cell_type"] == "markdown")
    print(f"wrote {dest}: {len(nb['cells'])} cells ({md} markdown, {len(nb['cells'])-md} code)")
    problems = lint(nb, str(dest))
    print(f"lint: {len(problems)} problem(s)")
    for x in problems:
        print("  -", x)


if __name__ == "__main__":
    main()
