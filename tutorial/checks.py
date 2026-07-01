"""Small helpers for the self-checking exercises.

Every exercise in the series ends in an assertion. When one fails it should say
what went wrong and where to look, not just "AssertionError".
"""

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SAMPLE = REPO_ROOT / "data" / "sample"
DERIVED = REPO_ROOT / "data" / "derived"
FIGURES = REPO_ROOT / "figures"


def check(condition, message):
    """Assert with a message that teaches rather than accuses."""
    if not condition:
        raise AssertionError(message)
    print("passed")


def close_to(actual, expected, tol, message):
    """Assert a number lands within tol of expected, and show both when it does not."""
    if abs(actual - expected) > tol:
        raise AssertionError(f"{message}\n  you produced {actual}, expected {expected} plus or minus {tol}")
    print(f"passed: {actual} matches {expected} within {tol}")


def shape_is(df, rows, cols, message):
    """Assert a DataFrame's shape, naming both dimensions when it is wrong."""
    if df.shape != (rows, cols):
        raise AssertionError(f"{message}\n  your table is {df.shape[0]} rows by {df.shape[1]} columns, expected {rows} by {cols}")
    print(f"passed: {rows} rows by {cols} columns")


def has_columns(df, columns, message):
    """Assert every named column exists, listing the ones that do not."""
    missing = [c for c in columns if c not in df.columns]
    if missing:
        raise AssertionError(f"{message}\n  missing column(s): {missing}\n  you have: {list(df.columns)}")
    print(f"passed: all {len(columns)} columns present")


def paper_says(name, value, unit=""):
    """Print a published value beside the one just computed.

    Every notebook has to put its own number next to the paper's. This keeps
    the formatting identical everywhere it happens.
    """
    suffix = f" {unit}" if unit else ""
    print(f"paper reports {name}: {value}{suffix}")


def compare_to_paper(label, computed, published, tol=0.0, unit=""):
    """Show computed vs published side by side and say whether they agree."""
    agrees = abs(computed - published) <= tol
    verdict = "matches" if agrees else "DIFFERS"
    suffix = f" {unit}" if unit else ""
    print(f"{label:<38} you: {computed}{suffix:<6}  paper: {published}{suffix:<6}  {verdict}")
    return agrees


def ensure_dirs():
    """Create the output folders a notebook writes into."""
    DERIVED.mkdir(parents=True, exist_ok=True)
    FIGURES.mkdir(parents=True, exist_ok=True)
    return DERIVED, FIGURES
