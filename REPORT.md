# Testing a discourse-activation hypothesis for English demonstratives

Jin Xi — December 2026

## Abstract

A Columbia School Linguistics data-collection assignment proposed, but did not test, the hypothesis that *this/these* signal a discourse-activated referent while *that/those* signal one that is not. We test it on the assignment's 60 hand-collected determiner tokens from Austen (1813) and Twain (1885), operationalising activation as mention-or-evocation within the available one-sentence window, under two codings: a fully automatic lexical proxy and a manual semantic coding with released justifications. **Neither coding supports the hypothesis**: semantic 0.471 vs 0.440 (Fisher exact p = 1.00), lexical 0.147 vs 0.080 (p = 0.69). We argue the null is informative in three ways: the one-sentence window is structurally biased against the hypothesis's own definition of distal reference; lexical recency is a poor proxy for activation (63% coding agreement); and several uses (generic kind-reference, cataphoric *that*, discourse deixis with either form) fall outside the anaphoric frame the hypothesis assumes. We also audit the dataset itself and find one collection error (a degree adverb collected as a determiner). A fair test needs a wider window and a second human coder; we specify it.

## 1. The hypothesis and its origin

The source assignment collected 60 tokens of demonstrative determiners and stated, verbatim in substance: *this and these signal a referent that is currently activated in the discourse, while that and those signal a referent that is not; the contrast is not physical distance.* It offered two predictions: a referent first introduced in the target sentence should favour *this*; a referent last mentioned several sentences earlier should favour *that*. The assignment stopped before testing. This report is the test.

The framework matters for how the test is built. Columbia School analysis posits sparse, monosemic meanings and explains non-random distributions; it does not pre-assign syntactic categories. "Activation" is therefore not taken as a given category but operationalised explicitly, and the operationalisation — not the theory — is what the data can refute.

## 2. Operationalisation

**Window.** Each released token carries three consecutive sentences: P (preceding), T (target), F (following). The measurable context is P plus the part of T before the demonstrative. F is never used for coding (it is future context).

**Lexical coding (automatic).** The head word — the first word after the demonstrative, as recorded at collection — is matched against the window's words after minimal normalisation (lowercase, strip plural *-s*). No stemming, no synonyms. Fully reproducible from the CSV.

**Semantic coding (manual).** A token is active (=1) iff the referent of the demonstrative NP is mentioned or evoked in the window, via exact or synonym/metaphor coreference, pronominal reference in P, discourse deixis (the referent *is* the content of P or T-before), or explicit naming of the same time or place. Generic/kind-reference ("those young ladies who…", "one of these X") is coded 0 and flagged: a kind is not a discourse referent. Cataphoric tokens (referent first specified at or after the token) are coded 0. Every judgement carries a written note in `data/manual_codes.csv`.

**Disclosure.** The semantic coding is by a single AI-assisted coder. There is no inter-coder reliability. The notes are released precisely so that any reader can re-judge any token and recompute the tables.

**Test.** 2×2 table, form group (proximal/distal) × active (1/0). Two-sided Fisher exact test, implemented from the hypergeometric distribution in pure standard-library Python and verified against known reference values (tea-tasting p = 0.485714; [[1,9],[11,3]] p = 0.002759). Wilson 95% intervals for proportions. No asymptotic tests at these sample sizes.

## 3. Data audit

Before testing, the 60 tokens were re-checked against the collection's own inclusion criteria (determiner + noun only; pronouns, relative and complementizer *that* excluded).

- **Token 34**, "We hadn't ever been *this rich* before in neither of our lives": *this* is a degree adverb modifying an adjective, not a determiner. The collection's filter (next word not a function word) could not catch it because *rich* is a content word. **Excluded from all analyses; n = 59.**
- **Token 57**, "find out something about *these two*": elliptical numeral NP, borderline against the pronoun exclusion. Kept in the main analysis; dropped in sensitivity.
- **Five generic tokens** (27, 28, 29, 52, 53): kind-referring, not discourse-anaphoric. Kept in the main analysis (coded 0); dropped in sensitivity.
- The first-occurrence rule for locating the target form in T (the CSV lost the original bolding) was verified against the recorded head word for all 60 tokens: 60/60 match.

Register counts in the released data are 5 dialogue / 55 narration. (A circulated summary memo said 6/54; the CSV and the assignment table agree on 5/55, and the data files take precedence.)

## 4. Results

Main analysis, n = 59 (34 proximal, 25 distal):

| Coding | Proximal active | Distal active | Fisher p | Wilson 95% (prox / dist) |
|---|---|---|---|---|
| semantic | 16/34 = 0.471 | 11/25 = 0.440 | 1.00 | [0.31, 0.63] / [0.27, 0.63] |
| lexical | 5/34 = 0.147 | 2/25 = 0.080 | 0.69 | [0.06, 0.30] / [0.02, 0.25] |

Sensitivity (also dropping generic and elliptical tokens, n = 53): semantic 16/31 = 0.516 vs 11/22 = 0.500, p = 1.00. The null is not an artefact of the borderline tokens.

By source (semantic coding, descriptive only):

