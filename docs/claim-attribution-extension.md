# Extension proposal: claim attribution in academic abstracts

**Status: proposal. No data have been collected and no result is reported here.**

The current probe tests whether English demonstratives track discourse activation in two novels. A second, narrower question comes from the 2026 reading batch. In the overreaching-causal-claims study (Isch et al., 2026), coders counted causal language only when it was about the paper's own new empirical finding; statements about background literature were excluded. That is an attribution judgement: whose claim is this?

Demonstratives may carry part of that work. "This study" and "these results" usually point at the current paper; "that literature" and "those studies" usually point at prior work. If so, proximal forms should be more common with own-study nouns and distal forms with prior-work nouns.

## Proposed design

- **Sample.** 60 determiner tokens (this, that, these, those) from open-access social science abstracts, balanced across the four forms where possible. Keep the preceding sentence and the target sentence, as in the current probe.
- **Coding.** For each token, code the referent as `own_study`, `prior_work`, `other`, or `unclear`, with a written justification.
- **Reliability.** Two independent human coders. Report Cohen's kappa. If only one coder is available, label the result exploratory, as the current probe does.
- **Test.** Fisher exact test on proximal vs distal by own-study vs prior-work. Report the 2×2 table, not only the p value.
- **Confound check.** Separate noun type from demonstrative form: "this literature" and "these studies" exist, so the test should compare forms within the same noun class as well as overall.

## What would count as a finding

A higher own-study rate for proximal forms than distal forms, with the same direction inside the noun classes. A null result is still a result: it would suggest that attribution in abstracts is carried by the noun (study, literature) more than by the demonstrative.

## Boundary

This is a probe about academic text, not about the novel sample in this repository. It does not test the Columbia School activation hypothesis directly. It is listed here because it reuses the same coding discipline and the same honest-null-result format.

## Source

Isch, C., Dörr, T., Fasching, N., Jennings, G., & Watts, D. J. (2026). *Quantifying the prevalence and impact of overreaching causal claims in social science*. Nature Human Behaviour. DOI: 10.1038/s41562-026-02553-x.
