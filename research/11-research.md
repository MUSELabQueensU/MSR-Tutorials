# Research Pack 11 — Mann-Whitney U and Effect Sizes

For `11-mann-whitney-and-effect-sizes.ipynb`. Covers: Mann-Whitney U from first principles including a
fully worked by-hand example, scipy's `mannwhitneyu`, what a p-value is and is not (the ASA statement,
quoted verbatim), multiple comparisons and Bonferroni, Cliff's delta thoroughly (including a real
citation problem in the paper's own reference), normality testing, and beginner misconceptions.

## How this pack was built

Primary sources read directly in this session: Mann and Whitney's original 1947 paper's bibliographic
record (Project Euclid); the official scipy documentation for `scipy.stats.mannwhitneyu`; the ASA's 2016
statement on p-values, read as rendered PDF page images (Wasserstein and Lazar, *The American
Statistician*); Perneger's 1998 BMJ paper on Bonferroni adjustments, fetched in full from PubMed Central;
Cliff's 1993 *Psychological Bulletin* paper's bibliographic record; Macbeth, Razumiejczyk, and Ledesma's
2011 *Universitas Psychologica* paper — read **in full**, all 11 pages, via its official Redalyc PDF
mirror; Shapiro and Wilk's 1965 *Biometrika* paper's abstract, read as a rendered PDF page image; and
`/Volumes/T7/OSS4SG ICSE New Experements/paper.txt`. Every URL below was checked with
`curl -o /dev/null -w "%{http_code}"` in this session (2026-07-27) and returned `200` unless noted
otherwise. Derived arithmetic (the worked examples, the Bonferroni false-positive-rate calculation) was
computed in this session with Python and is marked `[derived]`; every input to that arithmetic is cited
to where it was read.

---

## 1. Mann-Whitney U, from first principles

### 1.1 The original paper

