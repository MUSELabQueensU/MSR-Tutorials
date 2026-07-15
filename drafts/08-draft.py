#%% md
# 08. The filtering funnel

Table 1 of the paper is seven rows long and it is the most consequential table in the study
[1]. It starts at 1,039 projects, applies five inclusion criteria, and ends at 289. Every
number the paper reports afterwards is a number about those 289 projects and about no others.

This notebook runs that funnel forwards on the real catalogue and reconciles each step against
the published table. Three things come out of it. The paper's row label says "< 10
Contributors" and the catalogue offers two columns that could mean that, which pick sets 61
projects apart. The activity criterion cannot be reproduced at all, for a reason that has
nothing to do with the data and everything to do with one function call. And the order of the
five filters changes every per-step count in the table while changing nothing about the final
set.

The activity criterion is the important one. Run the study's own version of it today and it
returns zero projects.

#%% code
import sys

sys.path.insert(0, "..")

from datetime import datetime, timezone

import matplotlib.pyplot as plt
import pandas as pd

from tutorial.checks import check, close_to, compare_to_paper
from tutorial.style import OSS, OSS4SG, apply_style, finish, savefig

apply_style()

#%% md
## What is on disk

The pre-filter catalogue is not the paper's own. It comes from Huang, Ford and Zimmermann's
study of contributing to open source for social good [2], which is where the OSS4SG label and
the pairing with conventional OSS originate. The paper's own contribution starts at the
filtering.

It ships as four files rather than one, because the study had already split it by activity
before writing it out. The names encode two facts each: the ecosystem (OSS4SG or conventional
OSS) and whether the project was active at the moment of the split.

Expect 235 and 187 rows on the OSS4SG side, 170 and 447 on the OSS side. Those add to 422 and
617, and 1,039 together, which is the paper's initial-dataset row.

#%% code
frames = []
for category in ("OSS4SG", "OSS"):
    for state in ("Active", "Inactive"):
        part = pd.read_csv(f"../data/sample/{state}-{category}-Project-Info.csv")
        part["category"] = category
        part["shipped_active"] = state == "Active"
        print(f"{state}-{category}: {len(part)} rows")
        frames.append(part)

catalogue = pd.concat(frames, ignore_index=True)

#%% code
print(catalogue.groupby("category").size().to_string())
print(f"\ntotal rows: {len(catalogue)}, distinct repository names: {catalogue['name'].nunique()}")

#%% md
1,039 rows and 1,024 distinct names. Fifteen repositories appear twice, which is worth
knowing before you count anything: a row count and a project count are not the same number in
this file, and the paper's Table 1 counts rows.

## Reconciling the published table first

Before running a single filter, check that the table you are trying to reproduce is internally
consistent. A funnel table has one arithmetic obligation: the initial count minus every
removal has to equal the remaining count, in each column separately. If it does not, the
mismatch is in the paper, and you want to know that before you spend an afternoon looking for
it in your own code.

### Exercise 1

Transcribe Table 1 and assert that all three columns close.

#%% code
table1 = pd.DataFrame(
    {"step": ["initial", "contributors", "commits", "closed_prs", "inactive", "lifespan", "remaining"],
     "projects": [1039, 517, 131, 21, 81, 0, 289],
     "oss4sg": [422, 122, 37, 9, 56, 0, 198],
     "oss": [617, 395, 94, 12, 25, 0, 91]}
).set_index("step")

residual = {c: table1.loc["initial", c] - table1.loc["contributors":"lifespan", c].sum() - table1.loc["remaining", c]
            for c in table1.columns}

check(
    all(v == 0 for v in residual.values()),
    f"Table 1's three columns each have to close: initial minus the five removals minus the "
    f"remaining row equals zero. You got {residual}. A residual equal to the initial count "
    f"means the 'initial' row was included in the sum of removals, so subtract it once more. "
    f"A residual equal to the remaining count means the 'remaining' row was summed as though "
    f"it were a removal.",
)

