"""Collect repository metadata, commits, pull requests and issues for a list of repositories.

This is the one-click version of Module B. Give it `owner/name` strings and it
writes one JSON file per response under `data/cache/`, using the same filenames
`tutorial/github_api.py` reads, then hands back a summary table.

    python scripts/collect_github_data.py chaynHQ/little-window philc/vimium
    python scripts/collect_github_data.py --pages 3 --refresh oppia/oppia

With a token it fetches, waits half a second between calls, pauses when
`x-ratelimit-remaining` runs low, and sends the stored ETag so an unchanged
response comes back as a 304 that costs nothing against the hourly quota.
Without a token it reads what is already cached, says so once, and skips
anything it does not have. Collecting from cache is the normal way to run this
during the lessons.
"""

import argparse
import json
import sys
import time
from pathlib import Path

import pandas as pd
import requests

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tutorial.github_api import API_ROOT, CACHE_DIR, cache_path, get_token, headers

ETAG_FILE = CACHE_DIR / "_etags.json"

PACE_SECONDS = 0.5
RATE_LIMIT_FLOOR = 50
MAX_WAIT_SECONDS = 3600

COMMITS_PER_PAGE = 30
ITEMS_PER_PAGE = 50

PARTS = ("repository", "commits", "pulls", "issues")


def load_etags():
    """Read the URL-to-ETag map, or an empty one the first time this runs."""
    if not ETAG_FILE.exists():
        return {}
    try:
        return json.loads(ETAG_FILE.read_text())
    except json.JSONDecodeError:
        return {}


def save_etags(etags):
    """Write the URL-to-ETag map beside the cached responses it describes."""
    ETAG_FILE.parent.mkdir(parents=True, exist_ok=True)
    ETAG_FILE.write_text(json.dumps(etags, indent=1, sort_keys=True))


def respect_rate_limit(response, floor=RATE_LIMIT_FLOOR, max_wait=MAX_WAIT_SECONDS):
    """Sleep if this response says the quota is nearly gone. Returns seconds slept.

    Two signals matter. `retry-after` appears when a secondary limit has already
    been hit and GitHub is telling you exactly how long to stop for.
    `x-ratelimit-remaining` is the primary hourly budget, and waiting for its
    reset before it reaches zero is cheaper than being cut off mid-collection.
    """
    retry_after = response.headers.get("retry-after")
    if retry_after:
        wait = min(float(retry_after), max_wait)
        print(f"secondary rate limit hit, retry-after says {retry_after}s, sleeping {wait:.0f}s")
        time.sleep(wait)
        return wait

    remaining = response.headers.get("x-ratelimit-remaining")
    reset = response.headers.get("x-ratelimit-reset")
    if remaining is None or reset is None or int(remaining) > floor:
        return 0.0

    wait = min(max(int(reset) - time.time() + 1, 0), max_wait)
    print(f"{remaining} requests left on the hourly quota, sleeping {wait:.0f}s for the reset")
    time.sleep(wait)
    return wait


def fetch(path, token=None, params=None, refresh=False, pace=PACE_SECONDS):
    """GET one endpoint and return (payload, source).

    `source` is "cache" when the file on disk answered, "not-modified" when the
    server confirmed the cached copy is still current, "network" when a fresh
    body arrived, and "missing" when there is nothing cached and no token to go
    and get it with. A payload of None always comes back with "missing".
    """
    url = path if path.startswith("http") else f"{API_ROOT}{path}"
    cached = cache_path(url, params)
    have = cached.exists()

    if have and not refresh:
        return json.loads(cached.read_text()), "cache"

    if token is None:
        if have:
            return json.loads(cached.read_text()), "cache"
        return None, "missing"

    request_headers = headers(token)
    etags = load_etags()
    if have and etags.get(cached.name):
        request_headers["If-None-Match"] = etags[cached.name]

    response = requests.get(url, headers=request_headers, params=params, timeout=30)
    respect_rate_limit(response)

    if response.status_code == 304:
        time.sleep(pace)
        return json.loads(cached.read_text()), "not-modified"

    response.raise_for_status()
    payload = response.json()
    cached.parent.mkdir(parents=True, exist_ok=True)
    cached.write_text(json.dumps(payload, indent=1))

    if response.headers.get("ETag"):
        etags[cached.name] = response.headers["ETag"]
        save_etags(etags)

    time.sleep(pace)
    return payload, "network"


def _merge_sources(sources):
    """One word for where a multi-page listing came from."""
    unique = set(sources)
    if not unique:
        return "missing"
    if len(unique) == 1:
        return sources[0]
    return "mixed"


def _count(payload):
    """Number of records in a payload: a list has many, an object has one."""
    if payload is None:
        return 0
    if isinstance(payload, list):
        return len(payload)
    return 1


def collect_repository(repo, token=None, refresh=False, pages=1, pace=PACE_SECONDS):
    """Collect all four parts for one repository.

    Returns {part: (payload, source)}. The listing parts come back as flat lists
    with the pages already concatenated, so `len()` is the record count.

    A token of None means "go and look for one", the same as in `collect`. A
    cached response still wins over a fetch unless refresh is True, so this is
    safe to call offline whether or not a token turns up.
    """
    if token is None:
        token = get_token()
    parts = {}
    parts["repository"] = fetch(f"/repos/{repo}", token=token, refresh=refresh, pace=pace)

    listings = {
        "commits": (f"/repos/{repo}/commits", {"per_page": COMMITS_PER_PAGE}),
        "pulls": (f"/repos/{repo}/pulls", {"state": "all", "per_page": ITEMS_PER_PAGE}),
        "issues": (f"/repos/{repo}/issues", {"state": "all", "per_page": ITEMS_PER_PAGE}),
    }
    for part, (path, base) in listings.items():
        items, sources = [], []
        for page in range(1, pages + 1):
            batch, source = fetch(
                path, token=token, params=dict(base, page=page), refresh=refresh, pace=pace
            )
            sources.append(source)
            if batch is None:
                break
            items.extend(batch)
            if len(batch) < base["per_page"]:
                break
        parts[part] = (items, _merge_sources(sources))
    return parts


def collect(repos, token=None, refresh=False, pages=1, pace=PACE_SECONDS, quiet=False):
    """Collect every part for every repository and return a summary DataFrame.

    Columns are repo, part, items, source. One row per repository per part, so
    a two-repository run returns eight rows.
    """
    if token is None:
        token = get_token()
    if token is None and not quiet:
        print("No token found. Collecting from data/cache/ only, nothing new will be fetched.")

    rows = []
    for repo in repos:
        parts = collect_repository(repo, token=token, refresh=refresh, pages=pages, pace=pace)
        for part in PARTS:
            payload, source = parts[part]
            rows.append({"repo": repo, "part": part, "items": _count(payload), "source": source})
    return pd.DataFrame(rows, columns=["repo", "part", "items", "source"])


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("repos", nargs="+", help="repositories as owner/name")
    parser.add_argument("--pages", type=int, default=1, help="pages per listing endpoint")
    parser.add_argument("--pace", type=float, default=PACE_SECONDS, help="seconds between calls")
    parser.add_argument(
        "--refresh",
        action="store_true",
        help="ask GitHub even when a cached copy exists (needs a token)",
    )
    args = parser.parse_args()

    started = time.time()
    frame = collect(args.repos, refresh=args.refresh, pages=args.pages, pace=args.pace)
    print(frame.to_string(index=False))
    print(f"\n{len(args.repos)} repositories in {time.time() - started:.1f}s, cache at {CACHE_DIR}")


if __name__ == "__main__":
    main()