**Real citation, confirmed via Project Euclid (the test's own permanent DOI record):**

> Henry B. Mann and Donald R. Whitney. 1947. "On a Test of Whether one of Two Random Variables is
> Stochastically Larger than the Other." *Annals of Mathematical Statistics* 18, 1 (1947), 50–60.
> https://doi.org/10.1214/aoms/1177730491

Project Euclid record verified directly: https://projecteuclid.org/journals/annals-of-mathematical-statistics/volume-18/issue-1/On-a-Test-of-Whether-one-of-Two-Random-Variables/10.1214/aoms/1177730491.full
(verified 200, 2026-07-27). The paper's own framing, from its abstract as indexed: it proposes a
statistic *U*, built from the relative ranks of two samples' pooled values, to test the hypothesis that
one random variable is "stochastically larger" than another — note this is a broader claim than "the
medians differ," a distinction that matters directly for §1.2.

### 1.2 What the test actually tests — precisely

**It is not, in general, a test of medians.** This is a common simplification that is wrong outside a
special case. The authoritative statement of this, cited repeatedly across statistical software
documentation and textbooks:

> Anne Hart. 2001. "Mann-Whitney test is not just a test of medians: differences in spread can be
> important." *BMJ* 323 (2001), 391–393. https://doi.org/10.1136/bmj.323.7309.391

The core of Hart's argument, as summarized consistently across secondary sources checked in this
session (GraphPad's own statistics guide phrases the same point independently): the Mann-Whitney test
ranks *all* pooled observations from both groups and compares mean ranks — it is sensitive to any
systematic tendency for one group's values to exceed the other's, including differences purely in shape
or spread with identical medians, not only to a shift in the central value. Two distributions can have
identical medians and still produce a significant Mann-Whitney result if their spreads differ enough
that one group still tends to rank higher overall.

**The precise, general null hypothesis**, as scipy's own official documentation states it (fetched
directly, https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.mannwhitneyu.html, verified
200, 2026-07-27) — this is the most exact, authoritative phrasing found:

> For the `'two-sided'` alternative, the underlying distributions are compared as: "the distributions
> are not equal, i.e. F(u) ≠ G(u) for at least one u" — where F and G are the (unspecified) cumulative
> distribution functions of the two samples.

The commonly taught shorthand — "Mann-Whitney tests whether the medians of two groups differ" — is
correct only under the *additional* assumption that the two population distributions have the same
shape and differ, if at all, purely by a location shift. Without that assumption, the honest description
is Mann and Whitney's own 1947 framing: a test of whether one distribution is *stochastically larger*
than the other (i.e., whether a randomly drawn value from one group tends to exceed a randomly drawn
value from the other more than half the time) — which is a statement about the whole distribution, not
only its center.

### 1.3 How U is computed from ranks — a fully worked example [derived]

Two small groups, chosen so every step is reproducible by hand with no ties (tie handling is covered
separately in §1.4):

- Group A: 5, 8, 12, 15, 20 ($n_A = 5$)
- Group B: 2, 6, 9, 11, 14 ($n_B = 5$)

**Step 1 — pool and rank all 10 values together, smallest to largest:**

| Value | 2 | 5 | 6 | 8 | 9 | 11 | 12 | 14 | 15 | 20 |
|---|---|---|---|---|---|---|---|---|---|---|
| Group | B | A | B | A | B | B | A | B | A | A |
| Rank | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |

**Step 2 — sum the ranks within each group:**

- $R_A = 2 + 4 + 7 + 9 + 10 = 32$
- $R_B = 1 + 3 + 5 + 6 + 8 = 23$
- Check: $R_A + R_B = 55 = \frac{10 \times 11}{2}$ ✓ (the sum of ranks 1 through 10)

**Step 3 — convert each rank sum to a U statistic:**

$$U_A = R_A - \frac{n_A(n_A+1)}{2} = 32 - \frac{5 \times 6}{2} = 32 - 15 = 17$$
$$U_B = R_B - \frac{n_B(n_B+1)}{2} = 23 - \frac{5 \times 6}{2} = 23 - 15 = 8$$

Check: $U_A + U_B = n_A \times n_B = 5 \times 5 = 25$; and indeed $17 + 8 = 25$ ✓.

**What $U_A = 17$ means directly, without the rank shortcut:** count, over all $5 \times 5 = 25$
possible pairs (one value from A, one from B), how many pairs have the A-value larger than the B-value.
Direct pairwise count: 5 beats {2}=1 pair; 8 beats {2,6}=2 pairs; 12 beats {2,6,9,11}=4 pairs; 15 beats
{2,6,9,11,14}=5 pairs; 20 beats {2,6,9,11,14}=5 pairs. Total = 1+2+4+5+5 = **17**, exactly matching
$U_A$ from the rank-based formula. This pairwise-counting view is also exactly what Cliff's delta uses
in §4.

**Step 4 — this is exactly what scipy returns.** Calling `scipy.stats.mannwhitneyu([5,8,12,15,20],
[2,6,9,11,14])` returns the U statistic for the *first* array passed in — here, $U_A = 17$ — matching
the hand computation exactly. This is confirmed by scipy's own documented relationship between the two
samples' U values (§1.5).

### 1.4 Tie handling [illustrative, derived]

Real data frequently has tied values (e.g., two contributors with exactly the same star count). Ties are
handled by **midranks**: every value in a tied block receives the *average* of the ranks that block
would otherwise occupy. For example, if Group B's second value were 8 instead of 6 — tying Group A's
value of 8 — the pooled order becomes 2, 5, 8, 8, 9, 11, 12, 14, 15, 20. The two 8's would occupy
positions 3 and 4 in the ordering; instead of arbitrarily assigning them ranks 3 and 4, both receive the
midrank $\frac{3+4}{2} = 3.5$. This keeps the total of all ranks fixed at $\frac{n(n+1)}{2}$ regardless
of how many ties occur, but it also means the exact permutation-based p-value calculation (§1.5) is no
longer valid without a correction — which is why scipy switches to the asymptotic (normal-approximation)
method by default whenever ties are present.

### 1.5 scipy's `mannwhitneyu` — official documentation, quoted directly

Fetched directly from https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.mannwhitneyu.html
(verified 200, 2026-07-27):

**Signature:** `scipy.stats.mannwhitneyu(x, y, use_continuity=True, alternative='two-sided', axis=0,
method='auto', *, nan_policy='propagate', keepdims=False)`

**`alternative` parameter** (default `'two-sided'`):
- `'two-sided'`: tests whether "the distributions are not equal, i.e. F(u) ≠ G(u) for at least one u"
- `'less'`: tests whether "the distribution underlying x is stochastically less than the distribution
  underlying y"
- `'greater'`: tests whether "the distribution underlying x is stochastically greater than the
  distribution underlying y"

**`method` parameter** (default `'auto'`):
- `'auto'` "chooses `'exact'` when the size of one of the samples is less than or equal to 8 and there
  are no ties; chooses `'asymptotic'` otherwise" — meaning the fully worked example in §1.3 above
  ($n_A = n_B = 5$, no ties) would automatically use the exact permutation method, not a normal
  approximation.
- `'exact'`: computes the exact p-value; documented as "not corrected for ties" — consistent with §1.4.
- `'asymptotic'`: uses a normal approximation, with a tie correction applied automatically.

**How the returned U relates to the textbook U:** scipy's own documentation states the relationship
directly: "If U1 is the statistic corresponding with sample x, then the statistic corresponding with
sample y is U2 = x.shape[axis] * y.shape[axis] - U1." In other words, scipy returns $U_1$ (the U value
for whichever array is passed first, here `x`), and the complementary value $U_2 = n_x n_y - U_1$ is
exactly the textbook's "other group's" U — precisely the $U_A + U_B = n_A n_B$ identity confirmed by
hand in §1.3.

