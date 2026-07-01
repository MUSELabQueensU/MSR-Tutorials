Source: /Volumes/T7/OSS4SG ICSE New Experements/OSS4SG_ICSE_2026_published.pdf
Page numbers below = PDF page index (the paper itself prints no page numbers in the body pages).

================================================================
TABLE 1 — PDF page 3
"Table 1: Number of Projects Removed by Each Filtering Criterion."
================================================================

Filtering Step                    | # Projects | # OSS4SG | # OSS
-----------------------------------|-----------|----------|------
Initial Dataset [26]               | 1,039     | 422      | 617
Removed: < 10 Contributors         | 517       | 122      | 395
Removed: < 500 Commits             | 131       | 37       | 94
Removed: < 50 Closed PRs           | 21        | 9        | 12
Removed: Inactive > 1 Year         | 81        | 56       | 25
Removed: Lifespan < 1 Year         | 0         | 0        | 0
Remaining (bold row in original)   | 289       | 198      | 91

Arithmetic check (computed by me from the cells above, not printed in the
table):
  # Projects:  1,039 - 517 - 131 - 21 - 81 - 0 = 289  -> matches "Remaining" 289. [derived]
  # OSS4SG:      422 - 122 -  37 -  9 - 56 - 0 = 198  -> matches "Remaining" 198. [derived]
  # OSS:         617 - 395 -  94 - 12 - 25 - 0 =  91  -> matches "Remaining"  91. [derived]

So yes: the per-step numbers sum correctly, 1,039 -> 289 (and 422->198, 617->91).
This also matches the prose on PDF page 2: "the final dataset includes a total
of 91 OSS and 198 OSS4SG projects."