| Source | Proximal active | Distal active |
|---|---|---|
| Austen | 10/16 = 0.625 | 6/14 = 0.429 |
| Twain | 6/18 = 0.333 | 5/11 = 0.455 |

The direction reverses between the two novels. With these cell sizes nothing is significant (p = 0.46 and 0.70), but the pattern is consistent with the assignment's own expectation that Austen's formal third-person narration and Twain's dialect first-person narration should not behave alike, and it warns against pooling sources without checking.

Coding agreement: 37/59 (63%). Of the 22 disagreements, 21 are lexical misses — synonym coreference (*friends* → *these young men*), metaphor (*them that's left behind* → *these yer poor little lambs*), discourse deixis (*with these words* referring to P itself), morphological variants (*danced* → *those dances*) — and 1 is a lexical false positive: token 39's window contains "he'd do **a thing**" (generic habitual), which the proxy matches as if it were Tom's plan.

![Window-active rates by form group under both codings](figures/activation_rates.svg)

## 5. Why the null is informative

**5.1 The window is biased against the hypothesis's own definition.** The hypothesis says distal referents were last mentioned *several sentences earlier*. A one-sentence window cannot see those mentions, so it codes them inactive — which is what the hypothesis predicts for *that/those*. But it equally cannot see proximal referents anchored in the wider scene or chapter (tokens 9, 12, 37, 55, 58, 59: the elopement, the meeting, the Wilks family, the king and the duke — all highly active in the wider discourse, all coded 0 here). The test therefore measures *immediate lexical/semantic recency*, not discourse activation in the CSL sense. A null under this measure does not refute the hypothesis; it refutes the claim that immediate-window recency is what the proximal/distal contrast encodes.

**5.2 Distal forms with clearly active referents exist and are not rare.** *On that account* (13) refers to the reason given in the immediately preceding sentence. *By that means* (15), *of that nature* (16), *of that kind* (17), *in that direction* (19) all point at content inside the window. Eleven of 25 distal tokens are window-active under the semantic coding. Whatever the proximal/distal contrast encodes, it is not a simple active/inactive switch.

**5.3 The prediction "new referent → this" fails in both directions.** Cataphoric *this* exists as predicted (6: *this comfort*, specified by the following clause; 33: *this thing*, elaborated after the token). But cataphoric *that* also exists (22: *act in that manner, which will… constitute my happiness* — the manner is specified by the following relative clause). First introduction does not select the form by itself.

**5.4 Some uses are not anaphora at all.** Five tokens are generic kind-reference (*those young ladies who…*, *one of these regular summer storms*). They appeal to shared knowledge, not to discourse mention. A meaning hypothesis for the demonstrative system must either cover them with the same sparse meaning or argue for homonymy — deleting them silently, as a frequency count would, hides the hardest data.

**5.5 Lexical recency is a weak instrument.** The automatic proxy fires on 7/59 tokens and is wrong about the referent in at least 2 of those 7 (39: generic *a thing*; 46: P's *place* is the raft, the token's *place* is the town — right value, wrong antecedent). Any study that operationalises activation as head-word overlap is measuring its instrument, not the language. This is the same lesson bias-lens found for AI-text detectors, in a different domain.

## 6. What a fair test would look like

1. **Wider window.** Re-extract the same tokens from the full Gutenberg texts with ±5 sentences (or the whole chapter) of context, and code activation at several distances. The hypothesis then makes a *graded* prediction: proximal mass at short distances, distal mass at long ones. That is testable with the full texts, which are public domain.
2. **Second coder.** Two independent human coders on the same window, with Cohen's κ reported before any hypothesis test.
3. **More sources, balanced registers.** The present sample is 55/60 narration from two 19th-century novels; contemporary speech and non-fiction are absent.
4. **Pre-registered coding rules.** The rules in §2 were fixed before coding but by the same (AI-assisted) coder who wrote them; a stronger design separates rule author and coder.

None of these are done here. This report's claim is narrower: *under the released data and the stated operationalisation, the activation hypothesis is not supported, and the reasons are identifiable.*

## 7. Reproduction

```bash
python -m deixis analyze                 # writes results/activation.json
python -m unittest discover -s tests     # 16 tests, including Fisher reference values
python -m deixis.plots                   # figures/activation_rates.{svg,png}
```

The analysis is pure standard library and deterministic; `results/activation.json` in the repository is byte-identical to a fresh run.

## References

- Austen, Jane. *Pride and Prejudice*. 1813. Project Gutenberg eBook 1342.
- Twain, Mark. *Adventures of Huckleberry Finn*. 1885. Project Gutenberg eBook 76.
- Columbia School Linguistic Society, *Introduction to Columbia School Linguistics* (introductory course, Sept–Oct 2026). Data-collection assignment by Jin Xi, 4 November 2026 — the source of the tokens and the hypothesis.
- Diver, William. "Theory." 1995. *Language: Communication and Human Behavior: The Linguistic Essays of William Diver*, edited by Alan Huffman and Joseph Davis, Brill, 2012, pp. 445–519.
- Fisher, Ronald A. *The Design of Experiments*. Oliver and Boyd, 1935. (The tea-tasting example used as a test vector.)