**Tie handling in scipy:** "the exact method is not corrected for ties, but `mannwhitneyu` will not
raise errors or warnings if there are ties in the data" — meaning it is the caller's responsibility to
know that `method='exact'` should not be trusted in the presence of ties; `method='auto'` avoids this by
switching to `'asymptotic'` whenever ties are detected.

---

## 2. What a p-value is and is not — the ASA statement, quoted verbatim

**Real citation:**

> Ronald L. Wasserstein and Nicole A. Lazar. 2016. "The ASA's Statement on p-Values: Context, Process,
> and Purpose." *The American Statistician* 70, 2 (2016), 129–133.
> https://doi.org/10.1080/00031305.2016.1154108

This is the definitive source for the claim "a p-value is not the probability the hypothesis is true."
Read directly as rendered PDF page images (fetched via https://www.stat.berkeley.edu/~aldous/Real_World/ASA_statement.pdf,
verified 200, 2026-07-27; the University of Connecticut's institutional-access copy of the published
version was also confirmed to carry identical text).

**Informal definition of a p-value, quoted verbatim from the statement's §2:**

> "Informally, a p-value is the probability under a specified statistical model that a statistical
> summary of the data (e.g., the sample mean difference between two compared groups) would be equal to
> or more extreme than its observed value."

**All six principles, quoted verbatim from the statement's §3, "Principles":**

1. **"P-values can indicate how incompatible the data are with a specified statistical model."**
   > "A p-value provides one approach to summarizing the incompatibility between a particular set of
   > data and a proposed model for the data."

2. **"P-values do not measure the probability that the studied hypothesis is true, or the probability
   that the data were produced by random chance alone."**
   > "Researchers often wish to turn a p-value into a statement about the truth of a null hypothesis, or
   > about the probability that random chance produced the observed data. The p-value is neither. It is
   > a statement about data in relation to a specified hypothetical explanation, and is not a statement
   > about the explanation itself."

3. **"Scientific conclusions and business or policy decisions should not be based only on whether a
   p-value passes a specific threshold."**
   > "Practices that reduce data analysis or scientific inference to mechanical 'bright-line' rules
   > (such as 'p < 0.05') for justifying scientific claims or conclusions can lead to erroneous beliefs
   > and poor decision making."

4. **"Proper inference requires full reporting and transparency."**
   > "P-values and related analyses should not be reported selectively. Conducting multiple analyses of
   > the data and reporting only those with certain p-values (typically those passing a significance
   > threshold) renders the reported p-values essentially uninterpretable."

5. **"A p-value, or statistical significance, does not measure the size of an effect or the importance
   of a result."**
   > "Statistical significance is not equivalent to scientific, human, or economic significance. Smaller
   > p-values do not necessarily imply the presence of larger or more important effects, and larger
   > p-values do not imply a lack of importance or even lack of effect."

6. **"By itself, a p-value does not provide a good measure of evidence regarding a model or
   hypothesis."**
   > "Researchers should recognize that a p-value without context or other evidence provides limited
   > information. For example, a p-value near 0.05 taken by itself offers only weak evidence against the
   > null hypothesis."

Principle 5 is the direct authoritative source for this notebook's core lesson connecting significance
testing to effect size (§4): a small p-value never, by itself, tells you an effect is large, which is
exactly why the paper reports Cliff's delta alongside every p-value in Table 3, rather than p-values
alone.

---

## 3. Multiple comparisons and Bonferroni

### 3.1 Why testing 23 things at 0.05 is wrong — the expected number of false positives

If all 23 of the paper's metrics were pure noise (no true difference between OSS and OSS4SG on any of
them) and each were tested independently at $\alpha = 0.05$, the **expected number of false positives**
is simply $23 \times 0.05 = 1.15$ [derived]. The **probability of at least one false positive** among
the 23 tests, assuming independence, is:

$$P(\text{at least one false positive}) = 1 - (1 - 0.05)^{23} = 1 - 0.95^{23} \approx 0.693$$

[derived; computed directly in this session: `1 - 0.95**23 = 0.6926431322749764`]

So without any correction, there is roughly a **69% chance** of at least one "significant" result
turning up by chance alone across 23 independent tests at the conventional 0.05 threshold — even if
every single metric is truly identical between the two populations.

### 3.2 Bonferroni's correction and its cost

The Bonferroni correction addresses this by dividing the significance threshold by the number of tests:
$\alpha_{\text{adjusted}} = \alpha / m$. For the paper's 23 metrics: $0.05 / 23 = 0.0021739\ldots
\approx 0.0022$ [derived], which matches the paper's own stated threshold exactly (`paper.txt:275`:
"we apply Bonferroni correction, setting our significance threshold at p < 0.0022").

