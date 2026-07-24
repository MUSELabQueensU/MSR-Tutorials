"""Check every notebook in the series against the definition of done.

Build tooling for this series, not learner-facing material.

    python review/tools/verify_all.py

Reports one row per notebook and exits non-zero if anything fails.
"""

import json
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
NOTEBOOKS = REPO_ROOT / "notebooks"

sys.path.insert(0, str(REPO_ROOT / "review" / "tools"))
from build_nb import lint  # noqa: E402

SECRETS = ["ghp_", "github_pat_", "/Users/mohamadashraf", "/Volumes/T7"]


def check_notebook(path):
    """Return (row, failures) for one notebook."""
    nb = json.loads(path.read_text())
    cells = nb["cells"]
    code = [c for c in cells if c["cell_type"] == "code"]
    md = [c for c in cells if c["cell_type"] == "markdown"]
    fails = []

    errors = [o for c in code for o in c.get("outputs", []) if o.get("output_type") == "error"]
    if errors:
        fails.append(f"{len(errors)} error output(s)")

    counts = [c.get("execution_count") for c in code]
    if any(c is None for c in counts):
        fails.append("some cells never executed")
    elif counts != sorted(counts):
        fails.append("execution counts out of order")

    for problem in lint(nb, str(path)):
        fails.append(problem)

    blob = json.dumps(nb)
    for secret in SECRETS:
        if secret in blob:
            fails.append(f"leaked string {secret!r}")

    if "## References" not in "".join("".join(c["source"]) for c in md):
        fails.append("no References section")

    n = len(cells)
    row = {
        "notebook": path.name,
        "cells": n,
        "md%": round(100 * len(md) / n) if n else 0,
        "max_code_lines": max((len([l for l in "".join(c["source"]).splitlines() if l.strip()])
                               for c in code), default=0),
        "figures": sum(1 for c in code for o in c.get("outputs", [])
                       if "image/png" in o.get("data", {})),
        "asserts": len(re.findall(r"\bassert\b|\b(?:check|close_to|shape_is|has_columns)\(", blob)),
    }
    return row, fails


def main():
    # The drive sprays AppleDouble ._ sidecars that glob picks up and json cannot read.
    paths = sorted(p for p in NOTEBOOKS.glob("*.ipynb") if not p.name.startswith(("._", "_t", "_test")))
    if not paths:
        print("no notebooks found")
        return 1

    print(f"{'notebook':<36}{'cells':>6}{'md%':>5}{'code':>6}{'figs':>6}{'chk':>5}  status")
    total_fails = 0
    for p in paths:
        row, fails = check_notebook(p)
        status = "ok" if not fails else "; ".join(fails)
        total_fails += len(fails)
        print(f"{row['notebook']:<36}{row['cells']:>6}{row['md%']:>5}"
              f"{row['max_code_lines']:>6}{row['figures']:>6}{row['asserts']:>5}  {status}")

    print(f"\n{len(paths)} notebooks, {total_fails} problem(s)")

    # A notebook older than the draft it was built from is a stale build. Two
    # reviews in this project were run against stale notebooks before anyone
    # noticed, so this is checked rather than remembered.
    drafts = REPO_ROOT / "drafts"
    stale = []
    for p in paths:
        d = drafts / f"{p.name[:2]}-draft.py"
        if d.exists() and d.stat().st_mtime > p.stat().st_mtime:
            stale.append(f"{p.name} is older than {d.name}")
    if stale:
        print("\nSTALE BUILDS, rebuild these before trusting any review:")
        for s in stale:
            print("  -", s)
        total_fails += len(stale)
    else:
        print("\nno stale builds: every notebook is newer than its draft")

    tracked = subprocess.run(["git", "ls-files"], cwd=REPO_ROOT,
                             capture_output=True, text=True).stdout.split()
    cached = [f for f in tracked if f.startswith("data/cache/")]
    print(f"tracked files: {len(tracked)}, of which cached API responses: {len(cached)}")
    if not cached:
        print("  FAIL: no cached responses are tracked, so the series cannot run offline")
        total_fails += 1

    return 1 if total_fails else 0


if __name__ == "__main__":
    sys.exit(main())
