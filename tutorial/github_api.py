"""Talking to the GitHub REST API, with a cache so the lessons run offline.

Two things matter here. First, your token never appears in a notebook: it is
read from a .env file that git ignores. Second, every response the lessons
need is cached on disk, so the notebooks still run with the network unplugged.
"""

import json
import os
import time
from pathlib import Path
from urllib.parse import urlparse

import requests

API_ROOT = "https://api.github.com"

REPO_ROOT = Path(__file__).resolve().parent.parent
CACHE_DIR = REPO_ROOT / "data" / "cache"

USER_AGENT = "msr-tutorials/1.0 (teaching material)"


def _read_dotenv(path):
    """Parse a .env file into a dict without needing python-dotenv installed."""
    values = {}
    if not path.exists():
        return values
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        values[key.strip()] = value.strip().strip("'\"")
    return values


def get_token(prompt=False):
    """Find a GitHub token, in this order: .env, environment, prompt, None.

    Returning None is a normal outcome, not a failure. The notebooks fall back
    to cached responses when there is no token.

    Set prompt=True to be asked interactively as a last resort. The default is
    False so that an automated run never hangs waiting for input.
    """
    # Set MSR_NO_TOKEN=1 to force the offline path without moving your .env
    # out of the way. The build uses it to prove every notebook runs with no
    # credentials at all.
    if os.environ.get("MSR_NO_TOKEN"):
        return None

    token = _read_dotenv(REPO_ROOT / ".env").get("GITHUB_TOKEN")
    if token and not token.startswith("put-your-token"):
        return token

    token = os.environ.get("GITHUB_TOKEN")
    if token:
        return token

    if prompt:
        import getpass

        typed = getpass.getpass("GitHub token (leave blank to work offline): ").strip()
        if typed:
            return typed

    return None


def headers(token=None):
    """Build the request headers GitHub expects.

    The Accept header pins the response format. GitHub changes defaults over
    time and pinning keeps these notebooks reproducible.
    """
    h = {"Accept": "application/vnd.github+json", "User-Agent": USER_AGENT,
         "X-GitHub-Api-Version": "2022-11-28"}
    if token:
        h["Authorization"] = f"Bearer {token}"
    return h


def cache_path(url, params=None):
    """Turn a URL plus query parameters into a stable filename under data/cache."""
    parsed = urlparse(url)
    stem = parsed.path.strip("/").replace("/", "_") or "root"
    if params:
        parts = "_".join(f"{k}-{v}" for k, v in sorted(params.items()))
        stem = f"{stem}__{parts}"
    return CACHE_DIR / f"{stem}.json"


def get(path, token=None, params=None, use_cache=True, refresh=False):
    """GET one GitHub endpoint, reading from and writing to the disk cache.

    `path` may be a full URL or a path such as "/repos/octocat/Hello-World".
    Returns (data, source) where source is "cache" or "network", so a notebook
    can tell the learner which one it used.
    """
    url = path if path.startswith("http") else f"{API_ROOT}{path}"
    cached = cache_path(url, params)

    if use_cache and not refresh and cached.exists():
        return json.loads(cached.read_text()), "cache"

    if token is None and use_cache and cached.exists():
        return json.loads(cached.read_text()), "cache"

    response = requests.get(url, headers=headers(token), params=params, timeout=30)
    response.raise_for_status()
    data = response.json()

    if use_cache:
        cached.parent.mkdir(parents=True, exist_ok=True)
        cached.write_text(json.dumps(data, indent=1))

    return data, "network"


def rate_limit(token=None):
    """Return the core rate-limit block: limit, remaining, and reset time."""
    data, _ = get("/rate_limit", token=token, use_cache=False)
    return data["resources"]["core"]


def paginate(path, token=None, params=None, max_pages=3, per_page=100, pause=0.5):
    """Walk pages of a list endpoint and return the concatenated items.

    max_pages is deliberately low. These are lessons, not a data collection
    run, and an accidental thousand-page walk burns the hourly quota.
    """
    params = dict(params or {})
    params["per_page"] = per_page
    items = []
    for page in range(1, max_pages + 1):
        params["page"] = page
        batch, source = get(path, token=token, params=params)
        if not isinstance(batch, list):
            raise TypeError(f"{path} did not return a list, got {type(batch).__name__}")
        items.extend(batch)
        if len(batch) < per_page:
            break
        if source == "network":
            time.sleep(pause)
    return items


def offline_banner(token):
    """One calm line telling the learner which mode the notebook is in."""
    if token:
        print("Token found. Live requests are enabled, responses are cached as you go.")
    else:
        print("No token found. Running from cached responses in data/cache/.")
