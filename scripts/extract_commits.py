"""Clone repositories, read their history, and write one commit table.

Script form of notebooks 06 and 07. Clones each repository at full history
unless --depth is given, reads the log with a NUL separator that survives
commit messages containing newlines and commas, drops merge commits, flags
bots, normalises contributor identities, and computes churn.

    python scripts/extract_commits.py chaynHQ/little-window
    python scripts/extract_commits.py --repo-list repos.txt --keep-merges

Clones are cached under data/cache/repos/ and reused on subsequent runs.
"""

import argparse
import re
import subprocess
from pathlib import Path

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parent.parent
CLONE_DIR = REPO_ROOT / "data" / "cache" / "repos"

# A commit message may contain newlines, commas, quotes, and the ASCII
# separator characters. Git stores 0x1e and 0x1f verbatim, so a parser built on
# them silently truncates the subject of any commit containing one. NUL is the
# one byte git cannot store in a commit object, and is therefore the only safe
# separator here.
FIELD_SEP = "\x00"
RECORD_SEP = "\x00\x00"

# RECORD_SEP is two copies of FIELD_SEP, so the two are ambiguous. A commit whose
# author name, author email, committer name, committer email or subject is empty
# leaves two adjacent NULs inside its own record, which is byte-identical to a
# record boundary. Splitting the log on RECORD_SEP breaks such a commit into
# fragments that carry the wrong field count and lose the commit. read_log below
# splits on FIELD_SEP at a fixed stride instead, which no field value disturbs.

FIELDS = ["commit_sha", "author_name", "author_email", "author_date",
          "committer_name", "committer_email", "committer_date",
          "subject", "parents"]

# The record separator leads rather than trails. Under --numstat the file counts
# follow the header line, so a trailing separator would attach them to the
# preceding commit and every churn figure would evaluate to zero.
LOG_FORMAT = "%x00%x00" + "%x00".join(
    ["%H", "%an", "%ae", "%aI", "%cn", "%ce", "%cI", "%s", "%P"])

BOT_PATTERNS = [
    re.compile(r"\[bot\]$", re.I),
    re.compile(r"^dependabot", re.I),
    re.compile(r"^renovate(-bot)?$", re.I),
    re.compile(r"^greenkeeper", re.I),
    re.compile(r"^(travis|circleci|appveyor|semantic-release)", re.I),
]

# Contributor names that a bare substring test for "bot" classifies as bots and
# that belong to people. None of the five matches any pattern above, with or
# without the anchors: the patterns test for five vendor names and for a literal
# "[bot]" suffix, and none of those strings occurs in any of these handles. The
# guard below therefore cannot change a return value for any input. The set is
# retained as the record of what an unanchored substring rule gets wrong.
KNOWN_HUMANS = {"greenrobot", "shawnbot", "acrobot", "slowbot", "robot"}


def looks_like_a_bot(name):
    """Heuristic classification. It yields both false positives and false negatives.

    The false positive this list actually produces is a person whose name begins
    with a vendor name. `^(travis|...)` flags every contributor called Travis,
    Travis Oliphant among them, and `KNOWN_HUMANS` does not cover the case.
    """
    if not isinstance(name, str):
        return False
    # Inert: no member of the set matches any pattern above.
    if name.lower() in KNOWN_HUMANS:
        return False
    return any(p.search(name) for p in BOT_PATTERNS)