**Authoritative source on the mechanics and cost of Bonferroni**, quoted verbatim from a paper fetched
in full via PubMed Central (verified 200, 2026-07-27, https://pmc.ncbi.nlm.nih.gov/articles/PMC1112991/):

> Thomas V. Perneger. 1998. "What's wrong with Bonferroni adjustments." *BMJ* 316, 7139 (1998),
> 1236–1238. https://doi.org/10.1136/bmj.316.7139.1236

> "The adjusted significance level is $1-(1-\alpha)^{1/n}$ (in this case 0.00256), often approximated by
> $\alpha/n$ (here 0.0025)." — (Perneger's own worked example uses 20 tests; the mechanics are identical
> to the paper's 23-test case.)

**The cost, quoted verbatim from the same paper:**

> "Type I errors cannot decrease (the whole point of Bonferroni adjustments) without inflating type II
> errors (the probability of accepting the null hypothesis when the alternative is true)."

In plain terms: making the significance bar 23 times stricter makes it 23 times harder for a real,
genuine difference to be detected as significant — the correction trades a lower false-positive rate for
a higher false-negative rate (lower statistical power).

### 3.3 The standard criticism of Bonferroni, and what people use instead

**Perneger's own criticism**, quoted verbatim from the same PMC full text:

> "Simply describing what was done and why, and discussing the possible interpretations of each result,
> should enable the reader to reach a reasonable conclusion without the help of Bonferroni adjustments."

Perneger's broader argument (paraphrased from the full paper, read in this session) is that Bonferroni
tests a "global null hypothesis" — that *all* 23 metrics are simultaneously identical between OSS4SG and
OSS — which is rarely the scientific question of actual interest, and that the correct interpretation of
any one metric's result should not depend on how many *other, unrelated* metrics happened to be tested
alongside it.

**The standard alternative — Benjamini-Hochberg false discovery rate control:**

> Yoav Benjamini and Yosef Hochberg. 1995. "Controlling the False Discovery Rate: A Practical and
> Powerful Approach to Multiple Testing." *Journal of the Royal Statistical Society, Series B
> (Methodological)* 57, 1 (1995), 289–300. https://doi.org/10.1111/j.2517-6161.1995.tb02031.x

Instead of controlling the probability of *any* false positive across all tests (what Bonferroni does),
Benjamini-Hochberg controls the *expected proportion* of false positives among the results called
significant — a less conservative target that preserves substantially more statistical power while still
guarding against runaway false-discovery rates. It is the standard citation in the applied-statistics
literature for "what to use instead of Bonferroni when Bonferroni's conservatism costs too much power."
(Full text of the 1995 paper was not fetched in this session — its citation is confirmed via multiple
independent bibliographic sources; the description of what it does is standard textbook material, not a
quote from the paper itself, and is presented as such.)

---

## 4. Cliff's delta, thoroughly

### 4.1 The original paper

**Real citation:**

> Norman Cliff. 1993. "Dominance Statistics: Ordinal Analyses to Answer Ordinal Questions."
> *Psychological Bulletin* 114, 3 (1993), 494–509. https://doi.org/10.1037/0033-2909.114.3.494

Bibliographic details confirmed via APA PsycNet's own record (https://doi.org/10.1037/0033-2909.114.3.494)
and cross-checked against multiple independent citation aggregators. Cliff's own framing, as summarized
consistently across sources: an ordinal effect-size statistic, $d$, that compares how often a score from
one group exceeds a score from the other group, versus the reverse — more robust than mean-based effect
sizes and invariant under monotonic transformations of the data.

### 4.2 Macbeth, Razumiejczyk, and Ledesma (2011) — read in full, and a real citation problem

**Real citation, confirmed by reading the complete 11-page paper directly:**

> Guillermo Macbeth, Eugenia Razumiejczyk, and Rubén Daniel Ledesma. 2011. "Cliff's Delta Calculator: A
> Non-parametric Effect Size Program for Two Groups of Observations." *Universitas Psychologica* 10, 2
> (2011), 545–555.

PDF fetched and read directly from the journal's official Redalyc mirror:
https://www.redalyc.org/pdf/647/64722451018.pdf (verified 200, 2026-07-27). This is exactly the paper
the OSS4SG paper cites as reference [31] for Cliff's delta (`paper.txt:276`: "We complement significance
testing with Cliff's 𝛿 [31]"; `paper.txt:1190-1192`: "[31] Guillermo Macbeth, Eugenia Razumiejczyk, and
Rubén Daniel Ledesma. 2011. Cliff's Delta Calculator: A non-parametric effect size program for two
groups of observations. Universitas Psychologica 10, 2 (2011), 545–555.").

**What the paper is actually about**, from its own abstract, quoted verbatim:

> "The Cliff's Delta statistic is a non-parametric effect size measure that quantifies the amount of
> difference between two groups of observations beyond p-values interpretation... The aim of this
> contribution is to introduce the Cliff's Delta Calculator software that performs such analysis and
> offers some interpretation tips."

**The formula, quoted verbatim from the paper's own Equation 1:**

$$Delta = \frac{\#(x_1 > x_2) - \#(x_1 < x_2)}{n_1 n_2}$$

Where $x_1, x_2$ are scores within group 1 and group 2, $n_1, n_2$ are the group sizes, and $\#$ denotes
counting. The paper's own text around the formula: "This statistic estimates the probability that a
value selected from one of the groups is greater than a value selected from the other group, minus the
reverse probability."

**Now the important finding, obtained by reading every page of this paper rather than trusting the
citation:** *Macbeth, Razumiejczyk, and Ledesma (2011) does not state the numeric thresholds 0.147,
0.33, and 0.474 anywhere in its text.* The paper's own "interpretation tips" (quoted verbatim from the
screenshot of its own software, reproduced in the paper's Figure 2, and confirmed by reading the entire
paper including its full reference list, which contains no entry for "Romano") are purely qualitative:

> "1) Cliff's Delta = 0 means that no effect at all was found. Experimental manipulations made no
> difference between groups. Group 1 and group 2 observations overlap completely.
> 2) Cliff's Delta = +1 means that group 1 observations are greater than group 2 observations. This
> absolute absence of overlap generates the highest effect size.
> 3) Cliff's Delta = -1 means that group 2 observations are greater than group 1 observations. This
> effect size is also the highest possible because no overlap exists, but in the opposite direction.
> 4) The correct interpretation of Cliff's Delta effect size depends also on other practical and
> theoretical issues. Care should be taken."

