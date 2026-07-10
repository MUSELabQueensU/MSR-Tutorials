# Research Pack 09 — People Cleaning and Core Contributors

For `09-people-cleaning-and-core.ipynb`. Covers: the 80/20 rule and its origin, the core-contributor
definition and the two incompatible readings of the paper's own sentence, the Lorenz curve and Gini
coefficient, a brief pointer to bot removal/identity resolution (depth lives in Pack 07), the
Kruskal-Wallis test and what `p = 0.94` does and does not mean, and beginner misconceptions.

## How this pack was built

Primary sources fetched and read directly in this session: the actual PDF of Ferreira, Silva, and
Valente (2020) — the paper the OSS4SG paper cites for the 80/20 rule — read via its authors' own
homepage; the actual PDF of Mockus, Fielding, and Herbsleb's Apache/Mozilla study; Crowston and
Howison's First Monday paper (HTML, fetched directly); the Kruskal-Wallis entry in the NIST/SEMATECH
e-Handbook of Statistical Methods; Altman and Bland's BMJ statistics note on absence of evidence; and
`/Volumes/T7/OSS4SG ICSE New Experements/paper.txt`, the plain-text extraction of the paper this
tutorial series reproduces. Every URL below was checked with `curl -o /dev/null -w "%{http_code}"` in
this session (2026-07-27) and returned `200` unless noted otherwise. Verbatim quotes were read directly
off rendered PDF page images (via the Read tool's PDF support) or off fetched HTML/text, not typed from
memory.

---

## 1. The 80/20 rule: origin, and its specific use for core developers

### 1.1 Where "80/20" comes from

The name traces to Vilfredo Pareto, who in the 1890s observed that a small share of the population of
Italy held most of the land — the observation that gives the "Pareto principle" its name. The rule of
thumb was later generalized and popularized under the "80/20" label by the quality-management
consultant Joseph Juran, who read Pareto's work and argued the same lopsided pattern — a "vital few"
causes producing most of the effect — recurs across unrelated domains, not just economics:

> "Dr. Joseph Juran was the first to point out that what Pareto and others had observed was a
> 'universal' principle — one that applied in an astounding variety of situations, not just economic
> activity, and appeared to hold without exception in problems of quality."
— Juran Institute, "A Guide to the Pareto Principle (80/20 Rule) & Pareto Analysis,"
https://www.juran.com/blog/a-guide-to-the-pareto-principle-80-20-rule-pareto-analysis/ (verified 200,
2026-07-27)

Caveat for the notebook: this is a history-of-the-idea fact, not a software-engineering finding. Treat
it as useful framing (the name "80/20" predates OSS mining by a century), not as a citation for the
core-contributor definition itself — that citation is Ferreira et al. 2020, next.

### 1.2 Ferreira, Silva, and Valente (2020) — the paper the OSS4SG paper cites for "80/20"

**Real citation, verified by reading the paper directly:**

> Fabio Ferreira, Luciana Lourdes Silva, and Marco Tulio Valente. 2020. "Turnover in Open-Source
> Projects: The Case of Core Developers." In *Proceedings of the XXXIV Brazilian Symposium on Software
> Engineering (SBES '20)*, October 19–23, 2020, Brazil. ACM, New York, NY, USA, 10 pages.
> https://doi.org/10.1145/3422392.3422433

PDF fetched directly from the authors' own site: https://homepages.dcc.ufmg.br/~mtov/pub/2020-sbes.pdf
(verified 200). DOI page: https://doi.org/10.1145/3422392.3422433.

**How Ferreira et al. actually define core developers — quoted verbatim from Section 2.1 of the paper
(p. 2):**

> "Large OSS projects have hundreds of contributors, but they usually rely on a few ones to survive,
> which are called *core developers* [9, 10]. Core developers are responsible for the most important
> tasks in a project, such as design, implementation, and maintenance. Essentially, they manage and
> guide software evolution. In this paper, we use a Commit-Based Heuristic [7], which is commonly used
> to detect core developers [6, 11]. Particularly, we adopt a variation of this heuristic to define the
> core team of a project. Initially, both heuristics [6, 7] compute the number of commits for each
> developer and then select the set of contributors who produce 80% of the total number of commits.
> Further, the customized heuristic [6, 7] discards, from the contributors set identified in the
> previous step, contributors who have less than 5% of the overall amount of commits."

This is the load-bearing fact for this notebook. **Ferreira et al.'s own operational definition has no
"top 20% of contributors" clause anywhere.** It is a pure cumulative-commit-share rule: sort
contributors by commit count descending, walk down the list adding contributors until the running total
reaches 80% of all commits, then drop from that set anyone individually below 5% of total commits (a
second filter, not part of the 80% cut itself). This is the "smallest prefix reaching 80%" reading, not
"top 20% by headcount" — see §2 below, where this fact does the actual work.

Ferreira et al.'s own dataset: 174 FLOSS projects, median 280.5 contributors per project (from the
paper's Threats to Validity section, p. 9: "hundreds of developers (the median number is 280.5
developers)").

