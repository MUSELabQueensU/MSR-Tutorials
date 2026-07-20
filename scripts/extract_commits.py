"""Clone repositories, read their history, and write one commit table.

The one-click version of notebooks 06 and 07. Shallow-clones each repository,
reads the log with a separator that survives commit messages containing
newlines and commas, drops merge commits, flags bots, normalises contributor
identities, and computes churn.

    python scripts/extract_commits.py chaynHQ/little-window
    python scripts/extract_commits.py --repo-list repos.txt --keep-merges

Every repository is cached under data/cache/repos/, so a second run costs
nothing.
"""

import argparse
import re
import subprocess
from pathlib import Path

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parent.parent
CLONE_DIR = REPO_ROOT / "data" / "cache" / "repos"

# A commit message can contain anything, including newlines, commas, quotes,
# and the ASCII separator characters that look like a safe choice. Git stores
# 0x1e and 0x1f verbatim, so a parser built on them silently truncates the
# subject of any commit that contains one. NUL is the byte git cannot store in
# a commit object, which makes it the only genuinely safe separator here.
FIELD_SEP = "\x00"
RECORD_SEP = "\x00\x00"

FIELDS = ["commit_sha", "author_name", "author_email", "author_date",
          "committer_name", "committer_email", "committer_date",
          "subject", "parents"]

# The record separator leads rather than trails. With --numstat the file counts
# print after the header line, so a trailing separator would attach them to the
# previous commit and every churn figure would come out zero.
LOG_FORMAT = "%x00%x00" + "%x00".join(
    ["%H", "%an", "%ae", "%aI", "%cn", "%ce", "%cI", "%s", "%P"])

BOT_PATTERNS = [
    re.compile(r"\[bot\]$", re.I),
    re.compile(r"^dependabot", re.I),
    re.compile(r"^renovate(-bot)?$", re.I),
    re.compile(r"^greenkeeper", re.I),
    re.compile(r"^(travis|circleci|appveyor|semantic-release)", re.I),
]

# These are people, and a bare "bot" substring match calls them robots.
KNOWN_HUMANS = {"greenrobot", "shawnbot", "acrobot", "slowbot", "robot"}


def looks_like_a_bot(name):
    """Heuristic only. It errs in both directions and the notebook shows both."""
    if not isinstance(name, str):
        return False
    if name.lower() in KNOWN_HUMANS:
        return False
    return any(p.search(name) for p in BOT_PATTERNS)


def normalise_identity(name, email):
    """Merge the obvious duplicate identities one person leaves behind.

    Deterministic and interpretable, which is why the study chose this family
    over the machine-learning alternative after finding no significant
    difference between three methods.
    """
    email = (email or "").strip().lower()
    if "@" in email:
        local, _, domain = email.partition("@")
        local = local.split("+")[0]
        if domain in ("gmail.com", "googlemail.com"):
            local = local.replace(".", "")
        email = f"{local}@{domain}"
    return f"{(name or '').strip().lower()}|{email}"


def clone(repo, clone_dir=CLONE_DIR, depth=None):
    """Clone one repository, or reuse the copy already on disk."""
    clone_dir.mkdir(parents=True, exist_ok=True)
    target = clone_dir / repo.replace("/", "__")
    if target.exists():
        return target, "cached"
    cmd = ["git", "clone", "--quiet"]
    if depth:
        cmd += ["--depth", str(depth)]
    cmd += [f"https://github.com/{repo}.git", str(target)]
    subprocess.run(cmd, check=True, capture_output=True)
    return target, "cloned"


def read_log(path):
    """Read one repository's history into a DataFrame, one row per commit."""
    out = subprocess.run(
        ["git", "-C", str(path), "log", f"--pretty=format:{LOG_FORMAT}", "--numstat"],
        check=True, capture_output=True, text=True, errors="replace",
    ).stdout

    rows = []
    for record in out.split(RECORD_SEP):
        record = record.strip("\n")
        if not record.strip():
            continue
        head, _, numstat = record.partition("\n")
        parts = head.split(FIELD_SEP)
        if len(parts) != len(FIELDS):
            continue
        row = dict(zip(FIELDS, parts))
        ins = dele = 0
        for line in numstat.splitlines():
            bits = line.split("\t")
            if len(bits) == 3 and bits[0] != "-":
                ins += int(bits[0])
                dele += int(bits[1])
        row["insertions"], row["deletions"], row["churn"] = ins, dele, ins + dele
        rows.append(row)
    return pd.DataFrame(rows)


def enrich(df, repo):
    """Add the columns the rest of the series expects."""
    df = df.copy()
    df["project"] = repo
    df["n_parents"] = df["parents"].str.split().str.len().fillna(0).astype(int)
    df["is_merge"] = df["n_parents"] > 1
    df["is_bot"] = df["author_name"].apply(looks_like_a_bot)
    df["identity"] = [normalise_identity(n, e) for n, e in zip(df.author_name, df.author_email)]
    df["message_length"] = df["subject"].str.len()
    return df


def extract(repos, keep_merges=False, keep_bots=False, depth=None):
    """Run the whole pipeline over a list of repositories."""
    frames = []
    for repo in repos:
        path, how = clone(repo, depth=depth)
        df = enrich(read_log(path), repo)
        print(f"{repo:<34} {how:>7}  {len(df):>6} commits  "
              f"{df.is_merge.sum():>4} merges  {df.is_bot.sum():>4} bot commits")
        if not keep_merges:
            df = df[~df.is_merge]
        if not keep_bots:
            df = df[~df.is_bot]
        frames.append(df)
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("repos", nargs="*", help="repositories as owner/name")
    p.add_argument("--repo-list", help="file with one owner/name per line")
    p.add_argument("--keep-merges", action="store_true")
    p.add_argument("--keep-bots", action="store_true")
    p.add_argument("--depth", type=int, default=None,
                   help="shallow-clone depth. Omit for full history, which is what "
                        "churn analysis needs")
    p.add_argument("--out", default=str(REPO_ROOT / "data" / "derived" / "extracted_commits.csv"))
    args = p.parse_args()

    repos = list(args.repos)
    if args.repo_list:
        repos += [ln.strip() for ln in Path(args.repo_list).read_text().splitlines() if ln.strip()]
    if not repos:
        p.error("name at least one repository, or pass --repo-list")

    df = extract(repos, args.keep_merges, args.keep_bots, args.depth)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out, index=False)
    print(f"\n{len(df):,} commits from {len(repos)} repositories, "
          f"{df.identity.nunique():,} distinct identities")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