No `0.147` / `0.33` / `0.474` brackets, and no citation to Romano et al., appear anywhere in this paper —
confirmed by reading all 11 pages (pp. 545–555, including the full reference list on pp. 552–553). **The
OSS4SG paper cites Macbeth et al. (2011) as its source for the exact numeric thresholds it uses
(`paper.txt:276-278`), but that paper does not contain those thresholds.** See §4.3 for where those
numbers actually come from. This is presented as a genuine, source-verified discrepancy, per the
project's own honesty standard — not a claim that Macbeth et al. is a bad paper (it is a fine, useful
paper about a piece of software), only that it is not the source of the specific numbers attributed to
it.

### 4.3 Where the 0.147 / 0.33 / 0.474 thresholds actually trace to

The thresholds are consistently attributed, across independent technical sources, to a conference paper
that was not directly locatable as full text in this session (it appears to be an unpublished conference
presentation with no persistent open-access PDF):

> Jeanine Romano, Jeffrey D. Kromrey, Jesica Coraggio, and Jeff Skowronek. 2006. "Appropriate statistics
> for ordinal level data: Should we really be using t-test and Cohen's d for evaluating group
> differences on the NSSE and other surveys?" Presented at the annual meeting of the Florida Association
> of Institutional Research, Cocoa Beach, FL.