**The papers Ferreira et al. themselves cite for this heuristic**, read from their reference list
(p. 10 of the PDF):

- [7] Mitchell Joblin, Sven Apel, Claus Hunsen, and Wolfgang Mauerer. 2017. "Classifying Developers into
  Core and Peripheral: An Empirical Study on Count and Network Metrics." In *Proceedings of the 39th
  International Conference on Software Engineering (ICSE '17)*, 164–174.
  https://doi.org/10.1109/ICSE.2017.23 (DOI resolves, HTTP 202 on redirect check, 2026-07-27; ACM DL
  abstract page itself returned 403 to an automated fetch — common for paywalled ACM pages, not a sign
  the paper doesn't exist. Citation details cross-confirmed via web search against the ICSE 2017
  proceedings table of contents.)
- [8] Antonio Terceiro, Luiz Romário Rios, and Christina Chavez. 2010. "An Empirical Study on the
  Structural Complexity Introduced by Core and Peripheral Developers in Free Software Projects." In
  *Proceedings of the 24th Brazilian Symposium on Software Engineering (SBES 2010)*, 21–29.
- [11] Gregorio Robles, Jesus M. Gonzalez-Barahona, and Israel Herraiz. 2009. "Evolution of the Core
  Team of Developers in Libre Software Projects." In *Proceedings of the 6th IEEE International Working
  Conference on Mining Software Repositories (MSR)*, 167–170.

**This resolves item 6 of this section's brief directly: Joblin, Apel, Hunsen, and Mauerer (2017) is a
paper that compares alternative ways of classifying core vs. peripheral developers** — its title says so
plainly ("count and network metrics"), and it is exactly the paper Ferreira et al. point to for the
question "is a commit-count threshold the right way to find the core team, or should you use the
project's collaboration network instead?" It was not possible in this session to fetch the full text of
the Joblin et al. paper itself (dl.acm.org returned 403 to automated fetch, and the IEEE-hosted copy was
not located); the citation above is confirmed correct — title, venue, year, page range — via the ICSE
2017 proceedings listing and multiple independent secondary sources, but no verbatim quote from its body
is included here. If a direct quote from Joblin et al. is needed for the notebook, that full-text fetch
is still open.

### 1.3 Mockus, Fielding, and Herbsleb — the classic Apache/Mozilla study