The garbled fragment you had ("517 131 21 81 122 37 9 12 / 56 395 / 94 / 25 /
0 0 0") is the same digits as the real table, just with columns/rows
scrambled by the text extractor — the real table above is what's printed.

================================================================
TABLE 3 — PDF page 4
"Table 3: Mann–Whitney U Test Results for Project and Community Metrics,
with correlation cluster ID. We show statistically significant differences
(green cells), effect size (L/M/S), and (OSS4SG/OSS -1)."
Columns: ID | Metric | p-value | Effect Size | OSS4SG/OSS Ratio
================================================================

-- Popularity --
1 | Star Count                       | 0.00 | L | -0.80   [GREEN]
1 | Subscriber Count                 | 0.00 | L | -0.70   [GREEN]
1 | Fork Count                       | 0.00 | L | -0.76   [GREEN]

-- Community Composition --
0 | Contributor Count                | 0.58 | S | -0.45
0 | Core Contributor Count           | 0.00 | M |  1.80   [GREEN]

-- Contributions --
0 | Commit Count                     | 0.00 | M |  0.90   [GREEN]
3 | Open PR Count                    | 0.15 | S | -0.20
2 | Closed PR Count                  | 0.00 | M |  2.80   [GREEN]
0 | Merged PR Count                  | 0.15 | S |  0.15
3 | Open Issue Count                 | 0.11 | S |  0.10
2 | Closed Issue Count               | 0.00 | S |  2.00   [GREEN]
0 | Average PR Resolution Time       | 0.00 | S | -0.31   [GREEN]

-- Readability --
0 | Average Commit Message Length    | 0.00 | S |  0.50   [GREEN]
5 | Comment Line Count               | 0.98 | S | -0.42
5 | Comment Character Count          | 0.57 | S |  0.92
0 | Comment-to-Code Ratio            | 0.07 | S |  0.78
0 | Code-to-Comment Character Ratio  | 0.60 | S | -0.30

-- Project Size --
4 | Total Lines of Code              | 0.34 | S | -0.01
4 | Non-Comment Line Count           | 0.31 | S |  0.16
4 | Total Character Count            | 0.19 | S |  0.18
4 | Code Character Count             | 0.17 | S |  0.31
0 | README Character Count           | 0.29 | S | -0.35
4 | Repository Size (MB)             | 0.00 | S | -0.08   [GREEN]

Green-shaded rows (statistically significant, as rendered): exactly the 10
rows marked [GREEN] above — every row whose printed p-value is "0.00":
Star Count, Subscriber Count, Fork Count, Core Contributor Count, Commit
Count, Closed PR Count, Closed Issue Count, Average PR Resolution Time,
Average Commit Message Length, Repository Size (MB). All other rows (p-value
> 0.00 as printed) are unshaded/white in the rendering.

Note: the "ID" column is a separate color-coding (correlation-cluster
membership, IDs 1–5, described in the text as "colour-coded IDs"), distinct
from the green significance shading. ID 0 = not part of any correlated
cluster.

================================================================
TABLE 4 — PDF page 8
"Table 4: Core Contributor Activity Patterns disaggregated by Project
Stage."
================================================================

Cluster                  | Early OSS | Early OSS4SG | Mid OSS | Mid OSS4SG | Late OSS | Late OSS4SG
--------------------------|-----------|--------------|---------|------------|----------|------------
Low Core Activity         | 26%       | 10%          | 34%     | 27%        | 17%      | 20%
Increasing Core Activity  | 18%       | 18%          | 6%      | 11%        | 8%       | 25%
High Constant Core        | 33%*      | 45%*         | 41%*    | 37%*       | 25%      | 55%*
Declining Core Activity   | 23%       | 27%          | 19%     | 25%        | 50%*     | 0%*

* = printed in bold in the table. The bold cells are exactly the modal
(highest-%) cluster in each of the 6 columns: High Constant Core is bold in
5 of 6 columns, except Late-OSS, where Declining Core Activity (50%) is the
modal cluster and is bold instead of High Constant Core (25%, not bold).

Column sums (computed by me from the printed cells, not printed in table):
  Early OSS:    26+18+33+23 = 100%  [derived]
  Early OSS4SG: 10+18+45+27 = 100%  [derived]
  Mid OSS:      34+6+41+19  = 100%  [derived]
  Mid OSS4SG:   27+11+37+25 = 100%  [derived]
  Late OSS:     17+8+25+50  = 100%  [derived]
  Late OSS4SG:  20+25+55+0  = 100%  [derived]
All six stage columns sum to 100%.

DISCREPANCY TO FLAG: the prose on the same page (PDF p.8) says "45% of
OSS4SG projects already exhibit strong High Constant Core engagement,
whereas 27% of OSS projects instead remain in Low Core Activity (Cluster
0), double the 11% in OSS4SG." The table's actual Early-stage Low Core
Activity cells are 26% (OSS) and 10% (OSS4SG), not 27%/11% as the prose
states. Table and prose disagree by 1 point on both numbers — flagging per
your rule, not reconciling it myself.

================================================================
FIGURE CAPTIONS (exact, as printed)
================================================================

Figure 1 (PDF p.5): "Time-series comparison of join and leave rates for
OSS4SG and conventional OSS projects. The background color indicates
early, mid, and late stages."

Figure 2 (PDF p.6): "Scott-Knott clusters Comparison of retention ratios
between OSS4SG and conventional OSS projects."

Figure 3 (PDF p.6): "Visualization of the four quadrants classification
using median splits of the join and leave rates in OSS4SG and OSS
projects. Kernel density estimation (KDE) [56] is used to represent
project distributions, where darker regions indicate higher project
density."

Figure 4 (PDF p.7): "Commit frequency plots showing time-series
comparisons between OSS4SG and conventional OSS for core and casual
contributors."

Figure 5 (PDF p.7): "Annual pattern of core developer contribution ratio
(code churn)."

Figure 6 (PDF p.7): "Clusters of core contributor behavior in OSS and
OSS4SG projects and the elbow curve."

================================================================
OTHER EXACT VALUES / SENTENCES REQUESTED
================================================================

Silhouette score / K (PDF p.8, section 5.3.2): "Our clustering achieved a
Silhouette score of 0.404 with K = 4, which measures how well our data
points fit into their assigned clusters."

Core contributor 80/20 definition (PDF p.7, section 5.2.1): "Following the
80/20 rule commonly used in prior work [13], we classified the top 20% of
a project's contributors who were responsible for 80% of its total
commits as core contributors. All other contributors for that project
were labelled as casual."

Bonferroni correction (PDF p.3, section 4.2.2): "To account for multiple
comparisons across 23 metrics, we apply Bonferroni correction, setting our
significance threshold at p < 0.0022." — corrects for 23 metrics, alpha =
0.0022.

Cliff's delta thresholds (PDF p.3, same paragraph): "We complement
significance testing with Cliff's δ [31] to measure effect sizes:
negligible (|δ| < 0.147), small (0.147 ≤ |δ| < 0.33), medium (0.33 ≤ |δ| <
0.474), and large (|δ| ≥ 0.474)."