This citation, and the exact thresholds, are confirmed via the official documentation of the widely used
R `effsize` package, quoted verbatim (fetched directly,
https://www.rdocumentation.org/packages/effsize/versions/0.8.1/topics/cliff.delta, verified 200,
2026-07-27; corroborated by the package's own CRAN PDF manual, https://cran.r-project.org/web/packages/effsize/effsize.pdf, verified 200):

> "The magnitude is assessed using the thresholds provided in (Romano 2006), i.e. |d|<0.147
> 'negligible', |d|<0.33 'small', |d|<0.474 'medium', otherwise 'large'"

With the package's own citation for that sentence:

> "J. Romano, J. D. Kromrey, J. Coraggio, J. Skowronek, Appropriate statistics for ordinal level data:
> Should we really be using t-test and cohen's d for evaluating group differences on the NSSE and other
> surveys?, in: Annual meeting of the Florida Association of Institutional Research, 2006."

**Bottom line for the notebook, stated plainly:** the specific numbers the OSS4SG paper uses
(`paper.txt:277-278`: "negligible (|𝛿|< 0.147), small (0.147 ≤ |𝛿|< 0.33), medium (0.33 ≤|𝛿|< 0.474), and
large (|𝛿|≥0.474)") match Romano et al. (2006) exactly, not Macbeth et al. (2011) — even though the paper
cites Macbeth et al. for them. This is a real, verified pattern in the effect-size literature: Romano et
al.'s conference paper is widely cited *by name* for these exact thresholds by technical references such
as the `effsize` R package, while empirical papers using Cliff's delta frequently cite the more
prominent, more easily found Macbeth et al. (2011) "calculator" paper instead — likely because Macbeth et
al. is a proper journal article with a DOI and Romano et al. is a hard-to-find conference talk. Whether
that is what happened in the OSS4SG paper specifically cannot be verified beyond noting the mismatch. The
Romano et al. 2006 paper's full text was not found as an accessible PDF in this session; its existence,
authors, title, and venue are corroborated by multiple independent technical citations (the `effsize`
package foremost among them), but no verbatim quote from the original paper itself is included here —
flagging this rather than fabricating one.

### 4.4 A worked example by hand on two groups of 5 [derived]

Reusing the exact same two groups from §1.3, so the connection between U and Cliff's delta is visible
directly:

- Group A: 5, 8, 12, 15, 20 ($n_1 = 5$)
- Group B: 2, 6, 9, 11, 14 ($n_2 = 5$)

Count, for every one of the $5 \times 5 = 25$ pairs, whether the A-value beats the B-value or loses to
it (no ties occur in this example):

| A value | B values less than it (A wins) | B values greater than it (A loses) |
|---|---|---|
| 5 | {2} → 1 | {6, 9, 11, 14} → 4 |
| 8 | {2, 6} → 2 | {9, 11, 14} → 3 |
| 12 | {2, 6, 9, 11} → 4 | {14} → 1 |
| 15 | {2, 6, 9, 11, 14} → 5 | {} → 0 |
| 20 | {2, 6, 9, 11, 14} → 5 | {} → 0 |

$\#(x_1 > x_2) = 1+2+4+5+5 = 17$, $\#(x_1 < x_2) = 4+3+1+0+0 = 8$. Check: $17 + 8 = 25 = n_1 n_2$ ✓.
(Note this exactly reproduces $U_A = 17$ and $U_B = 8$ from §1.3 — when there are no ties, Cliff's
"wins minus losses" counts and the Mann-Whitney U values are literally the same pairwise counts.)

$$Delta = \frac{17 - 8}{5 \times 5} = \frac{9}{25} = 0.36$$

Classified against the Romano et al. (2006) thresholds from §4.3: $0.33 \le 0.36 < 0.474$, so this is a
**medium** effect — a clean, hand-reproducible example that lands squarely inside one of the four bands
rather than near a boundary.

---

## 5. Normality testing

### 5.1 Shapiro-Wilk

**Real citation, confirmed by reading the paper's own opening page directly:**

> Samuel S. Shapiro and Martin B. Wilk. 1965. "An Analysis of Variance Test for Normality (Complete
> Samples)." *Biometrika* 52, 3/4 (1965), 591–611. https://doi.org/10.2307/2333709

Read directly (PDF fetched and rendered, https://sci2s.ugr.es/keel/pdf/algorithm/articulo/shapiro1965.pdf,
verified 200, 2026-07-27). **The paper's own opening statement of purpose, quoted verbatim:**

> "The main intent of this paper is to introduce a new statistical procedure for testing a complete
> sample for normality. The test statistic is obtained by dividing the square of an appropriate linear
> combination of the sample order statistics by the usual symmetric estimate of variance. This ratio is
> both scale and origin invariant and hence the statistic is appropriate for a test of the composite
> hypothesis of normality."

Why test normality before choosing a test at all: Mann-Whitney (and Kruskal-Wallis, Pack 09 §5) make no
assumption that the data are normally distributed, while a t-test (or one-way ANOVA) assumes the
populations being compared are approximately normal. Checking normality first — visually with a
histogram or QQ plot, and formally with Shapiro-Wilk — is how you decide which family of test is
appropriate in the first place, which is exactly this notebook's first learning objective (show the
paper's metrics are not normally distributed).

### 5.2 The standard criticism: large n rejects trivial departures

This is well-established, standard statistical caution rather than a single quotable primary source; it
is summarized consistently across the statistical-methods references checked in this session. The
mechanism: Shapiro-Wilk's power to detect *any* departure from normality — including departures far too
small to matter for the validity of a t-test or ANOVA, given the robustness those tests get from the
central limit theorem at large sample sizes — grows with sample size. At large n (checked sources
consistently place the threshold in the hundreds), Shapiro-Wilk can return a very small p-value (formally
"significant non-normality") for a dataset whose histogram and QQ plot look practically indistinguishable
from normal. The practical implication for the notebook: a Shapiro-Wilk result should always be read
alongside a visual check (histogram, QQ plot), not as a standalone verdict — especially on the large
per-project sample sizes involved in mining hundreds of OSS repositories.

---

## 6. Beginner misconceptions, with corrections

1. **"A significant result is an important result."** Wrong — see the ASA statement's Principle 5 (§2):
   "statistical significance is not equivalent to scientific, human, or economic significance." A tiny,
   practically meaningless difference can be statistically significant if the sample is large enough,
   and this notebook's entire second half (Cliff's delta) exists specifically to catch that trap.

