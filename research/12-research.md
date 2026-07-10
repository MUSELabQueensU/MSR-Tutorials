# Research Pack 12 — Scott-Knott

For `12-scott-knott.ipynb`. Covers the original Scott-Knott test (Scott and Knott,
1974), the Scott-Knott ESD variant from the software-engineering literature
(Tantithamthavorn et al.), the multiple-comparisons arithmetic for six groups, a
line-by-line read of the lab's own `scott_knott.py`, and `scipy.stats.f_oneway`.

## How this pack was built

Primary sources read directly this session, not taken from search snippets:

- The full text of Scott and Knott (1974), *Biometrics* 30(3):507–512 — a freely
  mirrored copy of the actual JSTOR scan was located at
  `https://www.ime.usp.br/~abe/lista/pdfXz71qDkDx1.pdf` (HTTP 200, verified live)
  and read in full (all 6 pages) with the PDF reader. The scan's own header
  confirms it is the JSTOR copy: "Stable URL: http://www.jstor.org/stable/2529204."
  The canonical DOI/JSTOR link itself (`https://doi.org/10.2307/2529204`) returned
  HTTP 403 to an automated fetch — JSTOR blocks non-browser clients — so the
  bibliographic and textual claims below are sourced from the mirrored full text,
  not from the blocked JSTOR page.
- Steffen Herbold, "Comments on ScottKnottESD in response to 'An Empirical
  Comparison of Model Validation Techniques for Defect Prediction Models'," *IEEE
  Transactions on Software Engineering* — downloaded from
  `https://www.swe.informatik.uni-goettingen.de/sites/default/files/publications/paper.pdf`
  (HTTP 200) and read in full (6 pages). This is a peer-reviewed comment
  published in the same journal as the paper it responds to, and it is the single
  most precise source found for what the ESD variant actually changes
  mechanically — more precise than the CRAN README or the R source stub, which
  don't show the merge/log-transform code directly.
- The `ScottKnottESD` R package: CRAN page (`https://cran.r-project.org/web/packages/ScottKnottESD/index.html`,
  HTTP 200, fetched raw with curl to avoid a rendering layer paraphrasing the
  fields) and its README (`https://cran.r-project.org/web/packages/ScottKnottESD/readme/README.html`,
  HTTP 200) and GitHub repo (`https://github.com/klainfo/ScottKnottESD`, HTTP 200).
- `scipy.stats.f_oneway` official docs, `https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.f_oneway.html`
  (HTTP 200).
- The lab's own `/Volumes/T7/OSS4SG ICSE New Experements/scott_knott.py` (96
  lines) and `/Volumes/T7/OSS4SG ICSE New Experements/paper.txt` (1,286 lines),
  both read directly.
- Janez Demšar, "Statistical Comparisons of Classifiers over Multiple Data Sets,"
  *JMLR* 7:1–30 (2006) — abstract read at `https://jmlr.org/papers/v7/demsar06a.html`
  (HTTP 200) — used for the general multiple-comparisons argument in §3, which is
  the same statistical logic Scott-Knott applies in the ANOVA setting.

---

## 1. Scott and Knott 1974, the original

**Full, verified citation:** A. J. Scott and M. Knott, "A Cluster Analysis Method
for Grouping Means in the Analysis of Variance," *Biometrics*, Vol. 30, No. 3
(Sep. 1974), pp. 507–512. Authors' affiliations, from the paper's own byline:
University of Auckland, New Zealand, and The London School of Economics and
Political Science. DOI/JSTOR: `10.2307/2529204`.

**Summary, quoted verbatim from the paper's own "Summary" section (p. 507):**

> "It is sometimes useful in an analysis of variance to split the treatments
> into reasonably homogeneous groups. Multiple comparison procedures are often
> used for this purpose, but a more direct method is to use the techniques of
> cluster analysis. This approach is illustrated for several sets of data, and a
> likelihood ratio test is developed for judging the significance of differences
> among the resulting groups."

**What it exactly does, from the paper's own text:**

