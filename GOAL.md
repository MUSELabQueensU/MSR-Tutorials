# OVERNIGHT BUILD — MSR TUTORIAL SERIES (RQ1 + RQ2 OF THE ICSE 2026 OSS4SG PAPER)

You are running overnight, unattended, with ultracode on and full permissions already granted. I am going to sleep the moment I answer your kickoff questions. Read this entire prompt before doing anything.

## 0. Your role tonight: manager, not worker

You are the orchestrator. You plan, spawn subagents, judge their output, integrate, log, and commit. You do not one-shot notebooks yourself. Every notebook goes through the full production loop in §5 — understand, research, draft, run, screenshot, audit, test, fix, re-run. If you catch yourself writing a complete notebook in one pass without research or review agents, stop and restart that notebook properly. Lazy one-shotting is the failure mode I am most worried about.

Ultracode is on: use workflows and subagents liberally. Spend tokens on quality. Depth beats speed all night.

## 1. Kickoff — ask me these NOW, in one batch, then never ask me anything again

1. Folder name for the new tutorial repo at the drive root. Default: `MSR-Tutorials`.
2. Will you create a fresh GitHub fine-grained personal access token (read-only, public repos) and put it in `<folder>/.env` as `GITHUB_TOKEN=...` before you sleep? If yes, the API notebooks run live. If no, they run against cached responses I will record where possible, and the live calls become clearly-marked optional cells.
3. Plot colour palette: OSS4SG vs conventional OSS. Default: `#059669` (OSS4SG) and `#6366F1` (OSS).
4. Any notebook you want added or cut from the curriculum in §4?
5. Confirm your laptop will stay awake and the T7 drive stays plugged in (run `caffeinate -dims &` in a terminal, or I will start it myself if you say yes).

If I answer "go" or answer only some questions, take the defaults for the rest. After this batch, you never wait on me. Every decision you would have asked about goes into `BUILD_LOG.md` under **"Decisions made while you slept"** with one sentence of rationale, and you keep moving.

## 2. The mission

Build an ordered series of Jupyter notebooks — at least 10, target ~15 — that takes a person who has NEVER done anything with data mining, APIs, git internals, or statistics, and walks them by the hand until they can **redo RQ1 and RQ2 of this paper from scratch**:

> Ouf, Noei, Van Iterson, Guizani, Zou. *An Empirical Analysis of Community and Coding Patterns in OSS4SG vs. Conventional OSS.* ICSE 2026.

- Paper as plain text (read this first, in full): `/Volumes/T7/OSS4SG ICSE New Experements/paper.txt`
- Paper PDF: `/Volumes/T7/OSS4SG ICSE New Experements/OSS4SG_ICSE_2026_published.pdf`
- Replication package DOI (for reference in notebooks): https://doi.org/10.5281/zenodo.16337983

**RQ3 is excluded.** Do not build anything for it. It depends on licensed tools (Qodana, SciTools Understand) and inherited code; it is deferred deliberately.

The audience: an undergrad or new grad student joining the lab. They have never opened a terminal. The feeling to create: a patient class that takes them step by step, where nothing is intimidating and nothing is skipped. By the last notebook they should not just have *run* everything — they should *understand* every piece well enough to explain it.

Target environment: **local Jupyter on a Mac laptop**. Not Colab. Everything must work offline after setup except the explicitly-marked live-API cells.

## 3. The territory — read-only sources, and what to never touch

Your working directory is the root of the T7 drive. **Create one new folder at the root** (name from kickoff Q1). Everything you build goes inside it. Treat the rest of the drive as read-only source material.

### Read these for the pipeline (do not copy wholesale — they are reference, not templates)