#%% md
<details><summary>Solution</summary>

```python
removals = table1.loc["contributors":"lifespan"]
residual = table1.loc["initial"] - removals.sum() - table1.loc["remaining"]
```

The label slice stops at `lifespan` inclusive, which is the behaviour `.loc` has and `.iloc`
does not. Getting `initial` or `remaining` into the removal block is the only way this
arithmetic goes wrong, and it goes wrong by an amount that names the row you included.

</details>

## Predict before you run

The thresholds come from `narrowDownRepos()` in the study's `repoScraping.py`, in the
replication package [1]: at least 10 contributors, 500 commits, 50 closed pull requests, a
lifespan of at least 365 days, and a contribution within the year before the run. The paper
states the same five in prose: projects "have at least (1) 10 contributors, (2) 500 commits
(3) 50 closed Pull Requests, and project that (4) have more than one year of history, and (5)
were updated at least once in the last year" [1]. It describes the approach as "similar to
previous work by Pantiuchina et al." [1], [3], which is where a reader who wants to argue with
the thresholds should start.

Predict which of the five removes the most projects, and predict which removes the fewest.
Rank all five before running the next cell. Then predict how many of the 1,039 survive all
five.

#%% code
MIN_CONTRIBUTORS = 10
MIN_COMMITS = 500
MIN_CLOSED_PRS = 50
MIN_LIFESPAN_DAYS = 365

candidates = ["numContributors", "numAuthenticatedContributors", "numCommits",
              "numClosedPullRequests", "lifespan"]
print(catalogue[candidates].describe().loc[["min", "50%", "max"]].round(0).to_string())

#%% md
## Which contributor column

The catalogue carries two columns that could answer "how many contributors does this project
have". `numContributors` counts everyone GitHub attributes a commit to. The catalogue also
carries `numAuthenticatedContributors`, a smaller count restricted to contributors GitHub
resolved to a real account. Table 1's row label says only "< 10 Contributors" and does not say
which.

The study's code answers it, in a way worth seeing before the data does. `narrowDownRepos()`
reads both, on consecutive lines:

```python
numContributors = int(repo[numContributorsIndex])
numAuthContributors = int(repo[numAuthenticatedContributorsIndex])
if numAuthContributors < minContributors:
```

The first of those two variables is assigned and never used again. The threshold tests the
second. Work the answer out from the data anyway, because a replication that trusts a source
file it happened to find is a replication that stops working the moment the file moves.

The gap between the two columns is not a rounding difference.

#%% code
gap = catalogue["numContributors"] - catalogue["numAuthenticatedContributors"]
print(f"median gap: {gap.median():.0f} contributors, largest: {gap.max():.0f}")
print(f"projects below 10 by numContributors:              {(catalogue['numContributors'] < 10).sum()}")
print(f"projects below 10 by numAuthenticatedContributors: {(catalogue['numAuthenticatedContributors'] < 10).sum()}")

#%% code
first_step = pd.DataFrame(
    {col: {"removed": int((catalogue[col] < MIN_CONTRIBUTORS).sum()),
           "removed_OSS4SG": int(((catalogue[col] < MIN_CONTRIBUTORS) & (catalogue.category == "OSS4SG")).sum()),
           "removed_OSS": int(((catalogue[col] < MIN_CONTRIBUTORS) & (catalogue.category == "OSS")).sum())}
     for col in ["numAuthenticatedContributors", "numContributors"]}
)
first_step["published"] = [517, 122, 395]
first_step

#%% md
Read the OSS column of that table. Under `numAuthenticatedContributors` the first criterion
removes 395 conventional OSS projects, and Table 1's OSS column for that row reads 395 as
well. Under `numContributors` it removes 363, which matches nothing.

That is the single strongest piece of evidence about which column the paper used, and it is
not a coincidence you can get by chance in a three-digit number. The totals still disagree,
514 against the published 517, because the OSS4SG side is off by three. The column question is
settled; the residual is a different problem and the rest of this notebook is about finding it.