1. Start from $k$ independent sample treatment means $y_1, \dots, y_k$ with
   $y_i \sim N(\mu_i, \sigma^2)$ and an independent variance estimate $s^2$ (p.
   507).
2. For any candidate partition into two groups, compute $B_0$ = the maximum,
   over all possible partitions, of the between-groups sum of squares (p. 507).
   The paper cites Fisher (1958) for the key simplification that makes this
   tractable: "There are $2^{k-1}-1$ possible partitions of the $k$ means into
   two nonempty groups but Fisher [1958] has shown that it is enough to look at
   the $(k-1)$ partitions formed by ordering the means and dividing between two
   successive ones" (p. 508). This is exactly why Scott-Knott only ever tries
   contiguous splits of the mean-ordered list, never every possible subset.
3. The **likelihood-ratio criterion**, exactly as derived in the paper (p. 508):
   $$\lambda = \frac{\pi}{2(\pi - 2)} \cdot \frac{B_0}{\hat\sigma_0^2}$$
   where $\hat\sigma_0^2 = \left[\sum_1^k (y_i - \bar y)^2 + \nu s^2\right] / (k+\nu)$
   is the ML estimate of $\sigma^2$ under the null hypothesis that all $\mu_i$
   are equal. The paper shows (via results from Hartigan 1972) that as
   $k \to \infty$, $\lambda$ is asymptotically distributed as $\chi^2$ with
   $\nu_0 = k/(\pi-2)$ degrees of freedom, and reports simulation-derived 5%
   critical values (Table 2, p. 509) for finite $k$.
4. **Recursive splitting for three or more groups** (Section 3, p. 509),
   quoted directly: "We adopt the hierarchical splitting method suggested by
   Edwards and Cavalli-Sforza [1965] in their work on cluster analysis. This
   starts with the best split into two groups, based on the between groups sum
   of squares, and then applies the same procedure separately to each subgroup
   in turn. The subdivision process is continued until the resulting groups are
   judged to be homogeneous by application of the $\lambda$ test of section 2."
5. The paper's own worked examples (barley varieties, potato yields, pp.
   510–511) show exactly this: an ordered list of means, split at the point
   that maximizes the between-group sum of squares, tested with $\lambda$, and
   recursed into each half — displayed as a dendrogram-style split tree,
   annotated with the $\lambda$ value at each split. This is the same figure
   type spec 12 asks for ("a split tree showing which groups separated at which
   step and with what p-value").
6. The paper's own examples judge significance "at a nominal level of 5%" (p.
   510) — the same $\alpha = 0.05$ hard-coded in `scott_knott.py`.

**What it is not:** nowhere in the six pages does the word "effect size" appear.
The 1974 method is pure null-hypothesis significance testing — a likelihood-ratio
$\chi^2$/F-type criterion and a $p$-value cutoff, nothing else. The "ESD" variant
(§2 below) is a distinct, much later addition.

---

## 2. Scott-Knott ESD, the software-engineering variant

### Which paper introduces it

Three papers are relevant, and the search results themselves conflict on which
one is "the" origin paper — worth showing plainly rather than picking silently:

- **C. Tantithamthavorn, S. McIntosh, A. E. Hassan, and K. Matsumoto, "An
  Empirical Comparison of Model Validation Techniques for Defect Prediction
  Models," *IEEE Transactions on Software Engineering*, vol. 43, no. 1, pp.
  1–18, Jan. 2017.** DOI `10.1109/TSE.2016.2584050`. Its own abstract (fetched
  from `https://research.monash.edu/en/publications/an-empirical-comparison-of-model-validation-techniques-for-defect/`,
  HTTP 200) does **not** mention Scott-Knott or ESD by name — it's about
  cross-validation bias/variance. But Herbold's peer-reviewed TSE comment paper
  states directly and unambiguously (Introduction, p. 1): "In the article 'An
  Empirical Comparison of Model Validation Techniques for Defect Prediction
  Models' by Tantithamthavorn et al. [1], the authors propose Scott-Knott
  Effect Size Difference (ScottKnottESD) as an extension of the Scott-Knott
  test." Herbold's reference [1] is exactly this 2017 paper. This is the
  strongest available evidence for "which paper introduces ESD": **the 2017 TSE
  paper**, per an independent, peer-reviewed source that read the paper's full
  text (not just its abstract, which I could not get past for this paper — it
  is paywalled beyond the abstract on IEEE Xplore).