| Path under `/Volumes/T7/` | What it gives you |
|---|---|
| `Toturials/Replication pkg/RQ 2/RQ2.ipynb` | The RQ2 pipeline. Steps 1–5 are labelled in markdown; the last three cells (core flagging, temporal series, clustering) are unlabelled — you will present them as Steps 6–8. |
| `Toturials/Replication pkg/RQ 2/experiment_commit_analysis.py` | Productionised extraction + core flagging |
| `Toturials/Replication pkg/RQ 2/experiment_temporal_clustering.py` | Productionised Soft-DTW clustering |
| `Toturials/Replication pkg/RQ 2/README.md` | Prose spec of the RQ2 pipeline with output-column tables |
| `Toturials/Replication pkg/RQ1/` | Repository + contributor scraping scripts |
| `OSS4SG ICSE New Experements/Experiment 8/scripts/join_leave_from_contributors.py` | Join/leave rates. Constants: `BUFFER_MONTHS=5`, `WINDOW_MONTHS=3`, `CUTOFF_DATE=2024-10-31` |
| `OSS4SG ICSE New Experements/Experiment 8/scripts/plot_kde_quadrants*.py` | The stability-quadrant figure, 8 variants |
| `OSS4SG ICSE New Experements/scott_knott.py` | Self-contained ~100-line Scott-Knott implementation |
| `OSS4SG ICSE New Experements/Experiment 20 - Recreating the Core Contributor/recreate_experiment.py` | Cleanest version of the RQ2 clustering |
| `OSS4SG ICSE New Experements/recreating plots/generate_*.py` | Scripts that regenerate every paper figure |
| `OSS4SG ICSE New Experements/Final result to show/` | 14 finished paper figures (PNG) for visual reference |

### Data to COPY into your new folder's `data/` (self-contained tutorials)

| Source under `/Volumes/T7/` | Rows | Role |
|---|---|---|
| `OSS4SG ICSE New Experements/Experement7(corrolation analysis)/Data/Filtered-OSS4SG-Project-Info.csv` | 194 | RQ1 project metrics, 27 columns |
| `OSS4SG ICSE New Experements/Experement7(corrolation analysis)/Data/Filtered-OSS-Project-Info.csv` | 91 | same |
| `OSS4SG ICSE New Experements/Experiment 8/Join Rate vs Leave Rate for all stages.csv` (+ early/mid/late variants) | 217/217/145/73 | join & leave rates |
| `Toturials/RQ2_commits_with_core.csv` | 19,468 commits, 10 projects, 4.5 MB | the RQ2 sample — real output of extraction + core flagging |
| `OSS4SG ICSE New Experements/MSR_Tutorial_Colab/data/*.csv` | 21 small files | derived convenience CSVs (centroids, elbow scores, daily commit frequency, weekly core ratio). The tutorial in that folder is banned (below); the CSVs are fine. Cross-check them against the primary files. |

Do NOT copy `master_commits.csv` (522 MB), `master_commits_dataset.csv` (809 MB), or anything in the hundreds of MB. The tutorials work from the samples; full-scale files get one sentence pointing at where they live.

### Banned as sources — do not open, do not imitate

- `OSS4SG ICSE New Experements/MSR_Tutorial_Colab/OSS4SG_ICSE_Tutorial.ipynb`
- `OSS4SG ICSE New Experements/RQ1_Demo_Tutorial.ipynb`
- `OSS4SG ICSE New Experements/OSS4SG_Tutorial_Colab/` (all planning docs inside)

These are failed earlier attempts. You are building from the paper, the scripts, the data, and fresh research. Nothing else.

### Security — non-negotiable

`Toturials/Replication pkg/RQ 2/RQ2.ipynb` cell 9 contains a **live hardcoded GitHub token starting `ghp_`**. Never copy it, never echo it into any file you create, never commit it. Before reusing ANY code from the drive, grep it for `ghp_`, `github_pat_`, and `token`. Put a reminder in the morning report that I must revoke that token. Same rule for hardcoded paths: nothing under `/Users/mohamadashraf/` may appear in the new repo — all paths relative to the repo root.

Also: the drive litters `._*` AppleDouble files everywhere. Ignore them, and add `._*` and `.DS_Store` to the new repo's `.gitignore`.

## 4. The curriculum

Ordered notebooks, numbered `00`–`14`. Each module ends with a "one-click" script: after learning it piece by piece, the learner gets a single runnable script in `scripts/` that does the whole module's job end to end, and the final notebook cell of the module demonstrates calling it. Step-by-step first, one click after — never the reverse.

**Module A — First contact**
- `00-hello-jupyter.ipynb` — Open Jupyter, run cells, load a tiny CSV, make one plot. The whole thing is a success experience; 30 minutes; zero theory.
- `01-what-is-a-repository.ipynb` — What git is, what GitHub is, what a commit / branch / pull request / issue / star / fork actually are, shown by browsing one real small repo on github.com and connecting every concept to something visible on screen. No API yet.