### Exercise 2

Assert both removal counts, so the disagreement is recorded rather than remembered.

#%% code
removed_auth = int((catalogue["numAuthenticatedContributors"] < MIN_CONTRIBUTORS).sum())
removed_plain = int((catalogue["numContributors"] < MIN_CONTRIBUTORS).sum())

check(
    removed_auth == 514 and removed_plain == 453,
    f"The two candidate columns disagree by 61 projects on the first criterion alone: "
    f"numAuthenticatedContributors removes 514, numContributors removes 453, and you got "
    f"{removed_auth} and {removed_plain}. If both numbers came out equal you filtered the "
    f"same column twice. If either is 0 the comparison ran against a string column, which "
    f"pandas compares lexicographically without raising. Table 1's label, '< 10 "
    f"Contributors', does not say which of the two it means.",
)

#%% md
<details><summary>Solution</summary>

```python
removed_auth = int((catalogue["numAuthenticatedContributors"] < MIN_CONTRIBUTORS).sum())
removed_plain = int((catalogue["numContributors"] < MIN_CONTRIBUTORS).sum())
```

Sixty one projects is 5.9 percent of the catalogue, decided by a column name the table never
prints. Every downstream number in the paper inherits that choice.

</details>

## Criteria two and three

The commit and pull request filters apply to what survived the first one, which is what makes
this a funnel rather than five independent counts. Each cell below reports what it removed and
what it left.

Expect 133 removed on commits and 22 on closed pull requests, leaving 370.

#%% code
surviving = catalogue[catalogue["numAuthenticatedContributors"] >= MIN_CONTRIBUTORS]
print(f"after contributors: {len(surviving)} remain")

#%% code
keep = surviving["numCommits"] >= MIN_COMMITS
print(f"commits: removed {(~keep).sum()}, {keep.sum()} remain")
surviving = surviving[keep]

keep = surviving["numClosedPullRequests"] >= MIN_CLOSED_PRS
print(f"closed PRs: removed {(~keep).sum()}, {keep.sum()} remain")
surviving = surviving[keep]

#%% md
## The criterion that reads the clock

The fourth criterion is where reproduction stops being possible, and the reason is one
function call.

The paper phrases the rule as projects that "were updated at least once in the last year" [1].
The study's `isRepoActive()` implements exactly that sentence, in five lines:

```python
lastContributionDate = datetime.strptime(lastContribution, '%Y-%m-%dT%H:%M:%SZ')
oneYearAgo = datetime.now() - timedelta(days=365)
if lastContributionDate > oneYearAgo:
```

The phrase "the last year" has no fixed meaning, so the code substituted the only definition
available at runtime, which is the day the code ran. `datetime.now()` returns the current local
date and time [5], and there is nothing wrong with it except that a research filter is the one
place it must never appear.

Run it now and watch what a criterion with a moving boundary does.

#%% code
last_contribution = pd.to_datetime(surviving["lastContribution"], format="mixed", utc=True)
boundary_today = pd.Timestamp(datetime.now(timezone.utc)) - pd.Timedelta(days=365)

print(f"boundary as of this run: {boundary_today.date()}")
print(f"most recent contribution anywhere in the catalogue: "
      f"{pd.to_datetime(catalogue['lastContribution'], format='mixed', utc=True).max().date()}")
print(f"projects still 'active' by that boundary: {(last_contribution >= boundary_today).sum()} of {len(surviving)}")

#%% md
Zero.

The most recent contribution anywhere in the 1,039 projects is dated 2024-10-26, so on any day
after 2025-10-26 the study's own activity filter empties the dataset. Nothing is broken. The
data is a snapshot, the filter is a function of the current date, and the two have drifted
apart by the ordinary passage of time.

This is what an irreproducible criterion looks like from the inside. "Active in the last year"
is not a property of a project. It is a property of a project and a calendar date, and the
paper reports the first while the code used the second.