def normalise_identity(name, email):
    """Collapse the duplicate identities left behind by a single person.

    The study adopted this rule family over the machine-learning alternative
    because it is deterministic and interpretable, having found no significant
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


def git(path, *args):
    """Run one git command inside `path` and return its stdout, stripped."""
    return subprocess.run(["git", "-C", str(path), *args],
                          check=True, capture_output=True, text=True).stdout.strip()


def cached_depth(target, marker):
    """Depth of the clone at `target`, or None when it holds full history.

    Git's own shallow flag is authoritative and is read first. A clone made with
    `--depth N` against a repository holding fewer than N commits is not
    shallow, and neither is one later completed by `git fetch --unshallow`, so
    the depth marker `clone` writes can outlive the condition it records.
    Trusting the marker ahead of git aborts a full-history run on a clone that
    holds full history. The recorded depth applies only once git agrees the
    clone is shallow; a clone made by hand carries no marker, and the commit
    count reachable from HEAD stands in for one.
    """
    if git(target, "rev-parse", "--is-shallow-repository") != "true":
        return None
    if marker.exists():
        recorded = marker.read_text(encoding="utf-8").strip()
        if recorded != "full":
            return int(recorded)
    return int(git(target, "rev-list", "--count", "HEAD"))


def clone(repo, clone_dir=CLONE_DIR, depth=None):
    """Clone one repository, or reuse the copy already on disk.

    A cached clone is reused only when it holds at least as much history as the
    call requests. Reusing a shallow copy where full history was asked for
    truncates the commit count and reports the grafted boundary commit's churn
    as the size of the entire tree, and neither error is visible in the output.
    """
    clone_dir.mkdir(parents=True, exist_ok=True)
    target = clone_dir / repo.replace("/", "__")
    marker = clone_dir / f"{target.name}.depth"
    if target.exists():
        if not (target / ".git").exists():
            raise RuntimeError(
                f"{target} exists and holds no git repository, which is what a "
                f"clone terminated by a crash leaves behind. Remove the "
                f"directory and run this script again.")
        cached = cached_depth(target, marker)
        if cached is not None and (depth is None or depth > cached):
            wanted = "full history" if depth is None else f"depth {depth}"
            raise RuntimeError(
                f"{target} is a shallow clone of depth {cached} and this run "
                f"asks for {wanted}. Remove the directory and run again to "
                f"fetch the deeper history, or pass --depth {cached} to accept "
                f"the history already on disk.")
        return target, "cached"
    cmd = ["git", "clone", "--quiet"]
    if depth:
        cmd += ["--depth", str(depth)]
    cmd += [f"https://github.com/{repo}.git", str(target)]
    subprocess.run(cmd, check=True, capture_output=True)
    marker.write_text(str(depth) if depth else "full", encoding="utf-8")
    return target, "cloned"


def shallow_boundary_shas(path):
    """The commits git has grafted to no parent because the clone is shallow.

    Git rewrites the parent list of every commit at the truncation boundary to
    the empty string. `git log --numstat` then diffs that commit against the
    empty tree and reports the whole tree as insertions, and `%P` reports no
    parents even where the commit is a merge. Neither figure describes the
    commit, so these rows are identified here and dropped in `extract`.
    """
    shallow_file = Path(git(path, "rev-parse", "--git-path", "shallow"))
    if not shallow_file.is_absolute():
        shallow_file = Path(path) / shallow_file
    if not shallow_file.exists():
        return set()
    return {ln.strip() for ln in shallow_file.read_text().splitlines() if ln.strip()}


def read_log(path):
    """Read one repository's history into a DataFrame, one row per commit."""
    out = subprocess.run(
        ["git", "-C", str(path), "log", f"--pretty=format:{LOG_FORMAT}", "--numstat"],
        check=True, capture_output=True, text=True, errors="replace",
    ).stdout

    columns = FIELDS + ["insertions", "deletions", "churn", "is_shallow_boundary"]
    boundary = shallow_boundary_shas(path)

    # Splitting on FIELD_SEP rather than RECORD_SEP. NUL cannot occur inside any
    # field, so every NUL in the stream is one this format emitted and the token
    # positions are fixed: two empty tokens open the output, then the nine fields
    # of the first commit, then one empty token per subsequent record boundary.
    # An empty field simply produces an empty token in its own position, where
    # splitting on RECORD_SEP would have taken it for the start of a record and
    # discarded the fragments it produced.
    tokens = out.split(FIELD_SEP)
    stride = len(FIELDS) + 1
    rows = []
    for start in range(2, len(tokens), stride):
        parts = tokens[start:start + len(FIELDS)]
        if len(parts) != len(FIELDS) or tokens[start - 1] != "":
            raise ValueError(
                f"malformed git log output from {path} at token {start}: "
                f"expected {len(FIELDS)} fields after a record separator, "
                f"read {parts[:2]}")
        # The final field, %P, carries the numstat block that follows it.
        parents, _, numstat = parts[-1].partition("\n")
        parts[-1] = parents
        row = dict(zip(FIELDS, parts))
        ins = dele = 0
        for line in numstat.splitlines():
            bits = line.split("\t")
            if len(bits) == 3 and bits[0] != "-":
                ins += int(bits[0])
                dele += int(bits[1])
        row["insertions"], row["deletions"], row["churn"] = ins, dele, ins + dele
        row["is_shallow_boundary"] = row["commit_sha"] in boundary
        rows.append(row)
    return pd.DataFrame(rows, columns=columns)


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
    """Run the pipeline over a list of repositories."""
    frames = []
    for repo in repos:
        path, how = clone(repo, depth=depth)
        df = enrich(read_log(path), repo)
        print(f"{repo:<34} {how:>7}  {len(df):>6} commits  "
              f"{df.is_merge.sum():>4} merges  {df.is_bot.sum():>4} bot commits")
        n_boundary = int(df.is_shallow_boundary.sum())
        if n_boundary:
            df = df[~df.is_shallow_boundary]
            print(f"{'':<34} {'':>7}  {n_boundary:>6} shallow boundary commits dropped: "
                  f"git grafts them to no parent, so their parent list and their "
                  f"churn describe the empty tree rather than the commit")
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
                        "churn analysis needs. A shallow run drops the grafted "
                        "boundary commit, whose churn is unrecoverable, and a "
                        "shallow clone already on disk is not reused for a run "
                        "that asks for more history")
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