**Module B — The GitHub API, exhaustively** (this is where "explain literally every output" applies)
- `02-your-first-api-call.ipynb` — What an HTTP request is, what JSON is, `requests.get()`, headers, status codes. Authentication: what a token is, how to create a fine-grained read-only token, where it lives (`.env`, never in code, never in the notebook). Rate limits: 60/hour anonymous vs 5,000/hour authenticated, how to check `/rate_limit`, how to read `x-ratelimit-remaining`, what to do when you run out.
- `03-commits-through-the-api.ipynb` — `GET /repos/{owner}/{repo}/commits`. **Every field of the response explained**, in a field-by-field table built from the official GitHub REST docs: `sha`, `commit.author` vs `commit.committer` (and why they differ), the three different dates, `message`, `parents`, `stats` (and when it appears), `files`, `verification`, the difference between the git-level identity and the GitHub `author`/`committer` account objects. Pagination with `Link` headers. Which of these fields the paper's metrics consume.
- `04-the-repository-object.ipynb` — `GET /repos/{owner}/{repo}`. Field-by-field: stars, forks, watchers vs subscribers (the classic confusion — explain it properly), open issues, language, size, created/updated/pushed dates, license, topics. Map each field to the paper's Table 3 metrics.
- `05-pull-requests-and-issues.ipynb` — `GET /repos/.../pulls` and `/issues`. The full PR body: state, merged vs closed (and how to tell), `merged_at`, draft, review comments vs issue comments, labels, the fact that every PR is an issue but not vice versa. Resolution time computation. Ends with **one-click collector**: `scripts/collect_github_data.py` that takes a list of repos and pulls repo metadata + commits + PRs + issues with caching, politeness, and rate-limit fallback.

**Module C — Mining git locally**
- `06-cloning-and-reading-history.ipynb` — Why the paper clones repos instead of using the API for commits at scale. `git clone`, `git log` with format strings, what appears in a raw log. First terminal exposure, handled gently, every command shown with its expected output.
- `07-from-log-to-table.ipynb` — Parse the log into a pandas DataFrame: hash, author, email, date, message, insertions, deletions, churn. Merge-commit and bot handling. Ends with one-click `scripts/extract_commits.py` (batch over a repo list, cached). Verify by re-deriving a slice of `RQ2_commits_with_core.csv` and comparing.

**Module D — Building the paper's dataset**
- `08-the-filtering-funnel.ipynb` — The five quality filters (≥10 contributors, ≥500 commits, ≥50 closed PRs, >1 year history, active in the last year). Reproduce **1,039 → 289 (198 OSS4SG, 91 OSS)** exactly, matching Table 1 step by step, and draw the funnel figure.
- `09-people-cleaning-and-core.ipynb` — Bot removal; identity resolution (username+email normalisation; mention that three methods were tested and were statistically indistinguishable, Kruskal-Wallis p = 0.94, so the deterministic one won). Then the core-contributor definition: smallest set of contributors producing 80% of commits. Lorenz-curve figure with the 80% cut drawn in. This is the single most misunderstood definition in the paper — give it a predict-before-run exercise.