The repair is to make the date an argument.

#%% code
def is_active(df, cutoff, days=365):
    """Last contribution within `days` of an explicit cutoff date.

    The cutoff is a parameter, not the clock. Two calls a year apart return the
    same answer, which is the whole difference from the study's version.
    """
    last = pd.to_datetime(df["lastContribution"], format="mixed", utc=True)
    return last >= (pd.Timestamp(cutoff, tz="UTC") - pd.Timedelta(days=days))

#%% md
### Exercise 3

A deterministic filter is one you can call twice and get the same answer. Assert that, and
assert that the clock-based version does not have the property.

#%% code
first_call = int(is_active(surviving, "2024-10-30").sum())
second_call = int(is_active(surviving, "2024-10-30").sum())
clock_call = int((last_contribution >= boundary_today).sum())

check(
    first_call == second_call == 284,
    f"Two calls with the same cutoff must agree, and on this input both must keep 284 "
    f"projects. You got {first_call} and {second_call}. Unequal values mean the function read "
    f"something outside its arguments. Equal values other than 284 mean the cutoff or the "
    f"365-day window changed.",
)
check(
    clock_call != first_call,
    f"The clock-based filter kept {clock_call} projects and the cutoff-based filter kept "
    f"{first_call}. If these are equal you happen to be running this on a day when the two "
    f"boundaries coincide, which will stop being true tomorrow. That is the point: a filter "
    f"reading datetime.now() returns a different answer on a different day, from identical "
    f"input data.",
)

#%% md
<details><summary>Solution</summary>

```python
first_call = is_active(surviving, "2024-10-30").sum()
second_call = is_active(surviving, "2024-10-30").sum()
```

The assertion that matters here is the second one. A test that a function is deterministic
passes trivially for most functions; a test that names the specific dependency on the clock is
the one that fails loudly when someone puts `datetime.now()` back.

</details>

## Finding the day the split was frozen

The four shipped files already encode an Active and Inactive decision, made on some day the
paper does not state. Because `is_active` now takes a date, that day can be recovered by
search: try every cutoff and keep the ones that reproduce the shipped split on all 1,039 rows.

Expect a short window rather than a single date, because no project's last contribution falls
on most days.

#%% code
matches = []
for day in pd.date_range("2024-09-01", "2024-12-31"):
    agreement = (is_active(catalogue, day.strftime("%Y-%m-%d")) == catalogue["shipped_active"]).sum()
    if agreement == len(catalogue):
        matches.append(day.date())

print(f"cutoffs reproducing the shipped Active/Inactive split exactly: {matches[0]} to {matches[-1]}")
print(f"agreement at 2024-10-31: "
      f"{(is_active(catalogue, '2024-10-31') == catalogue['shipped_active']).sum()} of {len(catalogue)}")

#%% md
Four consecutive days, 2024-10-27 through 2024-10-30, each reproduce the shipped split on all
1,039 rows. One day later, 2024-10-31, the agreement drops to 1,038.

The single project that moves is `owid/sdg-tracker.org`, whose last contribution is dated
2023-10-31T09:05:14Z. The shipped file calls it active; a cutoff of 2024-10-31 puts the
boundary at 2023-11-01 and calls it inactive. One project changes ecosystem membership because
the run happened on a Tuesday rather than the previous Friday.

That is the whole X25 lesson in one row. Everything below uses 2024-10-30, an explicit date,
and is therefore reproducible.

#%% code
keep = is_active(surviving, "2024-10-30")
print(f"inactive: removed {(~keep).sum()}, {keep.sum()} remain")
surviving = surviving[keep]

keep = surviving["lifespan"] >= MIN_LIFESPAN_DAYS
print(f"lifespan: removed {(~keep).sum()}, {keep.sum()} remain")
surviving = surviving[keep]

#%% md
## The funnel against the published table

