# deixis-probe

[![ci](https://github.com/momenhanyhisin-cloud/deixis-probe/actions/workflows/ci.yml/badge.svg)](https://github.com/momenhanyhisin-cloud/deixis-probe/actions/workflows/ci.yml)

**Do English demonstratives track discourse activation? A test of one Columbia School hypothesis on 60 hand-collected tokens.**

The hypothesis comes from a Columbia School Linguistics data-collection assignment: *this/these* signal a referent currently activated in the discourse; *that/those* signal one that is not. The assignment deliberately stopped before testing it. This repository runs the test.

**Result: the hypothesis, as operationalised here, is not supported.** Under a manual semantic coding, window-active rates are 0.47 (proximal) vs 0.44 (distal), Fisher exact p = 1.00. Under a fully automatic lexical proxy, 0.15 vs 0.08, p = 0.69. The interesting part is *why* — see [REPORT.md](REPORT.md).

```bash
python -m deixis analyze                 # rerun the analysis (~0.1 s, pure stdlib)
python -m unittest discover -s tests     # 29 tests
python -m deixis.plots                   # regenerate the figure (needs matplotlib)
python -m deixis recode-template --out data/recode_template.csv   # blank 60-row recode sheet
python -m deixis agreement --a recode_A.csv --b recode_B.csv      # per-field agreement + kappa
python -m deixis disagreements --a recode_A.csv --b recode_B.csv --out disagreements.csv
python -m deixis probe-template --out data/probe_template.csv   # blank D-P1–D-P5 probe sheet
python -m deixis probe-check --csv data/probe_template.csv      # validate a completed probe sheet
```

No dependencies for the analysis itself: Python standard library only. Fisher's exact test is implemented from the hypergeometric distribution and checked against known reference values (including Fisher's tea-tasting example).

## Data

`data/tokens.csv` — 60 determiner tokens (this 22, that 20, these 13, those 5), 30 from Austen's *Pride and Prejudice* (1813, Project Gutenberg 1342) and 30 from Twain's *Adventures of Huckleberry Finn* (1885, Gutenberg 76). Each row carries the preceding sentence (P), target sentence (T) and following sentence (F). Both sources are public domain.

`data/manual_codes.csv` — the semantic coding: one judgement per token with a written justification. **Disclosure: the semantic coding was produced by a single AI-assisted coder, not by two independent human coders.** Every note is released so any reader can re-judge any token.

## What is tested

Activation is operationalised as *mentioned or evoked within the available window* — the preceding sentence plus the part of the target sentence before the demonstrative. That is all the context the released dataset carries, and it is the design's biggest limitation: the hypothesis itself says distal referents were mentioned *several sentences back*, i.e. outside this window. The report treats this asymmetry explicitly rather than hiding it.

Two codings, two standards of evidence:

| Coding | Proximal active | Distal active | Fisher p (2-sided) |
|---|---|---|---|
| semantic (manual) | 16/34 = 0.471 | 11/25 = 0.440 | 1.00 |
| lexical (automatic) | 5/34 = 0.147 | 2/25 = 0.080 | 0.69 |

The two codings agree on only 37/59 tokens (63%). 21 disagreements are lexical misses (synonym coreference, discourse deixis, morphological variants); 1 is a lexical false positive (a generic "a thing" matched as if it were the referent). The gap is a result in itself: **lexical recency is a poor proxy for discourse activation.**

## Data audit findings

Re-checking the 60 tokens against the collection's own inclusion criteria found:

- **Token 34** ("We hadn't ever been *this rich* before") is a degree adverb, not a determiner. It is excluded from all analyses (n = 59).
- **Token 57** ("find out something about *these two*") is an elliptical numeral NP, borderline against the pronoun exclusion. Kept in the main analysis, dropped in the sensitivity analysis.
- Five tokens are generic/kind-referring ("those young ladies who…", "one of these regular summer storms"). They are not discourse anaphora at all; dropping them changes nothing (0.52 vs 0.50, p = 1.00).

## Honest limits

1. One-sentence window: systematically undercounts activation, especially for distal forms.
2. n = 59, two 19th-century novels; Twain is literary dialect, not speech.
3. Single AI-assisted semantic coder; no inter-coder reliability.
4. A null result under this operationalisation is not a refutation of the hypothesis — it is a refutation of *this test of it*. The report says exactly which stronger test would be fair.

## Extension proposal

A separate proposal applies the same coding discipline to claim attribution in academic abstracts: do "this study / these results" and "that literature / those studies" mark own-study vs prior-work reference? It is a proposal only — no data, no result. See [`docs/claim-attribution-extension.md`](docs/claim-attribution-extension.md).

A second proposal turns the activation construct into a coding manual: unit type, information status, centering status, distance in EDUs, competitor antecedents, and bias controls. It is also a proposal only — no data, no result. See [`docs/discourse-activation-manual.md`](docs/discourse-activation-manual.md). The proposed fields are now consolidated into an executable manual and blank template in [`docs/recode-manual.md`](docs/recode-manual.md) and `data/recode_template.csv`; `python -m deixis agreement` checks two independent coding files for completeness and reports per-field Cohen's kappa. The template carries P/T/F context beside each row and contains no labels; `python -m deixis disagreements` exports only disagreeing cells for adjudication (with a blank `resolved_value` column). The original 60-token codes and results are unchanged.

A third proposal adds guardrails for agent-generated text: declare the unit of analysis (model / system / environment), record where the context came from, and do not treat a model's self-report as evidence of activation. See [`docs/agentic-guardrails.md`](docs/agentic-guardrails.md). It is also a proposal only.

A fourth proposal argues that deixis is a sentence-level semantic category rather
than a lexical property, and adds a `position` coding variable (topic / subject /
object / other) for the case where a corpus moves to a topic-prominent language.
See [`docs/deixis-as-sentence-category.md`](docs/deixis-as-sentence-category.md).
It is a proposal only and changes none of the 60 tokens. Checked against the
2025 fifth edition of *语言学纲要* on 2026-12-22: the note now keeps the textbook's
narrower formulation and does not generalise to a blanket 'topic-prominent' claim
(K162–K655).

A design note on **causal masks, KV cache and intervention probes** — why a causal
decoder cannot see `after_window` antecedents, why KV cache and FlashAttention change
memory rather than visibility or the attention formula, and a minimal-pair substitution
probe with fields D-P1–D-P5 — is in
[`docs/causal-masking-and-kv-cache.md`](docs/causal-masking-and-kv-cache.md). D-P1–D-P5
now have a template/validator (`probe-template`, `probe-check`); the 60 tokens are unchanged.

A design note on **clustering and mixture boundaries** — why K-means/GMM components, CRP/Dirichlet priors and PCA axes cannot be named as deixis types without a pre-registered external criterion — is in [`docs/clustering-and-mixture-boundaries.md`](docs/clustering-and-mixture-boundaries.md). It proposes D-C1–D-C5 and leaves the existing coding and probes unchanged.

A design note on **long context, attention and state capacity** — separating "inside the input window", "cached in KV" and "compressed into a fixed state", the bit-capacity limit of recurrent memory, and why a failed distant probe is not automatically a failed anaphor — is in [`docs/long-context-state-and-attention-probe-boundaries.md`](docs/long-context-state-and-attention-probe-boundaries.md). It proposes D-LC1–D-LC5 as reporting fields and leaves the 60 tokens unchanged.

## Related

[bias-lens](https://github.com/momenhanyhisin-cloud/bias-lens) (auditing AI-text detectors) and [veritext](https://github.com/momenhanyhisin-cloud/veritext) (auditable text consistency checking). Same philosophy: state the hypothesis, show the evidence, audit your own instrument, publish the null results.

## License

MIT. Corpus sentences derive from public-domain Project Gutenberg editions. The token selection and coding come from a Columbia School Linguistics introductory-course assignment by Jin Xi (2026).