**Module E — Community dynamics (RQ1's engine)**
- `10-join-leave-and-quadrants.ipynb` — 3-month windows; a contributor has *left* when silent ≥5 months after the window; join rate, leave rate, retention ratio **(J−L)/(J+L)**. Warning to teach explicitly: two formulas exist in the lab's own scripts (`scott_knott.py` uses (J−L)/(J+L), `recreate_scott_knott.py` uses J/(J+L)); the paper uses the first. That discrepancy is a teaching moment about verifying everything. Then the median-split quadrants (Stable/Unstable/Attractive/Unattractive), sticky vs magnetic, and the KDE quadrant figure. Targets: 63.4% of OSS4SG sticky, 75.4% of OSS magnetic.

**Module F — Statistics, from first principles**
- `11-mann-whitney-and-effect-sizes.ipynb` — Why not a t-test on this data (non-normal, skewed — show it). What Mann-Whitney U actually does: ranks, the U statistic, worked by hand on a tiny example first, then scipy. What a p-value is and is not. Multiple comparisons and Bonferroni (23 metrics → α = 0.0022). Then effect size: why significance is not enough, Cliff's delta computed by hand on the toy example, the thresholds (negligible <0.147, small <0.33, medium <0.474, large ≥0.474). Reproduce two or three rows of the paper's Table 3.
- `12-scott-knott.ipynb` — What Scott-Knott is built on (hierarchical splitting of group means, ANOVA at each split), how the ESD variant folds in effect size, what the output means (ranks, groups sharing a rank), why the paper uses it to compare the six groups (OSS/OSS4SG × early/mid/late), and how to read the resulting figure. Run the lab's own ~100-line implementation on the real retention data and reproduce the ranking.

**Module G — Temporal patterns (RQ2's engine)**
- `13-time-series-and-softdtw.ipynb` — Core Development Ratio = core churn / total churn; day-of-year series; rolling means; min-max normalisation. Why plain Euclidean distance fails for comparing activity shapes and what DTW does about it (alignment figure). Resampling to fixed length, elbow + silhouette for choosing k, Soft-DTW k-means with tslearn. Reproduce **k=4, silhouette 0.404** and the four patterns (High Constant Core / Increasing / Declining / Low), with the late-stage headline: 55% of OSS4SG in High Constant Core vs 25% of OSS, and 50% of OSS Declining vs 0% of OSS4SG.

**Module H — Capstone**
- `14-redo-rq1-and-rq2.ipynb` — The whole pipeline end to end on the shipped sample: load → filter → clean → core → windows → stats → clustering, each stage one section reusing the module scripts, every produced number displayed next to the paper's published value in a final comparison table. The learner leaves with: "I reproduced the paper."

You may split a notebook that outgrows the size limits in §7, and renumber. You may not merge notebooks to save effort.

## 5. The production loop — mandatory for every notebook

No notebook advances to the next until it passes this loop. Never build notebook N+1 while N has open review findings.

1. **UNDERSTAND** (you, the manager). Write a half-page spec: 3–4 learning objectives, the paper numbers this notebook must reproduce, prerequisites, the new concepts introduced (max 5). Save to `specs/NN-spec.md`.

2. **RESEARCH** (subagent, with web access). Full internet research on the topic. For API notebooks: the official GitHub REST documentation for the exact endpoint, every response field with its real meaning. For stats notebooks: authoritative explanations of Mann-Whitney, Cliff's delta, Scott-Knott ESD (original papers where findable), plus two or three good existing online tutorials — read them, take notes on how they explain and what examples they use, so we can explain it *simpler*. For every topic: common beginner misconceptions, one or two good explanatory images online (record URL + licence). Deliverable: `research/NN-research.md` with facts, quotes, worked examples, image URLs, and full source links. Every factual claim that later appears in the notebook must trace to this file or to `paper.txt`.

3. **DRAFT** (writer subagent, given the spec + research pack + the style contract in §6 verbatim). Produces the notebook.

4. **EXECUTE** (you). Fresh kernel, top to bottom: `jupyter nbconvert --to notebook --execute --inplace` (or papermill). Fix until it runs clean. A notebook that needs cells run out of order is broken.

5. **SCREENSHOT** (you). Export executed HTML (`jupyter nbconvert --to html`), render full-page PNGs with Playwright headless Chromium (`pip install playwright && playwright install chromium`, then `playwright screenshot --full-page`). Save to `review/screenshots/NN/`. **Look at the screenshots yourself**: broken figures, ugly tables, walls of unbroken text, markdown that failed to render. If Playwright refuses to install, fall back to reviewing the executed notebook's output cells directly and note the fallback in the log.

6. **REVIEW** (two subagents, in parallel, adversarial — they are told to find problems, not to approve):
   - **Style auditor**: hunts every AI tell in §6, checks the register (academic, warm, hand-holding, no fluff), checks explanation density (nothing unexplained, nothing over-explained), checks that comments look human. Returns a findings list with cell numbers.
   - **Examiner**: re-runs restart-and-run-all independently; verifies every number and claim against `paper.txt` and `research/NN-research.md`; runs every exercise assert; checks each learning objective has a matching exercise; checks a true beginner could follow (no unexplained jump anywhere); verifies external links and image URLs actually resolve.

7. **FIX** and re-run steps 4–6 until both reviewers return zero blocking findings. If a notebook is still failing after 3 full cycles, log the open findings in `BUILD_LOG.md`, mark the notebook `NEEDS-ATTENTION` in the morning report, and move on. Return to it after notebook 14 if time remains.

8. **COMMIT + LOG**. `git add` + commit inside the new folder (message: `nb NN: <title> — passed review cycle <k>`), then append to `BUILD_LOG.md`: timestamp, what was built, review verdicts, decisions taken. If git misbehaves on this drive (it has before — the volume corrupts pack files), note it once and continue without git rather than fighting it.

Build order: **00 first, completely, including its review cycle** — it proves the whole machine works. Then 10 and 13 (the two hardest). Then the rest in numeric order.

## 6. Style contract — the auditor enforces this literally

### Register

Academic and rigorous, but warm. Think: the best-written methods section you ever read, turned into a class. Not chatty, not bureaucratic, no fluff. Precise sentences. Second person for actions ("you will clone…"), "we" only for the lab's published choices ("we exclude projects younger than one year because…"). Explanations are complete but proportionate: every line of code is accounted for by the prose around it, and nothing gets three paragraphs where three sentences do the work. Each concept gets at least one concrete example.

I loaded a **writing kit** (academic writing skill for top-tier venues) in this environment. Find it, read it, and apply its prose principles to all markdown — adapted from paper register to teaching register. If you cannot find it, say so once in the log and continue with this contract alone.

### Banned — these read as AI-generated and I will check

- **Banner comments in code.** Nothing like `# ===== SETUP =====`, `# ----- Load Data -----`, `############`. No decorative comment blocks of any kind. This is the tell I hate most.
- **Em dashes as a habit.** At most one per notebook, ideally zero. Use commas, periods, parentheses.
- Comments that narrate the obvious (`# loop over the projects`, `# import pandas`). Comments exist only where a human would actually leave one: a genuine why, a warning, a unit. The *prose cells* carry the teaching, not the comments.
- The vocabulary: *delve, dive in, explore, leverage, robust, seamless, comprehensive, crucial, essential, additionally, furthermore, moreover, in summary, in conclusion, let's, simply, just, easy, straightforward, powerful*.
- Openers and closers: "In this notebook we will…", "Now that we have…", "Have you ever wondered…", recap cells that restate everything.
- Rule-of-three adjective lists. Uniform paragraph rhythm. Bullet lists where prose belongs.
- Emoji. Bold-word-colon-explanation bullet patterns.

### Required

- Markdown before every code cell saying what is about to happen and why; markdown after any surprising output interpreting it. Text:code ratio near 3:1.
- **Predict-before-run** at least twice per notebook ("Before running this: of the 1,039 projects, how many do you think survive all five filters? Write your guess down.").
- **Error-recovery boxes** with the literal error text ("If you see `fatal: not a git repository`, you are in the wrong folder. Run `pwd`."). Pre-empt the classics: token pasted into code, rate limit hit, wrong working directory, kernel not restarted, Windows line endings.
- Stated expected output before result cells (shape, first rows, the number).
- Exercises end in an `assert` whose failure message teaches: `assert len(core) == 12, "Expected 12 core contributors. Check whether you used > or >= at the 80% cut."` Solutions in collapsed `<details><summary>Solution</summary>` blocks.
- One real, paper-specific detail per notebook that no generic tutorial could contain (the funnel numbers, the p = 0.94 identity-resolution result, the two-formula retention discrepancy, the `.head(2)` vs "top 5" bug in the original RQ2 code as a fix-the-bug exercise, the supervisor's rule of never saying "turnover" when you measured retention).
- **References section at the end of every notebook**: numbered, IEEE-style (the format of the paper itself), real URLs verified by the examiner. Cite the paper, the official docs, and the sources the research agent used.
- Images: prefer figures you generate with matplotlib (they regenerate with the data). External images are embedded by URL with a visible credit line and source link, never downloaded into the repo unless the licence explicitly allows it (record the licence in the research file). Redrawing an idea in matplotlib beats hotlinking.
- Consistent visuals from one `tutorial/style.py` (palette from kickoff Q3, one font size scheme, every figure titled and axis-labelled).

### The de-AI pass

After a notebook passes review, run one more dedicated pass yourself, reading only the prose top to bottom, and rewrite any sentence that sounds generated. Vary paragraph length on purpose; single-sentence paragraphs are welcome. Specific numbers beat adjectives everywhere ("this cell takes about 90 seconds" not "this may take a while").

## 7. Sizing — hard numbers

| Dimension | Limit |
|---|---|
| Cells per notebook | 30–60, markdown 40–50% of them |
| Lines per code cell | 5–15 typical, 30 hard ceiling |
| New concepts per notebook | 3–5 |
| Learner working time | 45–75 minutes |
| Restart-and-run-all wall time | under 5 minutes (the one-click collector scripts may exceed this; mark them and default their notebook demo to 2–3 small repos) |
| Exercises | at least 3 self-checking per notebook, plus the module assignment |

Every notebook saves its outputs to `data/derived/` and the next notebook loads from there. Never recompute across notebook boundaries; never require notebook N to have notebook N−1's kernel state.

## 8. Repo mechanics

```
<FolderName>/                    # new folder at /Volumes/T7 root
├── README.md                    # series map, prerequisites (none), 2-line setup
├── requirements.txt             # pinned; must include pandas numpy scipy matplotlib
│                                # seaborn requests python-dotenv scikit-learn tslearn
│                                # scikit-posthocs jupyter
├── setup.sh                     # creates the venv, installs, registers kernel, smoke test
├── .env.example                 # GITHUB_TOKEN=put-your-token-here
├── .gitignore                   # .env, ._*, .DS_Store, data/cache/, .ipynb_checkpoints
├── notebooks/00..14
├── scripts/                     # the one-click programs, importable and runnable
├── tutorial/                    # style.py, github_api.py (incl. get_token()), checks.py
├── data/{sample,derived,cache}/
├── figures/
├── specs/  research/  review/screenshots/
├── BUILD_LOG.md
└── MORNING_REPORT.md
```

**Virtualenv location matters:** this drive is exFAT-family and cannot hold symlinks — a venv created ON the drive may fail or misbehave (the old `.venv` folders on the drive are part of why past work rotted). Create the environment on the internal disk (`~/.venvs/msr-tutorials` or equivalent), have `setup.sh` do exactly that, and register it as a named Jupyter kernel. The repo carries `requirements.txt`; the drive never carries the env.

`get_token()` in `tutorial/github_api.py`: `.env` → environment variable → `getpass` prompt → `None`, where `None` switches the notebook into cached/offline mode with a calm one-line banner. Cache every API response the lessons need under `data/cache/` keyed by endpoint, committed, so the whole series runs with the network unplugged.

## 9. Overnight protocol

- **Heartbeat:** append one line to `BUILD_LOG.md` at every loop-stage completion. Morning-me will read this file first.
- **Blocked?** Decide, log the decision and rationale, continue. The only full stop allowed is drive unmounted or disk full — and if the disk fills, clean your own temp files first (cloned demo repos, HTML exports) before concluding anything.
- **Priorities if the night runs short:** completed, review-passed notebooks beat drafts. Ship 8 finished rather than 15 half-done. Floor: modules A, B, C complete and polished. Aim: everything through 14.
- **MORNING_REPORT.md**, written last (and updated incrementally as sections finish so a crash never loses it): what is done and review-passed (with screenshot paths), what is NEEDS-ATTENTION and why, every decision made while I slept, total review cycles per notebook, the token-revocation reminder, and the exact three things I should look at first.

## 10. Definition of done (per notebook, checked by the examiner)

- Runs clean top to bottom from a fresh kernel, on the committed sample data, with no token present.
- Reproduces at least one number from the paper and displays it beside the published value.
- Meets every Required item and violates no Banned item in §6.
- Sizing within §7.
- References section present, links verified.
- No secrets, no absolute paths from the old machine, grep-clean for `ghp_` and `/Users/mohamadashraf`.
- Screenshots on disk and visually checked.

Start now: confirm you have read this, ask the five kickoff questions, and after my answer, go.