284 projects survive, against the published 289. Put the two side by side, step by step, in
all three columns, so the gap has a location rather than a size.

#%% code
def funnel(df, contributor_column="numAuthenticatedContributors", cutoff="2024-10-30"):
    """Apply the five criteria in Table 1's order, counting each removal."""
    remaining, rows = df.copy(), []
    tests = [("contributors", lambda d: d[contributor_column] >= MIN_CONTRIBUTORS),
             ("commits", lambda d: d["numCommits"] >= MIN_COMMITS),
             ("closed_prs", lambda d: d["numClosedPullRequests"] >= MIN_CLOSED_PRS),
             ("inactive", lambda d: is_active(d, cutoff)),
             ("lifespan", lambda d: d["lifespan"] >= MIN_LIFESPAN_DAYS)]
    for name, test in tests:
        keep = test(remaining)
        gone = remaining[~keep]
        rows.append({"step": name, "removed": len(gone),
                     "removed_OSS4SG": int((gone.category == "OSS4SG").sum()),
                     "removed_OSS": int((gone.category == "OSS").sum())})
        remaining = remaining[keep]
    return remaining, pd.DataFrame(rows).set_index("step")

#%% code
survivors_auth, removals_auth = funnel(catalogue)
survivors_plain, removals_plain = funnel(catalogue, contributor_column="numContributors")

side_by_side = removals_auth[["removed"]].rename(columns={"removed": "authenticated"})
side_by_side["plain"] = removals_plain["removed"]
side_by_side["published"] = [517, 131, 21, 81, 0]
side_by_side

#%% code
for label, s in [("numAuthenticatedContributors", survivors_auth), ("numContributors", survivors_plain)]:
    print(f"{label:<30} {len(s):>4} remaining "
          f"({(s.category == 'OSS4SG').sum()} OSS4SG, {(s.category == 'OSS').sum()} OSS)")
_ = compare_to_paper("remaining projects", len(survivors_auth), 289)

#%% md
Neither column lands on 289. The authenticated column gives 284 (194 OSS4SG, 90 OSS); the
plain column gives 289 (199, 90), which matches the published total by coincidence and misses
both of its components.

Do not read that coincidence as a reason to prefer the plain column. Its per-step removals are
453, 172, 31, 94, matching none of the published 517, 131, 21, 81, while the authenticated
column's OSS breakdown reproduces three of the five published rows exactly. A total that
agrees while every part disagrees is not a match.

## Against the file the study shipped

The replication package also ships the post-filter lists, so the funnel can be checked against
its own intended output rather than only against a printed table.

#%% code
shipped = {c: pd.read_csv(f"../data/sample/Filtered-{c}-Project-Info.csv") for c in ["OSS4SG", "OSS"]}
for c, df in shipped.items():
    mine = set(survivors_auth.loc[survivors_auth.category == c, "name"])
    theirs = set(df["name"])
    print(f"{c:<7} shipped {len(df)} rows / {df['name'].nunique()} names, "
          f"mine {len(mine)} names, identical: {mine == theirs}")
    if mine != theirs:
        print(f"        in mine only: {sorted(mine - theirs)}, in theirs only: {sorted(theirs - mine)}")

#%% md
The conventional OSS side matches project for project, 90 of 90. The OSS4SG side differs by
exactly one repository, `getodk/build`, which my funnel keeps and the shipped file drops.

Look at why. It has 12 authenticated contributors, 624 commits, 132 closed pull requests, and
a lifespan of 5,115 days, so it clears four of the five criteria with room to spare. Its last
contribution is dated 2023-11-02, two days after the boundary a 2024-10-30 cutoff draws.

So it fails the activity criterion only for a run performed on or after 2024-11-02. Which
means the Active/Inactive split and the Filtered list inside the same shipped package were
produced on different days.