2. **"p = 0.05 means there's a 5% chance the null hypothesis is true / a 5% chance the result is due to
   chance."** Wrong — see the ASA statement's Principle 2 (§2): a p-value "is a statement about data in
   relation to a specified hypothetical explanation, and is not a statement about the explanation
   itself." It is the probability of data this extreme *given* the null hypothesis, not the probability
   of the null hypothesis given the data.

3. **"A non-significant result (p > 0.05) means there's no difference between the groups."** Wrong — see
   Pack 09 §5.3 and Altman and Bland (1995): "absence of evidence is not evidence of absence." It may
   simply mean the sample was too small or the test too weak to detect a real difference that exists.

4. **"Mann-Whitney tests whether the medians of two groups differ."** Only true under an extra
   assumption (equal-shaped distributions differing only by a shift). In general it tests whether one
   distribution is stochastically larger than the other, which can be driven by differences in spread,
   not just center — see Hart (2001), §1.2.

5. **"Running 23 significance tests at the usual 0.05 threshold is exactly as safe as running one."**
   Wrong — see §3.1: with 23 independent tests at α = 0.05, there is roughly a 69% chance of at least
   one false positive by chance, even if every metric is truly identical between the groups being
   compared.

6. **"Bonferroni correction is basically free — it just makes the test more careful, with no downside."**
   Wrong — see Perneger (1998), §3.2: tightening the significance threshold to control false positives
   necessarily inflates the false-negative (type II error) rate, meaning genuinely real effects become
   harder to detect. It is a trade-off, not a pure improvement.

7. **"Effect size and p-value measure the same thing, just on different scales."** Wrong — a p-value is
   about how surprising the data would be under the null hypothesis (and depends heavily on sample
   size); an effect size like Cliff's delta is about the *magnitude* of the difference itself, and does
   not grow just because the sample got bigger. A study with a huge sample can find a "significant" but
   negligible-effect-size difference (small p, tiny delta); a study with a small sample can find a large
   true effect that fails to reach significance (large p, big delta).

8. **"Since Macbeth et al. (2011) is the paper cited for Cliff's delta's threshold numbers, those numbers
   must come from Macbeth et al."** Directly contradicted by reading the full text of Macbeth et al.
   (2011) in this session — see §4.2. The paper contains no numeric thresholds at all; the 0.147/0.33/
   0.474 bands trace, per independent technical sources, to Romano et al. (2006), a different and much
   harder-to-find paper. A citation existing in a reference list does not guarantee the cited paper
   actually contains the specific claim attached to it — always worth checking, as this pack did.

9. **"A Shapiro-Wilk test that rejects normality means you can't use that data at all."** Overstated —
   see §5.2. With large samples, Shapiro-Wilk detects even trivially small, practically harmless
   departures from normality. A rejection should be checked against a visual inspection (histogram, QQ
   plot) before concluding the departure is severe enough to matter for the analysis at hand.

10. **"Cliff's delta and Cohen's d are basically interchangeable effect-size measures — pick whichever
    is more familiar."** They answer related but different questions, and Cliff's delta is specifically
    the non-parametric choice: Cohen's d is a standardized *mean* difference (parametric, sensitive to
    the normality assumption Mann-Whitney is used precisely because the data fails), while Cliff's delta
    is a purely ordinal "how often does one group's value beat the other's" measure (§4.1) that makes no
    distributional assumption at all — which is exactly why it pairs naturally with Mann-Whitney rather
    than with a t-test.

---

## Facts this notebook may assert

1. Mann and Whitney (1947), "On a Test of Whether one of Two Random Variables is Stochastically Larger
   than the Other," *Annals of Mathematical Statistics* 18(1):50–60, is the original source of the
   Mann-Whitney U test. Source: Project Euclid,
   https://projecteuclid.org/journals/annals-of-mathematical-statistics/volume-18/issue-1/On-a-Test-of-Whether-one-of-Two-Random-Variables/10.1214/aoms/1177730491.full
   (verified 200, 2026-07-27).

2. Mann-Whitney is not, in general, a test of medians alone; it tests whether one distribution is
   stochastically larger than the other, and can detect differences in spread even when medians are
   identical. Source: Anne Hart (2001), *BMJ* 323:391–393, https://doi.org/10.1136/bmj.323.7309.391,
   summarized in §1.2; scipy's own official statement of the general two-sided hypothesis ("F(u) ≠ G(u)
   for at least one u"), fetched at
   https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.mannwhitneyu.html (verified 200,
   2026-07-27).

