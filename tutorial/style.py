"""Shared plotting style for the MSR tutorial series.

Import this at the top of every notebook so all figures look like they came
from the same paper:

    from tutorial.style import OSS4SG, OSS, apply_style
    apply_style()
"""

import matplotlib as mpl
import matplotlib.pyplot as plt

OSS4SG = "#059669"
OSS = "#6366F1"

CORE = "#0F766E"
CASUAL = "#94A3B8"

GRID = "#E2E8F0"
INK = "#1E293B"
MUTED = "#64748B"

# Ordered to match Table 4 of the paper.
CLUSTER_COLORS = {
    "Low Core Activity": "#94A3B8",
    "Increasing Core Activity": "#38BDF8",
    "High Constant Core": "#059669",
    "Declining Core Activity": "#EF4444",
}

# Quadrant names come from Ferreira et al.'s model as the paper adopts it.
QUADRANT_COLORS = {
    "Stable": "#059669",
    "Attractive": "#38BDF8",
    "Unstable": "#EF4444",
    "Unattractive": "#F59E0B",
}

GROUP_COLORS = {"oss4sg": OSS4SG, "oss": OSS, "OSS4SG": OSS4SG, "OSS": OSS}

GROUP_LABELS = {"oss4sg": "OSS4SG", "oss": "Conventional OSS"}


def apply_style():
    """Set matplotlib defaults for the whole series.

    Call once per notebook, right after the imports.
    """
    mpl.rcParams.update(
        {
            "figure.figsize": (8, 4.5),
            "figure.dpi": 110,
            "savefig.dpi": 150,
            "savefig.bbox": "tight",
            "font.size": 11,
            "axes.titlesize": 13,
            "axes.titleweight": "semibold",
            "axes.labelsize": 11,
            "axes.edgecolor": MUTED,
            "axes.labelcolor": INK,
            "axes.titlecolor": INK,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": True,
            "axes.axisbelow": True,
            "grid.color": GRID,
            "grid.linewidth": 0.8,
            "xtick.labelsize": 10,
            "ytick.labelsize": 10,
            "xtick.color": MUTED,
            "ytick.color": MUTED,
            "legend.frameon": False,
            "legend.fontsize": 10,
            "lines.linewidth": 2.0,
            "text.color": INK,
        }
    )


def group_color(name):
    """Colour for a group label, tolerant of the casing used across the CSVs."""
    return GROUP_COLORS.get(str(name), MUTED)


def group_label(name):
    """Display name for a group code such as 'oss4sg'."""
    return GROUP_LABELS.get(str(name).lower(), str(name))


def label_bars(ax, fmt="{:.0f}", padding=3):
    """Write the value on top of every bar.

    Small bars are unreadable without this, and the paper's figures label them.
    """
    for container in ax.containers:
        ax.bar_label(container, fmt=lambda v: fmt.format(v), padding=padding, fontsize=9)


def finish(ax, title=None, xlabel=None, ylabel=None, legend=False):
    """Apply the titling rules the series uses everywhere.

    Every figure gets a title and both axis labels. Titles live on the axes,
    never inside the plot area.
    """
    if title:
        ax.set_title(title, loc="left", pad=12)
    if xlabel:
        ax.set_xlabel(xlabel)
    if ylabel:
        ax.set_ylabel(ylabel)
    if legend:
        ax.legend(loc="best")
    return ax


def savefig(fig, path):
    """Save a figure and report where it went, so the learner can find it."""
    from pathlib import Path

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path)
    print(f"saved {path}")
    return path