#%% code
exact = []
for day in pd.date_range("2024-10-25", "2025-01-15"):
    s, _ = funnel(catalogue, cutoff=day.strftime("%Y-%m-%d"))
    if all(set(s.loc[s.category == c, "name"]) == set(shipped[c]["name"]) for c in shipped):
        exact.append(day.date())

print(f"cutoffs reproducing the shipped Filtered lists exactly: {exact[0]} to {exact[-1]}")
s, r = funnel(catalogue, cutoff=str(exact[0]))
print(f"at {exact[0]}: removals {list(r['removed'])} leaving {len(s)} "
      f"({(s.category == 'OSS4SG').sum()} OSS4SG, {(s.category == 'OSS').sum()} OSS)")

#%% md
A cutoff anywhere from 2024-11-02 to 2024-11-28 reproduces the shipped Filtered lists exactly,
all 283 projects, 193 OSS4SG and 90 OSS. The Active/Inactive split needs 2024-10-27 to
2024-10-30. Two artefacts in one download, produced by the same code, disagree about what "the
last year" meant by at least three days.

That is the residual gap, and it is not closable from this side. The published 289 came from a
third run on a third day, earlier still, and no cutoff date recovers it because the catalogue
itself was collected on 2024-10-26 and cannot describe a project's activity after that.

Report the gap. Do not tune the filter until 289 appears.

### If you see this

```
TypeError: Invalid comparison between dtype=datetime64[ns, UTC] and Timestamp
```

you compared a timezone-aware column against a naive timestamp. `pd.to_datetime(..., utc=True)`
returns an aware column [4] and `pd.Timestamp("2024-10-30")` is naive, so pandas refuses rather
than guessing an offset. `pd.Timestamp("2024-10-30", tz="UTC")` fixes it. Silently dropping
the timezone instead would shift every boundary by up to a day, which on this dataset moves
one project.

## Order changes the attribution, not the answer

Table 1 presents the five criteria in a fixed order and reports what each removed. Those
per-step counts are not properties of the criteria. They are properties of the criteria in
that order, because every filter after the first sees only what earlier ones left.

The order Table 1 prints is not the order the code runs. `narrowDownRepos()` loops over the
repositories testing `isRepoActive()` first and `lifespan` last, with the contributor, commit
and pull request tests in between. Table 1 moves the activity row from first to fourth.

Predict what happens to the activity row if the activity filter runs first instead of fourth,
and predict what happens to the final count. Write both down.

#%% code
def funnel_ordered(df, order, cutoff="2024-10-30"):
    """The same five criteria, applied in whatever order you name."""
    tests = {"contributors": lambda d: d["numAuthenticatedContributors"] >= MIN_CONTRIBUTORS,
             "commits": lambda d: d["numCommits"] >= MIN_COMMITS,
             "closed_prs": lambda d: d["numClosedPullRequests"] >= MIN_CLOSED_PRS,
             "inactive": lambda d: is_active(d, cutoff),
             "lifespan": lambda d: d["lifespan"] >= MIN_LIFESPAN_DAYS}
    remaining, rows = df.copy(), {}
    for name in order:
        keep = tests[name](remaining)
        rows[name] = int((~keep).sum())
        remaining = remaining[keep]
    return remaining, rows

#%% code
code_order = ["inactive", "contributors", "commits", "closed_prs", "lifespan"]
lifespan_first = ["lifespan", "contributors", "commits", "closed_prs", "inactive"]

surviving_sets = {}
for label, order in [("Table 1 order", list(removals_auth.index)),
                     ("code order", code_order),
                     ("lifespan first", lifespan_first)]:
    s, counts = funnel_ordered(catalogue, order)
    surviving_sets[label] = set(s.index)
    print(f"{label:<15} {counts}  -> {len(s)}")

print("\nall three orders keep the identical set of projects:",
      len(set(map(frozenset, surviving_sets.values()))) == 1)