**Real citation, verified by reading the paper directly** (fetched from https://mockus.us/papers/mozilla.pdf, the authors' own draft, verified 200):

> Audris Mockus, Roy T. Fielding, and James D. Herbsleb. 2002. "Two Case Studies of Open Source Software
> Development: Apache and Mozilla." *ACM Transactions on Software Engineering and Methodology (TOSEM)*
> 11, 3 (2002), 309–346. https://doi.org/10.1145/567793.567795

**Exact numbers, quoted verbatim from the paper's own results section (p. 15 of the PDF, §3.2.1–3.2.2):**

> "The participation in Apache development overall was quite wide, with almost 400 individuals
> contributing code that was incorporated into a comparatively small product."

> "Figure 1 shows that the top 15 developers contributed more than 83% of the MRs and deltas, 88% of
> added lines and 91% of deleted lines."

The paper's own Table 1 gives the exact count behind "almost 400": **388 developers** contributed to
Apache over the 3-year period studied (each of the two statistical samples compared in the paper "contained
388 observations"). So the precise, source-verified numbers are: **388 total contributors, of whom the
top 15 (about 3.9% of contributors) wrote 88% of the added lines** (83% of modification requests and
deltas, 91% of deleted lines). "Almost 400" is the paper's own rounding of 388, not a separate estimate.

Worth noting for the notebook, because it is easy to over-read: the paper does **not** say the "core"
was defined as *whoever produces 80% of code* the way Ferreira et al. later would. Mockus et al. instead
report that Apache's own governance structure (the "Apache Group") happened to have about 15 actively
engaged members during the period studied — quoted verbatim (p. 8):

> "The 'core developers' in any period include both the subset of AG that are active in development
> (usually 4-6 in any given week) and the developers who are on the cusp of being nominated (usually
> 2-3). That's why the 'core' appears as 15 people during the period studied."

So in this specific paper, "15" is an empirical headcount that happened to emerge from Apache's own
nomination process, not a percentage-of-contributors threshold applied after the fact — a useful
contrast with Ferreira et al.'s later, purely commit-count-driven rule. Both are legitimate ways to
answer "who is core," and they can (and in general do) disagree, which is exactly the point this
notebook is built to teach.

### 1.4 Crowston and Howison — OSS social structure

**Real citation, verified by fetching the paper directly** (First Monday, HTML, verified 200):

> Kevin Crowston and James Howison. 2005. "The Social Structure of Free and Open Source Software
> Development." *First Monday* 10, 2 (7 February 2005). https://doi.org/10.5210/fm.v10i2.1207
> https://firstmonday.org/ojs/index.php/fm/article/view/1207

**Abstract, quoted verbatim** (this is the paper's central, and somewhat counter-intuitive, finding —
it pushes back against assuming all FLOSS projects share one social shape):

> "We examined 120 project teams from SourceForge, representing a wide range of FLOSS project types,
> for their communications centralization as revealed in the interactions in the bug tracking system.
> We found that FLOSS development teams vary widely in their communications centralization, from
> projects completely centered on one developer to projects that are highly decentralized and exhibit a
> distributed pattern of conversation between developers and active users. We suggest, therefore, that
> it is wrong to assume that FLOSS projects are distinguished by a particular social structure merely
> because they are FLOSS."

The paper also states the "onion model" that core/periphery language usually invokes, quoted from the
body of the paper:

> "At the center of the onion are the core developers, who contribute most of the code and oversee the
> design and evolution of the project. In the next ring out are the co–developers who submit patches
> which are reviewed and checked in by core developers."

Teaching point for the notebook: Crowston and Howison's finding is that this onion shape is an
*expectation*, not a universal fact — actual FLOSS projects range from one-person-centered to highly
decentralized. That is a useful caution against treating "core vs. periphery" as a fixed property of all
open-source projects rather than something you have to measure per project, which is exactly what
notebook 09 has the learner do.

### 1.5 A paper that critiques/compares alternative core-developer definitions

Item 1's fourth bullet ("any paper that critiques the 80/20 core definition or compares alternatives")
is answered directly by §1.2 above: **Joblin, Apel, Hunsen, and Mauerer (2017), "Classifying Developers
into Core and Peripheral: An Empirical Study on Count and Network Metrics," ICSE 2017, pp. 164–174**
(https://doi.org/10.1109/ICSE.2017.23) is precisely this paper — it empirically compares commit-count
("count") metrics against collaboration-network ("network") metrics for the same classification task,
and it is the paper Ferreira et al. themselves point to as the origin of the count-based heuristic they
then customize. No separate, independent critique paper was found beyond this one and the general
caution in Crowston and Howison (§1.4) that no single structural model fits every project; if the
notebook wants a second independent comparison, that search is still open — say so rather than
inventing a citation.

---

## 2. The two incompatible readings of the same sentence

The OSS4SG paper states, verbatim (`paper.txt:616-618`, PDF p. 7):

> "Following the 80/20 rule commonly used in prior work [13], we classified the top 20% of a project's
> contributors who were responsible for 80% of its total commits as core contributors."

Read literally, this sentence names **two separate selection rules** and treats them as if they always
pick the same people:

1. **Top 20% by headcount**: rank contributors by commits, keep the top fifth of *people*, regardless of
   how much of the project's total commit volume that fifth actually represents.
2. **Smallest prefix reaching 80% of commits**: rank contributors by commits, keep adding people from the
   top down until the *running total of commits* — not the running count of people — reaches 80% of the
   project's total, then stop.

**These two rules coincide only for one very specific distribution shape.** If exactly the top 20% of
contributors, by headcount, happen to have produced exactly 80% of the commits, both readings agree. For
any other shape of the contribution distribution, they will not name the same set of people, and in
general they will not even name the same *number* of people.

### Why they diverge — for a beginner

Think of it as two different stopping rules for the same walk down a sorted list of contributors from
most-to-least productive. Rule 1 stops after a fixed *number of steps* (one-fifth of the list, no matter
what). Rule 2 stops when a running *sum* crosses a fixed target (80% of total commits, no matter how
many steps that takes). Nothing forces these two stopping points to land on the same contributor unless
the underlying data is arranged so that they must — which is exactly the special case called an "exact
Pareto" distribution, where the top-fraction-p-of-people-hold-fraction-q-of-the-resource relationship
holds at precisely p = 0.2, q = 0.8, and nowhere else on the curve. Real commit distributions are not
drawn to satisfy that constraint; they are usually far more skewed than 80/20 at the very top (a handful
of contributors typically account for much more than 80% of commits) and then trail off in a long tail
of one-or-two-commit contributors. The worked example in §3.4 makes this concrete with numbers.

### Which reading the literature — and the lab's own code — actually implements

Ferreira et al.'s own definition, quoted in full in §1.2 above, is unambiguously **Rule 2 only**: "select
the set of contributors who produce 80% of the total number of commits." There is no headcount cap
anywhere in their text. The OSS4SG paper's own production code implements the identical rule
(`experiment_commit_analysis.py:267-276`, per `specs/09-spec.md`): sort contributors by commit count
descending, walk down adding contributors while the running total is below 80% of the project's total,
stop. No 20% headcount ceiling is applied anywhere in that function either.

So the paper's own cited source (Ferreira et al.) and the paper's own code agree with each other on Rule
2, and both disagree with the paper's own prose, which names Rule 1 as well ("the top 20% of a
project's contributors"). No source found in this session treats "top 20% of contributors" and "smallest
set producing 80% of commits" as generally interchangeable statements; every primary source that defines
the heuristic precisely (Ferreira et al. 2020, and by extension Joblin et al. 2017 and Terceiro et al.
2010 that it builds on) states only the cumulative-commit-share version. The "top 20%" clause in the
OSS4SG paper's sentence appears to be an imprecise gloss on Rule 2, not a second, independently applied
constraint — but this is a case where the paper's own text is internally inconsistent, and per the
project's own honesty standard (see `README.md`), the notebook should say so rather than silently pick
the reading that happens to make the numbers work.

### The boundary detail

Both the paper's code and Ferreira et al.'s prose describe the cut as "reach 80%," which leaves open
whether the contributor whose addition first pushes the cumulative total to or past 80% is included or
excluded. The lab's implementation (per `specs/09-spec.md`) tests `cumulative < threshold` *before*
adding each contributor, which means the contributor who crosses the 80% line is included, and the
resulting core set's true commit share is whatever that inclusive prefix sums to — typically slightly
*more* than 80%, not exactly 80%. This is visible directly in the worked example in §3.4, where the
prefix that "reaches 80%" actually covers 81.7% of commits, because the fifth contributor's commits push
the cumulative total past the 80% line rather than landing exactly on it.

---

## 3. The Lorenz curve and the Gini coefficient

### 3.1 Official/authoritative definitions

**Lorenz curve**, from the World Bank's own indicator metadata for the Gini index (verified 200,
https://esgdata.worldbank.org/data/indicators?lang=en&ind=SI.POV.GINI):

> "The Gini index measures the extent to which the distribution of income (or, in some cases,
> consumption expenditure) among individuals or households within an economy deviates from a perfectly
> equal distribution. A Lorenz curve plots the cumulative percentages of total income received against
> the cumulative number of recipients, starting with the poorest individual or household."

The curve was introduced by the American economist Max O. Lorenz:

> Max O. Lorenz. 1905. "Methods of Measuring the Concentration of Wealth." *Publications of the American
> Statistical Association* 9, 70 (June 1905), 209–219.

(This 1905 paper is behind a JSTOR paywall; its existence and bibliographic details are well established
via standard references including the World Bank Gini methodology page and Wikipedia's Lorenz curve
entry, https://en.wikipedia.org/wiki/Lorenz_curve, verified 200. The original full text was not fetched
in this session — flagging this rather than inventing a quote from the original 1905 article.)

**Gini coefficient**, introduced by the Italian statistician Corrado Gini in 1912 as a single-number
summary of the Lorenz curve's shape. World Bank definition (same source as above):

> "The Gini index measures the area between the Lorenz curve and a hypothetical line of absolute
> equality, expressed as a percentage of the maximum area under the line. A Gini index of 0 represents
> perfect equality, while an index of 100 implies perfect inequality."

For our purposes (fractions rather than the World Bank's 0–100 scale): **Gini = 0** means every
contributor made the same number of commits (the Lorenz curve is the straight diagonal "line of
equality"); **Gini = 1** means one contributor made every commit (maximal concentration).

### 3.2 Why the Lorenz curve is the right picture for the 80% cut

The Lorenz curve plots, on the x-axis, the cumulative share of *contributors* (ordered from most to
least productive) and, on the y-axis, the cumulative share of *commits* those contributors account for.
The 80%-of-commits cut is literally a horizontal line at y = 0.80 on this exact plot: draw the horizontal
line, find where it crosses the curve, and drop straight down to read off how many contributors (and
what fraction of the headcount) that requires. The "top 20% of contributors" reading is, symmetrically,
a vertical line at x = 0.20. Drawing both lines on the same axes is what makes the divergence between
the two readings from §2 visually undeniable — the two lines only meet the curve at the same point when
the curve happens to pass through (0.20, 0.80) exactly.

### 3.3 The standard formula used to compute Gini from discrete data

For n contributors with commit counts $x_1 \le x_2 \le \dots \le x_n$ sorted **ascending**, and total
commits $T = \sum x_i$:

$$G = \frac{2\sum_{i=1}^{n} i\,x_i}{n\,T} - \frac{n+1}{n}$$

This is the standard "rank-sum" computational form of the Gini coefficient for a finite sample (used,
for example, by widely used statistical packages such as R's `ineq` package and reproduced in standard
references, e.g. Wikipedia's Gini coefficient entry, https://en.wikipedia.org/wiki/Gini_coefficient,
verified 200). It is algebraically equivalent to the more intuitive "mean absolute difference" form,
$G = \dfrac{\sum_i\sum_j |x_i - x_j|}{2n^2\bar{x}}$, which directly encodes "the average absolute gap
between every pair of contributors' commit counts, relative to twice the mean." Both forms were computed
independently against the worked example below and agreed exactly — see §3.4.

### 3.4 A clean worked example with 10 contributors [derived]

Ten contributors, commit counts already sorted from most to least productive:

| Rank | Contributor | Commits | Cumulative commits | Cumulative share |
|---|---|---|---|---|
| 1 | A | 40 | 40 | 33.3% |
| 2 | B | 25 | 65 | 54.2% |
| 3 | C | 15 | 80 | 66.7% |
| 4 | D | 10 | 90 | 75.0% |
| 5 | E | 8 | 98 | 81.7% |
| 6 | F | 7 | 105 | 87.5% |
| 7 | G | 5 | 110 | 91.7% |
| 8 | H | 4 | 114 | 95.0% |
| 9 | I | 3 | 117 | 97.5% |
| 10 | J | 3 | 120 | 100.0% |

Total commits: 120. The 80% target is 0.80 × 120 = 96 commits.

**Rule 2 — smallest prefix reaching 80% of commits (Ferreira et al.'s actual rule, and the paper's own
code):** after 4 contributors the cumulative total is 90 (75.0%, still short); after 5 contributors it
is 98 (81.7%, past the line). So the core set under this rule has **5 contributors** (A–E), covering
**81.7%** of all commits — not exactly 80%, because of the boundary behavior described in §2.

**Rule 1 — top 20% of contributors by headcount (the other half of the paper's sentence):** 20% of 10
contributors is 2 people. The top 2 contributors (A, B) together account for only **54.2%** of commits —
nowhere near 80%.

This is the divergence from §2 made concrete: on this project, "smallest set reaching 80% of commits"
flags 5 people; "top 20% of contributors" flags 2 people who together are responsible for barely more
than half the project's commits. The two readings of the paper's sentence are not interchangeable
paraphrases of the same idea — they are different rules that happen to agree only when the underlying
distribution is shaped just right.

**Gini coefficient for this example [derived, cross-checked two ways]:** applying the rank-sum formula
from §3.3 to the same ten values (sorted ascending: 3, 3, 4, 5, 7, 8, 10, 15, 25, 40) gives
**G = 0.465**. The independent mean-absolute-difference formula, computed on the same data, gives the
identical result (0.465), which is the expected cross-check since the two formulas are algebraically
equivalent. For reference, real-world commit distributions in OSS projects are typically far more
concentrated than this toy example — Ginis above 0.8 are common — which is exactly why the 80% cut
usually keeps a small minority of contributors, not close to half.

---

## 4. Bot removal and identity resolution — brief here, depth in Pack 07

The OSS4SG paper's own identity-resolution paragraph (`paper.txt:296-317`) is worth quoting exactly as
it exists in the extraction the lab is working from, because the raw text-extraction is visibly jumbled
— lines from a sidebar or margin note ("(commit timestamps).") have been interleaved into the middle of
the main sentence by whatever PDF-to-text process produced `paper.txt`. This is a property of the source
file, not of this research pack, and the notebook should not silently "clean it up" without flagging
that it did so. Quoted verbatim, exactly as it appears on those lines:

> "...is that developers can commit under multiple identities. To address this, we evaluate three
> established identity resolution methods. First, we apply email-based matching, which merges
> contributors sharing identical emails. Second, we use username and email normalization pairs by
> tested following Zhu and Wei [60] which creates identifier combining normalized emails and usernames.
> Third, we a machine learning approach following Amreen et al. [5], which measures pair similarity
> using usernames, emails, and com- (commit mit fingerprints three methods achieve statistically
> comparable timestamps). patterns, file modifications, and activity All performance in our dataset
> (Kruskal-Wallis test [48], p = 0.94), re- instances by ducing duplicate email normalization approach
> duplicates, such as contributors 9-11%. We because using adopt the username it correctly identifies
> both institutional and and true per- sonal email domains, and maintains deterministic and
> interpretable behavior."

Reconstructing the evident intended meaning (not a verbatim quote — a paraphrase built from the
scrambled fragments above, for the notebook's own prose, clearly separated from the quote): the paper
compares three identity-resolution methods — (1) exact email matching, (2) username/email normalization
following Zhu and Wei [60], and (3) a machine-learning pairwise-similarity approach following Amreen et
al. [5] using usernames, emails, commit-message fingerprints, file-modification patterns, and activity
timestamps — and reports that all three achieve statistically comparable performance on their dataset
(Kruskal-Wallis test, p = 0.94), with the email-normalization approach reducing duplicate identities by
9–11%. The paper adopts the username/email normalization method because it is deterministic and
interpretable and correctly identifies both institutional and personal email domains.

Full citations for the two methods, read directly from the paper's own reference list:

> [60] Jiaxin Zhu and Jun Wei. 2019. "An empirical study of multiple names and email addresses in oss
> version control repositories." In *2019 IEEE/ACM 16th International Conference on Mining Software
> Repositories (MSR)*. IEEE, 409–420.

> [5] Sadika Amreen, Audris Mockus, Russell Zaretzki, Christopher Bogart, and Yuxia Zhang. 2020. "ALFAA:
> Active Learning Fingerprint based Anti-Aliasing for correcting developer identity errors in version
> control systems." *Empirical Software Engineering* 25, 2 (2020), 1136–1167.
> https://doi.org/10.1007/s10664-019-09786-7

Full depth on bot detection and identity resolution belongs to Pack 07 (`from-log-to-table.ipynb`'s
research pack) — this notebook only needs enough to state which method the paper adopted and why, before
moving on to the core-contributor definition, which is its actual subject.

---

## 5. The Kruskal-Wallis test, and what `p = 0.94` does and does not mean

### 5.1 What the test is

**Real citation:**

> William H. Kruskal and W. Allen Wallis. 1952. "Use of Ranks in One-Criterion Variance Analysis."
> *Journal of the American Statistical Association* 47, 260 (1952), 583–621.
> https://doi.org/10.1080/01621459.1952.10483441

**Authoritative modern description**, from the NIST/SEMATECH e-Handbook of Statistical Methods, quoted
verbatim (fetched directly, https://www.itl.nist.gov/div898/handbook/prc/section4/prc41.htm, verified
200):

> "A nonparametric test for comparing population medians by Kruskal and Wallis... The null hypothesis
> [is] that k samples from possibly different populations actually originate from similar populations,
> at least as far as their central tendencies, or medians, are concerned."

In plain terms: the test asks whether three or more independent groups look like they were drawn from
the same underlying distribution, based purely on the ranks of the combined data (it never touches the
raw numeric values, which is what makes it "nonparametric" — it does not require the groups to be
normally distributed). It generalizes the two-sample Mann-Whitney U test (Pack 11) to more than two
groups.

### 5.2 A citation error worth flagging in the paper itself

The OSS4SG paper cites reference "[48]" for the Kruskal-Wallis test (`paper.txt:314`: "Kruskal-Wallis
test [48], p = 0.94"). Reading the paper's own bibliography (`paper.txt:1246-1247`), reference [48] is:

> "[48] Charles Spearman. 1961. '"General Intelligence" Objectively Determined and Measured.' (1961)."

That is not a Kruskal-Wallis citation at all — it is Charles Spearman's classic paper on general
intelligence (the same paper the field cites for the Spearman rank-correlation method). The paper does,
in fact, use reference [48] *correctly* elsewhere, for Spearman correlation: "we apply Spearman rank
hierarchical clustering [48] with a correlation threshold of 0.7" (`paper.txt:281-282`). It appears the
same citation key was reused for two different statistical methods by mistake — the Kruskal-Wallis test
result at line 314 has no correct citation anywhere in the paper's reference list. This is exactly the
kind of thing the project's own honesty standard calls for surfacing rather than quietly fixing: the
notebook should cite Kruskal and Wallis's real 1952 paper (§5.1) for the test itself, and separately note
that the OSS4SG paper's own citation marker for this result points to the wrong reference.

### 5.3 What `p = 0.94` means, and specifically what it does NOT mean

A Kruskal-Wallis p-value of 0.94 means: if the three identity-resolution methods really did produce
data from the same underlying distribution (the null hypothesis), a result at least this different
between the three methods' outputs would be expected about 94% of the time by chance alone. It is a
statement about how compatible the observed data are with the null hypothesis — nothing more.

**What it does not mean, and the authoritative source for why:** a high p-value is not proof that the
null hypothesis is true, or that the three methods are "equivalent" in any strong sense. This is exactly
the point of Altman and Bland's classic BMJ statistics note (also referenced in the ASA's own p-value
statement's bibliography — see Pack 11 §2):

> Douglas G. Altman and J. Martin Bland. 1995. "Statistics Notes: Absence of Evidence is Not Evidence of
> Absence." *BMJ* 311 (1995), 485. https://doi.org/10.1136/bmj.311.7003.485

Quoted verbatim from the paper (fetched directly, verified 200,
https://pmc.ncbi.nlm.nih.gov/articles/PMC2550545/ and a mirrored copy at
https://www.acsu.buffalo.edu/~wdmccall/os512d/EvidAbs.html, verified 200):

> "All that has been shown is an absence of evidence of a difference."

Applied here: a non-significant Kruskal-Wallis result (p = 0.94, far from any conventional significance
threshold) means the study failed to find evidence that the three identity-resolution methods behave
differently — it does not mean the study has proven they behave the same. The distinction matters
practically for exactly the reason the paper uses it: failing to reject "these methods are
indistinguishable" is a reasonable basis for *picking the simplest one* (which the OSS4SG paper does,
choosing the deterministic username/email method over the machine-learning one), but it is a much weaker
claim than "we proved the three methods are equivalent," and the notebook should say so precisely rather
than repeating the paper's shorthand ("statistically comparable") as if it were a stronger result than it
is.

---

## 6. Beginner misconceptions, with corrections

1. **"'Core contributor' has one standard, agreed-upon definition across all OSS research."** It does
   not. This notebook alone shows at least three real candidate rules — Ferreira et al.'s cumulative
   80%-of-commits cut, a top-20%-by-headcount cut, and Mockus et al.'s empirically-observed
   governance-based headcount (15 people, because that's how many were active in Apache's own
   nomination process) — and they do not agree with each other, even within a single research
   tradition.

2. **"The paper's sentence 'top 20% of contributors who were responsible for 80% of commits' is just one
   rule stated two ways."** It names two different rules (§2). They coincide only under an exact Pareto
   distribution, which real commit data essentially never satisfies exactly.

3. **"An 80/20 split means 20% of contributors made 80% of commits, so the other 80% of contributors
   made the remaining 20%."** That specific 80/20-by-headcount split is one hypothesis about the shape
   of the distribution, not a fact guaranteed by using an "80% of commits" cut. As the worked example in
   §3.4 shows, the smallest set of contributors reaching 80% of commits can be a much smaller or much
   larger fraction of the headcount than 20%, depending on how skewed the project actually is.

4. **"A high p-value (like Kruskal-Wallis p = 0.94) proves the groups are the same / proves the null
   hypothesis."** It does not; see §5.3 and Altman and Bland (1995): "absence of evidence is not
   evidence of absence." A high p-value only means the data did not give the test a reason to reject
   the hypothesis that the groups are similar — a weaker and different claim than proof of equivalence.

5. **"The Gini coefficient and the Lorenz curve are two different concepts that happen to share a
   topic."** The Gini coefficient is nothing more than a single-number summary of the Lorenz curve's
   shape — specifically, twice the area between the curve and the line of perfect equality (§3.1). They
   are the same underlying picture of inequality at two different levels of detail.

6. **"Core developers are, by definition, the people who have contributed the longest."** Every
   definition surveyed in this pack (Ferreira et al., Mockus et al., Joblin et al.) is based on the
   *volume* of work (commits, MRs, lines) or on *governance participation*, not on tenure. A
   long-tenured contributor making occasional small commits would not qualify as "core" under any of
   these rules unless their commit volume itself is large.

7. **"Since the lab's code and Ferreira et al. both implement the cumulative-80% rule, the OSS4SG
   paper's own prose sentence naming '20%' is simply wrong and can be ignored."** Be careful with this
   one: the code and the cited source agree with each other, and that is strong evidence for which rule
   was actually *applied* — but the honest statement is that the paper's own prose is internally
   inconsistent with its own code and its own citation, not that the prose is a typo you get to silently
   discard. Showing the reader the contradiction (as this notebook does) is different from quietly
   picking a winner.

8. **"A bot filter or identity-resolution step is a minor cleanup detail that doesn't affect who counts
   as 'core.'** It can change the core set directly: if duplicate identities (one human counted as two
   or three "contributors" because of different emails or usernames) are not merged, the same person's
   commits get split across multiple entries, each individually smaller — which can push that person's
   *combined* work out of the "produces enough commits to matter" range even though their real,
   deduplicated contribution would place them well inside the core set. The 9–11% duplicate-reduction
   figure in §4 means the raw contributor count is inflated by roughly a tenth before this cleanup step.

9. **"Kruskal-Wallis compares means, like ANOVA does."** It compares based on ranks, not the raw means —
   the NIST e-Handbook's own wording is precise: it tests whether samples come from populations that are
   similar "at least as far as their central tendencies, or medians, are concerned" (§5.1), using rank
   information rather than the arithmetic mean. It is the nonparametric generalization of the idea behind
   one-way ANOVA, not ANOVA itself run on ranks-as-if-they-were-scores in any deeper sense than "uses a
   chi-square-like statistic derived from ranked data."

10. **"A citation marker like '[48]' in a published paper can be trusted without checking, because it
    passed peer review."** §5.2 shows a concrete, verifiable counterexample from this exact paper: the
    citation for the Kruskal-Wallis test result points to an unrelated 1961 paper on general
    intelligence. Peer review does not guarantee every citation key is correct; checking a citation
    against the actual reference list it points to is a normal, expected step, not paranoia.

---

## Facts this notebook may assert

1. Vilfredo Pareto's late-19th-century observations about wealth concentration in Italy gave the "80/20"
   pattern its name; Joseph Juran later generalized and popularized it as a broadly applicable "vital
   few" principle. Source: Juran Institute,
   https://www.juran.com/blog/a-guide-to-the-pareto-principle-80-20-rule-pareto-analysis/ (verified 200,
   2026-07-27).

2. Ferreira, Silva, and Valente (2020), "Turnover in Open-Source Projects: The Case of Core Developers,"
   SBES '20, define core developers as the set of contributors, ranked by commits descending, needed to
   reach 80% of a project's total commits, minus any individual contributor below 5% of total commits —
   with **no top-20%-of-contributors headcount clause**. Source: PDF read directly at
   https://homepages.dcc.ufmg.br/~mtov/pub/2020-sbes.pdf (verified 200, 2026-07-27), quoted in full in
   §1.2.

3. The OSS4SG paper's own sentence, "we classified the top 20% of a project's contributors who were
   responsible for 80% of its total commits as core contributors" (`paper.txt:616-618`), names two rules
   (top-20%-by-headcount and smallest-prefix-to-80%-of-commits) that agree only under an exact Pareto
   distribution and otherwise select different sets of people, as shown by the worked example in §3.4.

4. Mockus, Fielding, and Herbsleb (2002), "Two Case Studies of Open Source Software Development: Apache
   and Mozilla," *ACM TOSEM* 11(3):309–346, report that of 388 total contributors to Apache ("almost
   400" in the paper's own words), the top 15 developers contributed more than 83% of modification
   requests/deltas, 88% of added lines, and 91% of deleted lines. Source: PDF read directly at
   https://mockus.us/papers/mozilla.pdf (verified 200, 2026-07-27), quoted in §1.3.

5. Crowston and Howison (2005), "The Social Structure of Free and Open Source Software Development,"
   *First Monday* 10(2), examined 120 SourceForge project teams and found communications centralization
   varies widely across FLOSS projects, from single-developer-centered to highly decentralized — the
   "onion" core/periphery model is a common expectation, not a universal empirical fact. Source: fetched
   directly at https://firstmonday.org/ojs/index.php/fm/article/view/1207 (verified 200, 2026-07-27).

6. Joblin, Apel, Hunsen, and Mauerer (2017), "Classifying Developers into Core and Peripheral: An
   Empirical Study on Count and Network Metrics," ICSE 2017, pp. 164–174, is the paper Ferreira et al.
   themselves cite as the source of the commit-count-based heuristic they customize, and it directly
   compares count-based against network-based classification of core developers. Citation confirmed via
   Ferreira et al.'s own reference list and cross-checked against the ICSE 2017 proceedings; full text
   not independently fetched in this session.

7. The Lorenz curve (Lorenz, 1905, *Publications of the American Statistical Association* 9(70):209–219)
   plots cumulative share of a resource (here, commits) against cumulative share of the population
   (here, contributors) ranked from most to least productive; the Gini coefficient is twice the area
   between this curve and the line of perfect equality. Source: World Bank Gini index metadata,
   https://esgdata.worldbank.org/data/indicators?lang=en&ind=SI.POV.GINI (verified 200, 2026-07-27).

8. In a worked, derived 10-contributor example (§3.4), the smallest-prefix-to-80% rule selects 5
   contributors covering 81.7% of commits, while the top-20%-by-headcount rule selects 2 contributors
   covering only 54.2% of commits — a concrete demonstration that the two rules diverge. The example's
   Gini coefficient is 0.465, computed by two independent formulas that agreed exactly. [derived in this
   session; not read from any source]

9. The OSS4SG paper's identity-resolution passage (`paper.txt:296-317`) compares three methods — email
   matching, username/email normalization (Zhu and Wei, 2019), and a machine-learning pairwise-similarity
   approach (Amreen et al., 2020, "ALFAA") — and reports the three achieve statistically comparable
   results by a Kruskal-Wallis test at p = 0.94, adopting the normalization method for its
   deterministic, interpretable behavior; email normalization reduced duplicate identities by 9–11%.
   Source: `paper.txt:296-317`, quoted verbatim (with its extraction artifacts noted) in §4.

10. Kruskal and Wallis (1952), "Use of Ranks in One-Criterion Variance Analysis," *JASA* 47(260):583–621,
    is the original source of the Kruskal-Wallis test, a nonparametric test of whether independent
    samples come from populations with similar central tendency, based on ranks rather than raw values.
    Source: NIST/SEMATECH e-Handbook, https://www.itl.nist.gov/div898/handbook/prc/section4/prc41.htm
    (verified 200, 2026-07-27), quoted in §5.1.

11. The OSS4SG paper cites reference "[48]" for its Kruskal-Wallis result (`paper.txt:314`), but
    reference [48] in the paper's own bibliography (`paper.txt:1246-1247`) is Charles Spearman's 1961
    paper on general intelligence — the same key the paper correctly uses elsewhere for Spearman
    correlation (`paper.txt:281-282`). This is a citation error in the source paper, not in this
    research pack. Source: `paper.txt`, both locations quoted verbatim in §5.2.

12. A non-significant statistical result (such as p = 0.94) shows absence of evidence of a difference,
    not evidence that no difference exists — "absence of evidence is not evidence of absence." Source:
    Altman and Bland (1995), *BMJ* 311:485, https://doi.org/10.1136/bmj.311.7003.485, fetched at
    https://pmc.ncbi.nlm.nih.gov/articles/PMC2550545/ (verified 200, 2026-07-27) and
    https://www.acsu.buffalo.edu/~wdmccall/os512d/EvidAbs.html (verified 200, 2026-07-27), quoted in
    §5.3.
