# BUILD LOG

Newest entries at the bottom. One line per completed loop stage.

## Decisions made while you slept

| # | Decision | Rationale |
|---|---|---|
| D01 | Folder name `MSR-Tutorials` | Kickoff default, you asked me to create it before answering. |
| D02 | Live API mode enabled | You supplied a token. Verified against `/rate_limit`: authenticated, 5,000 requests/hour. Every response the lessons need is still cached to `data/cache/` so the series runs offline. |
| D03 | Palette `#059669` OSS4SG / `#6366F1` OSS | Kickoff default. Locked in `tutorial/style.py`. |
| D04 | Curriculum 00-14 as written | Kickoff default, no additions or cuts. |
| D05 | `caffeinate -dims` started by me | Kickoff option, so the Mac does not sleep mid-build. |
| D06 | Python 3.13.7 for the environment, not 3.14.6 | 3.14 is the system default here but `tslearn` and `numba` have no wheels for it. 3.13 installed the whole stack and ran a Soft-DTW k-means end to end. |
| D07 | pandas pinned to 2.2.3, not 3.0.5 | pip resolved pandas 3.0 by default. pandas 3.0 changes copy-on-write and string dtype defaults, so every pandas tutorial and Stack Overflow answer a beginner finds would disagree with their kernel. 2.2.3 matches what the audience will read online. |
| D08 | Environment at `~/.venvs/msr-tutorials`, kernel `msr-tutorials` | The T7 drive is exFAT and cannot hold the symlinks a venv needs. `setup.sh` reproduces this on any machine. |
| D09 | `h5py` added to requirements | tslearn prints a warning on every import without it. A warning on line one of a beginner notebook reads as a broken install. |

## Data provenance, checked this session

Every row below was read from the file named, in this session, with the venv Python.

| Quantity | Value found | Source |
|---|---|---|
| `Filtered-OSS4SG-Project-Info.csv` rows | 193 (186 unique names, 7 duplicated) | `data/sample/Filtered-OSS4SG-Project-Info.csv` |
| `Filtered-OSS-Project-Info.csv` rows | 90 | `data/sample/Filtered-OSS-Project-Info.csv` |
| Combined filtered projects on disk | 283 | sum of the two files above |
| Paper's stated filtered total | 289 (198 OSS4SG + 91 OSS) | `paper.txt:213`, `paper.txt:256` |
| `RQ2_commits_with_core.csv` rows | 19,467 | `data/sample/RQ2_commits_with_core.csv` |
| `RQ2_commits_with_core.csv` projects | 4 (OpenRefine, free-programming-books, spinningup, the-book-of-secret-knowledge) | same file |
| `RQ2_commits_with_core.csv` insertions/deletions/churn | 0 on all 19,467 rows | same file |
| join/leave rows | all 217, early 217, mid 145, late 73 | `data/sample/join_leave_*.csv` |
| Silhouette score, K | 0.404, K = 4 | `paper.txt:721` |
| Sticky / magnetic headline | 63.4% OSS4SG sticky, 75.4% OSS magnetic | `paper.txt:575-577` |
| Bonferroni alpha | p < 0.0022 across 23 metrics | `paper.txt:274-275` |
| Cliff's delta thresholds | negligible <0.147, small <0.33, medium <0.474, large >=0.474 | `paper.txt:277-278` |
| Kruskal-Wallis identity resolution | p = 0.94 | `paper.txt:314` |
| Late-stage clusters | High Constant Core 55% OSS4SG vs 25% OSS; Declining 0% OSS4SG vs 50% OSS | `paper.txt:691-694` |

## Open discrepancies, carried into the morning report

| # | Discrepancy | Status |
|---|---|---|
| X01 | Brief says the RQ2 sample is 19,468 commits over 10 projects. On disk it is 19,467 rows over 4 projects. | Confirmed by direct read. |
| X02 | Brief says `Filtered-OSS4SG-Project-Info.csv` has 194 rows. On disk it has 193, of which 7 names are duplicated. | Confirmed by direct read. |
| X03 | Paper's filtered dataset is 289 projects. The two filtered CSVs on disk total 283. | Confirmed by direct read. |
| X04 | `insertions`, `deletions` and `churn` are zero on every row of the RQ2 sample, so Core Development Ratio cannot be computed from it as shipped. | Confirmed by direct read. Searching the drive for a source with real churn. |

## Timeline