#%% md
Every order ends at the same 284 projects, and the last line proves it is the same 284 and not
merely the same count. The per-step numbers move by an order of magnitude: the activity
criterion removes 86 projects when it runs fourth and 634 when it runs first, and the lifespan
criterion removes 0 when it runs fifth and 132 when it runs first.

The code's own order gives 634, 63, 50, 8, 0. Table 1 prints 517, 131, 21, 81, 0. So Table 1
was not transcribed from the counters `narrowDownRepos()` prints, which is a small thing to
notice and a useful one: it tells you the table was rebuilt for presentation, and that the
rebuild is what you are trying to reproduce.

Which brings the fifth row of Table 1 into focus. It reports zero removals at every level, and
a reader might reasonably ask why a criterion that excluded nothing was printed at all.

The answer is that the zero is the finding. 132 projects in the catalogue do have a lifespan
under a year, and 123 of those also have fewer than 10 authenticated contributors, so by the
time the criterion runs there is nothing left for it to catch. Printing the zero is how a
reader learns the criterion was applied rather than forgotten, and how they learn it was
redundant given the others. A criterion silently dropped because it removed nothing looks
identical, in a paper, to a criterion that was never written.

### Exercise 4

Filtering did not shrink the dataset evenly. Compute the OSS4SG share before and after, and
assert both.

#%% code
share_before = 100 * (catalogue.category == "OSS4SG").mean()
share_after = 100 * (survivors_auth.category == "OSS4SG").mean()

close_to(share_before, 40.6, 0.05, "422 of 1,039 catalogue projects are OSS4SG.")
close_to(
    share_after, 68.3, 0.05,
    "194 of the 284 survivors are OSS4SG. If you got a number near 40 you measured the "
    "catalogue again rather than the survivors. The five criteria were written to be neutral "
    "between the two ecosystems and they were not: OSS4SG went from a 40.6 percent minority "
    "of the catalogue to a 68.3 percent majority of the study population, because the "
    "criteria select for size and the conventional OSS side of this catalogue is smaller. "
    "Table 1's own columns say the same thing, 198 of 289, which is 68.5 percent.",
)

#%% md
<details><summary>Solution</summary>

```python
share_before = 100 * (catalogue.category == "OSS4SG").mean()
share_after = 100 * (survivors_auth.category == "OSS4SG").mean()
```

This is survivorship, and it is not a flaw to be corrected. The paper compares OSS4SG against
conventional OSS on projects that all cleared the same bar, which is the right comparison to
make. What it means is that no number computed after Table 1 describes conventional OSS in
general. It describes the 90 conventional OSS projects large enough to survive.

## The figure

A funnel figure is a bar per surviving population, not a bar per removal, so the reader can
see both what left and what stayed. Each bar splits into the two ecosystems.

#%% code
labels = ["initial", "10+ contributors", "500+ commits", "50+ closed PRs",
          "active within a year", "365+ day lifespan"]
n4 = [422] + list(422 - removals_auth["removed_OSS4SG"].cumsum())
no = [617] + list(617 - removals_auth["removed_OSS"].cumsum())
removed = [0] + list(removals_auth["removed"])

fig, ax = plt.subplots(figsize=(8.5, 4.6))
ax.barh(range(6), n4, color=OSS4SG, label="OSS4SG")
ax.barh(range(6), no, left=n4, color=OSS, label="Conventional OSS")
for i, (a, b, gone) in enumerate(zip(n4, no, removed)):
    note = f"{a + b}  ({a} / {b})" + (f"    removed {gone}" if gone else "")
    ax.text(a + b + 15, i, note, va="center", fontsize=9)
ax.set_yticks(range(6), labels)
ax.set_xlim(0, 1250)
ax.invert_yaxis()
finish(ax, title="1,039 projects to 284, one criterion at a time",
       xlabel="Projects surviving the criterion", ylabel="Criterion applied", legend=True)
_ = savefig(fig, "../figures/08-filtering-funnel.png")