3. In the worked example (Group A = {5,8,12,15,20}, Group B = {2,6,9,11,14}), $U_A = 17$ and $U_B = 8$,
   computed both from rank sums and by direct pairwise counting, with $U_A + U_B = n_A n_B = 25$.
   [derived in this session]

4. scipy's `mannwhitneyu` defaults to `alternative='two-sided'` and `method='auto'`, where `'auto'`
   picks the exact permutation method whenever one sample has ≤8 observations and there are no ties, and
   the asymptotic normal approximation otherwise; the U value scipy returns for the second sample equals
   $n_x n_y - U_1$. Source: official scipy documentation, verified 200, quoted in §1.5.

5. The ASA's 2016 statement on p-values (Wasserstein and Lazar, *The American Statistician* 70(2):
   129–133) states six numbered principles, all quoted verbatim in §2, including "P-values do not
   measure the probability that the studied hypothesis is true" and "By itself, a p-value does not
   provide a good measure of evidence regarding a model or hypothesis." Source: read directly as
   rendered PDF pages, https://www.stat.berkeley.edu/~aldous/Real_World/ASA_statement.pdf (verified 200,
   2026-07-27).

6. With 23 independent tests at α = 0.05, the expected number of false positives under a global null is
   1.15, and the probability of at least one false positive is approximately 69.3%; the Bonferroni
   correction for 23 tests gives α = 0.05/23 ≈ 0.002174, which the paper rounds to 0.0022, matching
   `paper.txt:275` exactly. [derived in this session]

7. Perneger (1998), "What's wrong with Bonferroni adjustments," *BMJ* 316:1236–1238, states that
   Bonferroni's reduction in type I errors necessarily inflates type II errors, and recommends
   transparent reporting over blanket adjustment as an alternative. Source: read in full via PubMed
   Central, https://pmc.ncbi.nlm.nih.gov/articles/PMC1112991/ (verified 200, 2026-07-27), quoted in §3.2
   and §3.3.

8. Benjamini and Hochberg (1995), "Controlling the False Discovery Rate," *JRSS B* 57(1):289–300, is the
   standard citation for the false-discovery-rate alternative to Bonferroni, controlling the expected
   proportion of false positives among significant results rather than the probability of any false
   positive at all. Citation confirmed via independent bibliographic sources; full text not fetched in
   this session.

9. Cliff (1993), "Dominance Statistics: Ordinal Analyses to Answer Ordinal Questions," *Psychological
   Bulletin* 114(3):494–509, is the original source of Cliff's delta, an ordinal effect-size statistic.
   Citation confirmed via APA PsycNet's bibliographic record; full text not fetched in this session.

10. Macbeth, Razumiejczyk, and Ledesma (2011), "Cliff's Delta Calculator," *Universitas Psychologica*
    10(2):545–555 — the exact paper the OSS4SG paper cites (reference [31]) for its Cliff's delta
    thresholds — states the formula $Delta = \frac{\#(x_1>x_2) - \#(x_1<x_2)}{n_1 n_2}$ but **does not
    contain the numeric thresholds 0.147/0.33/0.474 anywhere in its text**, confirmed by reading the
    complete 11-page paper. Source: read in full at https://www.redalyc.org/pdf/647/64722451018.pdf
    (verified 200, 2026-07-27), detailed in §4.2.

11. The thresholds negligible < 0.147, small < 0.33, medium < 0.474, large ≥ 0.474 are attributed, by
    the official documentation of the R `effsize` package, to Romano, Kromrey, Coraggio, and Skowronek
    (2006), a Florida Association of Institutional Research conference presentation — not to Macbeth et
    al. (2011). Source: https://www.rdocumentation.org/packages/effsize/versions/0.8.1/topics/cliff.delta
    (verified 200, 2026-07-27) and https://cran.r-project.org/web/packages/effsize/effsize.pdf (verified
    200, 2026-07-27), quoted in §4.3. The Romano et al. 2006 paper's own full text could not be located
    as an accessible PDF in this session — flagged explicitly rather than fabricated.

12. In the worked example (§4.4, same data as fact 3), Cliff's delta = (17-8)/25 = 0.36, which classifies
    as "medium" under the Romano et al. (2006) thresholds. [derived in this session]

13. Shapiro and Wilk (1965), "An Analysis of Variance Test for Normality (Complete Samples),"
    *Biometrika* 52(3/4):591–611, introduces the W statistic for testing normality; the test's power to
    detect trivial, practically unimportant departures from normality grows with sample size, meaning
    large-n rejections should be checked visually before being treated as decisive. Source: read
    directly, https://sci2s.ugr.es/keel/pdf/algorithm/articulo/shapiro1965.pdf (verified 200,
    2026-07-27), quoted in §5.1.
