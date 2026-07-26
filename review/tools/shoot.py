"""Render an executed notebook's HTML to full-page PNGs for visual review.

Build tooling for this series, not learner-facing material.

A single full-page shot of a long notebook is unreadably tall, so this slices
the page into overlapping viewport-height tiles and writes one PNG per tile.

Usage: python review/tools/shoot.py review/html/00-hello-jupyter.html review/screenshots/00
"""

import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

WIDTH = 1280
TILE = 1600
OVERLAP = 80


def shoot(html_path, out_dir):
    html_path = Path(html_path).resolve()
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob("*.png"):
        # AppleDouble ._ files on the exFAT volume can disappear between glob
        # and unlink, so a missing file here is expected rather than an error.
        old.unlink(missing_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": WIDTH, "height": TILE})
        page.goto(html_path.as_uri())
        page.wait_for_timeout(1200)

        height = page.evaluate("document.documentElement.scrollHeight")
        written = []
        y = 0
        i = 1
        while y < height:
            box_h = min(TILE, height - y)
            path = out_dir / f"{i:02d}.png"
            # full_page is required: without it a clip below the fold renders blank.
            page.screenshot(path=str(path), full_page=True,
                            clip={"x": 0, "y": y, "width": WIDTH, "height": box_h})
            written.append(path)
            y += TILE - OVERLAP
            i += 1
            if i > 40:
                break
        browser.close()

    print(f"page height {height}px, wrote {len(written)} tiles plus full.png to {out_dir}")
    return written


if __name__ == "__main__":
    shoot(sys.argv[1], sys.argv[2])