#%% md
The first bar is the only one where conventional OSS is the larger block. By the second bar
the ecosystems have swapped, and the remaining three criteria barely change the picture. One
criterion out of five does 68 percent of the removing [derived: 514 divided by the 755 total
removed].

That is worth saying plainly in a methods section and the paper does not say it. Table 1 gives
a reader everything needed to work it out, which is more than most papers do, and still leaves
the sentence unwritten.

## The one-click version

`scripts/filter_projects.py` is this notebook without the detours. It loads the four files,
applies the five criteria in Table 1's order, takes the contributor column and the cutoff date
as arguments, and writes the survivors.

#%% code
from scripts.filter_projects import apply_filters, load_catalogue

fresh = load_catalogue()
script_survivors, script_removals = apply_filters(fresh, cutoff="2024-10-30")

check(
    len(script_survivors) == len(survivors_auth)
    and list(script_removals["removed_total"]) == list(removals_auth["removed"]),
    f"The script and this notebook run the same five criteria in the same order, so they must "
    f"agree. Script: {list(script_removals['removed_total'])} leaving {len(script_survivors)}. "
    f"Notebook: {list(removals_auth['removed'])} leaving {len(survivors_auth)}. A difference "
    f"on the fourth step means one of the two used a different cutoff date.",
)

#%% code
survivors_auth.to_csv("../data/derived/08-filtered-projects.csv", index=False)
print(f"wrote {len(survivors_auth)} projects to ../data/derived/08-filtered-projects.csv")

#%% md
From a terminal, the same three runs this notebook made by hand:

```
python scripts/filter_projects.py
python scripts/filter_projects.py --contributor-column numContributors
python scripts/filter_projects.py --use-shipped-active
```

`--use-shipped-active` skips the date arithmetic and trusts the Active and Inactive labels
already in the files, which is the honest option when you cannot recover the run date and do
not want to pretend you can.

## Where this goes

You now hold 284 projects and a written account of why it is not 289. That account is worth
more than the missing five, because it names a class of criterion that no amount of care makes
reproducible: any rule phrased relative to "now". The same defect appears in "recently
updated", "in the past six months", and "currently maintained", and the repair is always the
same, which is to write the date down.

Notebook 09 takes the surviving projects' commits and asks a harder version of the same
question. The paper defines core contributors in one sentence that contains two different
rules, and the rules disagree on every project in the sample.

Carry one number forward. The paper's activity criterion removed 81 projects; ours removed 86;
the shipped file implies 87. Three answers to one question, from one dataset, differing only
by the day someone pressed run.

#%% md
## References

[1] M. Ouf, S. Noei, Z. Van Iterson, M. Guizani, and Y. Zou, "An Empirical Analysis of
Community and Coding Patterns in OSS4SG vs. Conventional OSS," in *Proc. 48th Int. Conf.
Software Engineering (ICSE)*, 2026. Replication package:
https://doi.org/10.5281/zenodo.16337983

[2] Y. Huang, D. Ford, and T. Zimmermann, "Leaving My Fingerprints: Motivations and Challenges
of Contributing to OSS for Social Good," in *Proc. 43rd IEEE/ACM Int. Conf. Software
Engineering (ICSE)*, 2021, pp. 1020-1032. The source catalogue this notebook filters, cited as
the paper's reference 26.

[3] J. Pantiuchina, B. Lin, F. Zampetti, M. Di Penta, M. Lanza, and G. Bavota, "Why Do
Developers Reject Refactorings in Open-Source Projects?," *ACM Trans. Software Engineering and
Methodology (TOSEM)*, vol. 31, pp. 1-23, 2021. The filtering approach [1] follows, cited as
the paper's reference 40.

[4] The pandas development team, "pandas.to_datetime," *pandas documentation*. [Online].
Available: https://pandas.pydata.org/docs/reference/api/pandas.to_datetime.html

[5] Python Software Foundation, "datetime: Basic date and time types," *Python documentation*.
[Online]. Available: https://docs.python.org/3/library/datetime.html