- **C. Tantithamthavorn, S. McIntosh, A. E. Hassan, and K. Matsumoto, "The
  Impact of Automated Parameter Optimization on Defect Prediction Models,"
  *IEEE Transactions on Software Engineering*, vol. 45, no. 7, pp. 683–711,
  2019 (early access DOI dated 2018).** DOI `10.1109/TSE.2018.2794977`, also on
  arXiv as `1801.10270` (abstract verified live at `https://arxiv.org/abs/1801.10270`,
  HTTP 200). This paper's own abstract does **not** mention Scott-Knott ESD
  either — it's about hyperparameter optimization. It **uses** the ESD test
  (confirmed by a search-engine summary of the paper, not independently
  re-verified against full text) rather than introducing it, but confusingly,
  **this is the paper the current CRAN package cites as its reference**: the
  CRAN `ScottKnottESD` package description, fetched raw
  (`https://cran.r-project.org/web/packages/ScottKnottESD/index.html`, HTTP
  200), reads verbatim: "The Scott-Knott Effect Size Difference (ESD) test is a
  mean comparison approach that leverages a hierarchical clustering to
  partition the set of treatment means ... into statistically distinct groups
  with non-negligible difference [Tantithamthavorn et al., (2018)
  doi:10.1109/TSE.2018.2794977]." So the package's own citation field points to
  the 2018/2019 paper, while the independently published Herbold comment says
  the method was *first proposed* in the 2017 paper. Both citations are real
  and verifiable; they are not the same claim (introduces vs. cites-as-reference),
  and this pack is not resolving that tension for you — it is showing it, per
  the project's own rule about conflicting sources.

### What ESD exactly adds over plain Scott-Knott — verified against the primary source

Herbold's Section 3, "Modifications by ScottKnottESD," quoted verbatim (this is
read directly from the downloaded PDF, not a paraphrase):

> "ScottKnottESD is identical to the normal Scott-Knott test, except for two
> changes:
> 1) Normality correction: prior to the application of the Scott-Knott test,
> Tantithamthavorn et al. propose a log-transformation of the data, such that
> $x' = \log(x+1)$.
> 2) Effect size correction: after the application of the Scott-Knott test,
> Cohen's $d$ [4] is used to merge clusters where the effect size is
> negligible, i.e., $d < 0.2$."

This confirms both halves of the question precisely:

- **Yes, a log transformation:** $x' = \log(x+1)$, applied *before* running the
  Scott-Knott splitting/testing procedure, intended (per Herbold's summary of
  the original authors' rationale) to help the data meet ANOVA's normality
  assumption.
- **Yes, a merge step:** applied *after* the Scott-Knott splitting, using
  **Cohen's $d$** (not Cliff's delta, in this original v1.1 formulation) —
  $d = (\text{mean}(x_1) - \text{mean}(x_2)) / \text{s.d.}$ — and the threshold
  is $d < 0.2$: any two adjacent groups whose effect size falls below 0.2 get
  merged into one cluster, even if the ANOVA/likelihood-ratio split between them
  was statistically significant. 0.2 is Cohen's own conventional boundary for a
  "small" effect (Cohen, *Statistical Power Analysis for the Behavioral
  Sciences*, 1988, per Herbold's reference [4]) — so the ESD rule uses "small"
  as the negligibility cutoff, not "medium" or "large."
- A **non-parametric v3.0** of the package (per the GitHub README) instead uses
  **Cliff's $|\delta|$** on medians with a Kruskal-Wallis-based split step, but
  no numeric threshold table for that variant was found in the fetched
  documentation — this is flagged as unverified rather than guessed at.

**A real discrepancy worth surfacing to the learner.** `paper.txt:394–397`
(read directly this session) describes the test differently from how its actual
mechanics work:

> "The Scott-Knott-ESD test incorporates both statistical significance and
> effect size, separating groups only when differences exhibit medium or large
> effect sizes [41], which reflects realistic dynamics in practice [28, 58]"

But the verified mechanism (Herbold, above) merges only when $d < 0.2$ —
i.e. it *keeps groups separate* whenever the effect size is "small" (0.2–0.5)
*or* "medium" *or* "large," not only when it is "medium or large." The paper's
own prose overstates how conservative the separation criterion is. This is
exactly the kind of paraphrase-vs-mechanism gap the notebook series has been
flagging elsewhere (cf. `research/paper-tables-verbatim.md` and the X-numbered
findings in specs 11 and 12) — presented here as a finding to show the learner,
not resolved for them.

**A second real wrinkle: the log-transform was later removed.** Herbold's
Section 4 argues the log-transform can *break* the very ANOVA assumptions it
was meant to fix (it changes relative distances between values, and thus
homoscedasticity, unpredictably — demonstrated with live Shapiro-Wilk and
Levene's-test experiments in his paper, Tables 1–3). Section 7, "Feedback from
Tantithamthavorn et al.," states: "Tantithamthavorn et al. followed our
recommendations for the modification of ScottKnottESD we proposed in Section 6:
they removed the log-transformation and added a new function to check if the
assumptions of ANOVA are met... These changes resulted in version v1.2.2 of the
R package which was released on May 5th, 2017." So "the log transform" is not a
permanent, uncontested feature of ESD — it was in the originally published
version, criticized in a peer-reviewed comment, and removed by the original
authors two months later. Any claim that "ESD always log-transforms" is
version-dependent and should be qualified.

### R package

`ScottKnottESD`, CRAN: `https://cran.r-project.org/web/packages/ScottKnottESD/index.html`
(HTTP 200, verified). Current CRAN version **2.0.3**, published **2018-05-08**
(fields read directly from the raw HTML). GitHub source:
`https://github.com/klainfo/ScottKnottESD` (HTTP 200). Its exported function is
`sk_esd()`; the visible source (`R/sk_esd.R`, fetched from
`https://raw.githubusercontent.com/klainfo/ScottKnottESD/master/R/sk_esd.R`)
delegates the actual splitting/merging logic to an internal `scottknott()`
function not shown in that file, so the mechanism above is sourced from
Herbold's paper and the package README/description text rather than from
reading the merge code directly — flagged honestly rather than asserted from
code I did not actually see.

---

## 3. Why a ranking beats pairwise tests for six groups

**The arithmetic** [derived]. Six groups give $\binom{6}{2} = 15$ possible
pairwise comparisons. If every pairwise test is run independently at
$\alpha = 0.05$ and, hypothetically, *none* of the six group means actually
differ (the global null is true), the probability that **at least one** of the
15 tests comes out "significant" purely by chance is

$$1 - (1-0.05)^{15} = 0.5367$$

(computed directly: `1 - 0.95**15` = 0.536708769840247). That is a **53.7%**
chance of at least one false "finding" among the 15 pairwise tests, assuming
independence between tests (an approximation — the 15 tests are not actually
independent, since they share the same six underlying samples, so this is the
standard textbook upper-bound-style illustration of family-wise error
inflation, not an exact figure for this specific data). The expected number of
falsely-significant pairs is $15 \times 0.05 = 0.75$ [derived]. Correcting for
this with a Bonferroni adjustment would require testing each pairwise
comparison at $\alpha/15 = 0.05/15 = 0.00333$ [derived] instead of 0.05 — a
much harder bar to clear, and one that throws away power.

**The general principle**, and why software-engineering papers reach for a
ranking test instead of a battery of pairwise tests, is documented directly in
Janez Demšar, "Statistical Comparisons of Classifiers over Multiple Data Sets,"
*JMLR* 7:1–30 (2006) (abstract verified at `https://jmlr.org/papers/v7/demsar06a.html`,
HTTP 200) — quoted verbatim: "the issue of statistical tests for comparisons of
more algorithms on multiple data sets, which is even more essential to typical
machine learning studies, has been all but ignored. This article reviews the
current practice and then theoretically and empirically examines several
suitable tests." Demšar's recommended solution for many-group comparisons
(Friedman test + post-hoc ranking, presented as critical-difference diagrams)
is a different specific test from Scott-Knott, but it is the same underlying
idea Scott-Knott applies inside the ANOVA framework: **produce one ranking of
all groups from a single joint procedure**, rather than running $O(k^2)$
independent pairwise tests and hoping the significant/non-significant pattern
that results is internally consistent (it frequently is not — pairwise testing
can, and does, produce non-transitive results, e.g., A indistinguishable from
B, B indistinguishable from C, but A significantly different from C).

**What sharing a rank licenses you to say, and what it does not.** From how
Scott-Knott is actually constructed (§1 above: recursion stops once a split is
no longer significant, i.e., once the groups inside a block are judged
statistically homogeneous):

- It licenses: "no statistically distinguishable difference was detected
  between these groups' means, at this sample size, at $\alpha=0.05$" (and, for
  ESD, "any detected difference was also judged practically negligible by
  Cohen's $d < 0.2$").
- It does **not** license: "these groups are identical" (absence of a
  detected difference is not evidence the true difference is zero — it can
  simply reflect low power, i.e. too little data to distinguish them);
  a claim about *how large* an underlying difference could still be hiding
  inside a shared rank; any claim about medians, variances, or distribution
  shape beyond the mean that was tested; or a claim that two *non-adjacent*
  ranks differ by any particular amount — the test only certifies that
  between-rank differences exceed the significance/effect-size bar, not by how
  much.

---

## 4. The implementation in hand — `scott_knott.py`

Read in full this session:
`/Volumes/T7/OSS4SG ICSE New Experements/scott_knott.py` (96 lines).

**What it does, precisely, tracing the code:**

1. Lines 10–21: reads three CSVs (early/mid/late life-stage join/leave rates),
   computes `JoinRatio = (Average Join Rate - Average Leave Rate) / (Average Join
   Rate + Average Leave Rate)` (line 19), and splits each stage into an
   `SG == 1` (OSS4SG) and `SG == 0` (OSS) group — six groups total.
2. Lines 28–31: `scott_knott(data, alpha=0.05)` computes each group's mean and
   sorts the group *labels* by that mean — `sorted_groups`. This is precisely
   Fisher's (1958) simplification that Scott and Knott themselves rely on
   (§1 above): only contiguous splits of the mean-ordered list are ever tried.
3. Lines 33–46, `split_cluster(cluster)`: for every candidate split point `i`
   in the current (ordered) cluster, pool the raw values of the groups to the
   left of `i` and to the right of `i`, and run `scipy.stats.f_oneway(left,
   right)` (line 41). Keep whichever split index gives the **largest F
   statistic** (`if F > max_f`, lines 42–44) — not the smallest p-value, though
   for a two-sample one-way ANOVA, F and p are monotonically related so this
   distinction is moot here.
4. Lines 47–52: re-run `f_oneway` once more on the chosen best split, and
   **recurse into both halves only if `p < alpha` (0.05)** (line 52); otherwise
   return the current cluster unsplit, i.e. stop.
5. Lines 54–59: number the resulting blocks 1..n in the (mean-ascending) order
   they appear, and map every original group label to its block number.

This is a recursive binary split of a mean-ordered list, gated by a two-sample
ANOVA F-test at each step, with $\alpha = 0.05$ — mechanically the same
recursive-splitting structure Scott and Knott describe in their own Section 3
(quoted in §1 above), using `f_oneway`'s F/p output in place of the paper's own
$\lambda$ likelihood-ratio statistic. That substitution is a reasonable
practical stand-in (for two groups, one-way ANOVA's F-test and Scott & Knott's
$\lambda$ are both testing the same null hypothesis of equal means from a
common-variance normal model, and the paper itself frames its likelihood-ratio
test as "equivalent to a test that rejects $H_0$ if $B_0/\hat\sigma_0^2$ is too
large," p. 508, — the same between-group-sum-of-squares quantity `f_oneway`'s F
statistic is built from) — but it is **not** what the paper's own $\lambda$
statistic with its simulation-derived critical values computes exactly.

**Is this Scott-Knott or Scott-Knott ESD?** Grepped directly this session:

```
grep -n -i "cohen\|cliff\|delta\|effect_size\|effect size" \
  "/Volumes/T7/OSS4SG ICSE New Experements/scott_knott.py"
```

returned **exit code 1 — zero matches.** No effect-size computation of any
kind (Cohen's $d$, Cliff's $\delta$, or otherwise) appears anywhere in the 96
lines, and there is no log-transform of the retention-ratio values before
clustering either (line 19 computes `JoinRatio` directly from the raw rates; no
`log` or `np.log` call appears in the file). Per the verified ESD mechanism in
§2 — a log-transform step plus a Cohen's-$d$-based merge step — **this
implementation is plain 1974 Scott-Knott, not Scott-Knott ESD**, despite
`paper.txt:394` calling the published method "the Scott-Knott-ESD test." The
absence is the finding; there is no effect-size code to quote because none
exists.

Separately, worth naming for the notebook's X07 point: line 19 names the
computed column `JoinRatio`, and the plot's y-axis label (lines 70, 86) reads
`'Retention Ratio'` — the same quantity under two different names in one
96-line file.

---

## 5. `scipy.stats.f_oneway`

Official docs, verified live: `https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.f_oneway.html`
(HTTP 200).

**Signature:** `scipy.stats.f_oneway(*samples, axis=0, equal_var=True,
nan_policy='propagate', keepdims=False)`. **Returns:** `statistic` ("The
computed F statistic of the test") and `pvalue` ("The associated p-value from
the F distribution").

**The three assumptions, quoted verbatim from the docs' Notes section:**

> "The samples are independent."
> "Each sample is from a normally distributed population."
> "The population standard deviations of the groups are all equal. This
> property is known as homoscedasticity."

The docs themselves name the fallback: "If these assumptions are not true for a
given set of data, it may still be possible to use the Kruskal-Wallis H-test
(`scipy.stats.kruskal`) or the Alexander-Govern test
(`scipy.stats.alexandergovern`) although with some loss of power."

**Honest mismatch check against retention-ratio data.** Retention ratio is
$(J-L)/(J+L)$, bounded in $[-1, 1]$ (`paper.txt:387–388`, read directly: "This
metric ranges from -1 ... to +1"). A bounded ratio built from small-integer
join/leave counts is a textbook case where all three `f_oneway` assumptions are
suspect at once:

- **Normality**: a ratio bounded at $\pm 1$ cannot be exactly normal (normal
  distributions have unbounded support), and with small counts the distribution
  is naturally lumpy/discrete rather than continuous — this is precisely the
  kind of skew problem the (later-contested) ESD log-transform was trying to
  patch.
- **Homoscedasticity**: variance of a bounded ratio is not constant across its
  range — a ratio near $\pm1$ (all-join or all-leave months) has less room to
  vary than a ratio near 0, so groups with different typical retention levels
  are likely to have genuinely different variances, violating the "population
  standard deviations ... are all equal" assumption directly.
- **Independence**: plausible within a life-stage/community pairing if
  different repositories are treated as independent draws, but this is an
  assumption about the data-collection design, not something `f_oneway` itself
  can check.

This is not a hypothetical concern — it is the exact concern the ESD
literature itself raises (Herbold's own live experiments in §2 show Shapiro-Wilk
and Levene's-test violations on real defect-prediction performance metrics that
are similarly bounded in $[0,1]$). The honest statement for the notebook: an
ANOVA F-test is being run on data that plausibly violates all three of its
stated assumptions, no test for any of the three assumptions is performed
anywhere in `scott_knott.py`, and the paper offers no evidence that they were
checked either.

---

## 6. Beginner misconceptions, with corrections

1. **"Scott-Knott and Scott-Knott ESD are the same thing, just different
   names."** No — verified in §2: ESD specifically adds a log-transform (in its
   original, later-partially-reverted form) and a Cohen's-$d < 0.2$ merge step
   on top of the 1974 method. Calling something "Scott-Knott ESD" is a claim
   about what code ran, not a stylistic choice — and `scott_knott.py`, per the
   grep in §4, does not run it.
2. **"A shared cluster/rank means the groups are statistically identical."**
   No — §3: it means no difference was *detected* at the chosen significance
   level (and effect-size threshold, for ESD). Absence of a detected difference
   is not evidence of no difference; low statistical power produces the same
   observable outcome.
3. **"More pairwise tests just means more information, so there's no harm in
   running all 15 for six groups."** No — §3: at $\alpha=0.05$ uncorrected, the
   chance of at least one false-positive pair among 15 independent-ish tests is
   about 54% [derived], which is exactly the multiple-comparisons problem
   ranking methods like Scott-Knott and Demšar's Friedman+post-hoc approach
   exist to avoid.
4. **"The Scott-Knott recursion tries every possible way to split the groups
   into clusters."** No — §1 and §4: both the original paper (citing Fisher
   1958) and the lab's implementation only ever consider the $k-1$ contiguous
   splits of the *mean-ordered* list, not all $2^{k-1}-1$ possible partitions.
   This is a deliberate, justified restriction, not an implementation shortcut.
5. **"A one-way ANOVA F-test doesn't assume anything about the data — it's a
   nonparametric test."** No — §5: `f_oneway` explicitly assumes independence,
   normality, and homoscedasticity (verbatim from the scipy docs). It is a
   parametric test.
6. **"The higher the F statistic, the more different the groups are, in some
   general/practical sense."** Not necessarily — F depends on sample size as
   well as the true magnitude of difference; two groups with a tiny real
   difference but a huge combined sample size can produce a large,
   highly-significant F. This is exactly the gap ESD's separate effect-size
   check (§2) is meant to close — statistical significance and practical
   ("effect size") significance are different questions.
7. **"Retention Ratio and Join Ratio in this codebase are two different
   metrics."** No — §4/X07: `scott_knott.py` line 19 computes a column literally
   named `JoinRatio`, and the same values are plotted under the y-axis label
   `Retention Ratio` a few lines later. Same numbers, two names, one file.
8. **"Cohen's $d < 0.2$ in ESD means 'small effect'; the OSS4SG paper's claim
   that ESD separates groups only on 'medium or large' effect sizes is
   therefore consistent with how the test works."** No — §2: the verified
   mechanism merges groups when $d<0.2$ (i.e., keeps them apart whenever $d \geq
   0.2$, which includes the *small* band, 0.2 up to ~0.5), so the test is
   actually less conservative than the paper's own prose (`paper.txt:394-397`)
   describes. This is a real, sourced discrepancy between the paper's paraphrase
   and the test's documented mechanics, not an invented one.
9. **"Scott-Knott's likelihood-ratio test and a plain ANOVA F-test on the same
   two groups are unrelated procedures, so substituting one for the other in
   `scott_knott.py` is a shortcut with no statistical justification."**
   Overstated — §4: for a two-group comparison, the paper's own $\lambda$
   statistic (p. 508) is a monotonic function of the same between-groups sum of
   squares $B_0$ that an ANOVA F-test is built from; substituting F/p for
   $\lambda$ is a reasonable stand-in for the *test-the-split* step, even though
   it is not literally the paper's simulation-calibrated $\lambda$ distribution.

---

## Facts this notebook may assert

1. Scott, A. J., and Knott, M. (1974). "A Cluster Analysis Method for Grouping
   Means in the Analysis of Variance." *Biometrics*, 30(3), 507–512. DOI
   `10.2307/2529204`. Source: full text read from
   `https://www.ime.usp.br/~abe/lista/pdfXz71qDkDx1.pdf` (HTTP 200, a mirrored
   copy of the JSTOR scan), this session.
2. The 1974 method: order the group means, restrict candidate splits to the
   $k-1$ contiguous cut points of that ordering (citing Fisher 1958), pick the
   split maximizing the between-groups sum of squares $B_0$, test its
   significance with the likelihood-ratio statistic
   $\lambda = \frac{\pi}{2(\pi-2)} \cdot \frac{B_0}{\hat\sigma_0^2}$, and recurse
   into each half until no further split is significant, at a nominal 5% level
   in the paper's own worked examples. Source: same PDF, pp. 507–511, read
   directly.
3. Scott-Knott ESD adds exactly two things to the 1974 method: (a) a
   log-transform $x' = \log(x+1)$ applied before splitting (in the originally
   published version; removed in CRAN release v1.2.2, May 5, 2017, after
   external critique), and (b) a post-hoc merge step using Cohen's $d$, merging
   adjacent groups when $d < 0.2$. Source: Steffen Herbold, "Comments on
   ScottKnottESD...," read in full from
   `https://www.swe.informatik.uni-goettingen.de/sites/default/files/publications/paper.pdf`
   (HTTP 200), Sections 3 and 7.
4. The paper that a peer-reviewed source (Herbold, Introduction) states first
   proposed the ESD extension is C. Tantithamthavorn, S. McIntosh, A. E.
   Hassan, K. Matsumoto, "An Empirical Comparison of Model Validation
   Techniques for Defect Prediction Models," *IEEE TSE* 43(1):1–18, 2017, DOI
   `10.1109/TSE.2016.2584050`. The paper the current CRAN package cites as its
   reference is the same authors' "The Impact of Automated Parameter
   Optimization on Defect Prediction Models," *IEEE TSE* 45(7):683–711, 2019
   (DOI `10.1109/TSE.2018.2794977`, arXiv:1801.10270). Both citations are
   independently verifiable; they are not making the same claim, and this pack
   does not resolve which one a given paper "should" cite. Sources as listed in
   §2 above.
5. `/Volumes/T7/OSS4SG ICSE New Experements/scott_knott.py` (96 lines) contains
   no effect-size computation of any kind — `grep -n -i
   "cohen\|cliff\|delta\|effect_size\|effect size"` against the file returns
   exit code 1 (zero matches), confirmed this session — and no log-transform of
   the retention-ratio values. It recursively splits a mean-ordered list of six
   groups at the contiguous point maximizing `scipy.stats.f_oneway`'s F
   statistic, recursing while `p < 0.05`. This is the 1974 Scott-Knott
   algorithm, not the Scott-Knott ESD variant, despite `paper.txt:394` naming
   the published method "the Scott-Knott-ESD test." Source: direct read of the
   file, this session.
6. `scipy.stats.f_oneway` assumes independent samples, normally distributed
   populations, and homoscedasticity (equal population standard deviations
   across groups) — quoted verbatim from
   `https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.f_oneway.html`
   (HTTP 200), and offers `scipy.stats.kruskal` or
   `scipy.stats.alexandergovern` as assumption-relaxed alternatives per the same
   page.
7. For six groups, the number of pairwise comparisons is $\binom{6}{2}=15$
   [derived]. Running all 15 at uncorrected $\alpha=0.05$ gives an approximate
   53.7% chance of at least one false-positive pair under the global null
   (`1 - 0.95**15 = 0.5367`, computed this session) [derived], versus a
   Bonferroni-corrected per-test threshold of $0.05/15 = 0.00333$ [derived].
8. Janez Demšar, "Statistical Comparisons of Classifiers over Multiple Data
   Sets," *Journal of Machine Learning Research*, 7:1–30, 2006. Abstract
   verified at `https://jmlr.org/papers/v7/demsar06a.html` (HTTP 200), read
   this session — cited for the general principle that a joint ranking
   procedure (there, Friedman + post-hoc) is the recommended alternative to
   many independent pairwise tests when comparing more than two groups/methods.
9. `paper.txt:391` (read directly): "we apply the Scott-Knott test [36, 45] to
   partition these six groups into statistically distinct clusters." `paper.txt:394-397`:
   "The Scott-Knott-ESD test incorporates both statistical significance and
   effect size, separating groups only when differences exhibit medium or large
   effect sizes [41]." This describes a more conservative merge rule than the
   verified $d<0.2$ threshold in fact 3 above — a discrepancy between the
   paper's prose and the test's documented mechanism, sourced from both sides
   directly rather than asserted.
