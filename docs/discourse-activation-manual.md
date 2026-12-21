# Discourse activation: a coding manual proposal

This note records what *Speech and Language Processing* (3rd ed. draft, Jurafsky & Martin, 2026-01-06) changes in how `deixis-probe` should operationalise "activation". It is a proposal. It adds no new data and no new result.

## What the textbook adds

The current probe codes activation as "mentioned or evoked in the preceding sentence plus the pre-demonstrative part of the target sentence". That is a **lexical recency** proxy. The textbook separates several things that the proxy merges:

- **Information status**: discourse-new, hearer-new, discourse-old, inferrable; definite NPs can introduce an entity by bridging rather than by mention (SLP3 ch. 23, PDF pp. 533–534).
- **Centering**: Cb (backward-looking center), Cf (forward-looking centers), Cp (preferred center); Continue / Retain / Shift describe how the center moves (ch. 24, pp. 568–570).
- **Entity grid**: a sentence × entity matrix of grammatical roles, used as a coherence representation (ch. 24, pp. 570–572).
- **Mention type**: pronoun, proper name, definite description, demonstrative determiner, and generic/kind-referring uses are not the same kind of mention (ch. 23, pp. 537–538).
- **Bias**: coreference systems perform worse on anti-stereotypical gender/occupation pairs (WinoBias, GAP; ch. 23, pp. 554–555).

The probe already noticed that one token ("this rich") is a degree adverb and five tokens are generic/kind-referring. The textbook explains why these are not edge cases to patch: they belong to different information-status categories and should be coded, not silently dropped.

## Proposed coding fields

For each demonstrative token, code:

| Field | Values |
|---|---|
| `unit_type` | `determiner`, `pronoun`, `degree_adverb`, `elliptical_NP`, `other` |
| `mention_type` | `pronoun`, `proper_name`, `definite_NP`, `demonstrative`, `generic`, `other` |
| `information_status` | `discourse_new`, `hearer_new`, `discourse_old`, `inferrable` |
| `grammatical_role` | `subject`, `object`, `possessor`, `other` |
| `centering_status` | `Cb_continue`, `Cb_retain`, `Cb_shift`, `no_antecedent` |
| `distance` | number of sentences and EDUs since last mention |
| `competitor` | whether another entity is more salient in the window |
| `genre` | novel, dialogue, academic, other |

The window should be defined in **elementary discourse units (EDUs)** or sentences, not "whatever the CSV carries". If the hypothesis says distal referents were mentioned several sentences back, a one-sentence window is not a fair test; either extend the window or state that the test is only about immediate activation.

## Hypotheses that can be tested

- H1: proximal demonstratives are more often `Cb_continue` than distal ones.
- H2: distal demonstratives are more often `Cb_shift` or `inferrable` than proximal ones.
- H3: the proximal/distal asymmetry is larger in dialogue than in 19th-century narrative.
- H4: the lexical proxy's errors concentrate in `inferrable`, `bridging`, and generic mentions.

These are hypotheses, not findings. The existing null result remains a null result under the old operationalisation.

## Bias and reliability controls

1. **Blind coding**: the coder should not see the expected direction or the hypothesis label while coding.
2. **Two coders**: report Cohen's kappa for `information_status` and `centering_status`. If agreement is low, revise the manual before testing.
3. **No single AI coder as gold**: the current disclosure says the semantic coding is one AI-assisted coder. That is a limitation, not a reference standard.
4. **Stratified sample**: include dialogue and academic text if the claim is about English demonstratives in general; two novels cannot carry that generalisation.

## Boundary

- The textbook's centering rules were developed for English and depend on grammatical role order; they may need adaptation for literary dialogue.
- A category change can turn a null result into a positive one or back. That is why the manual and the window should be pre-registered before re-coding.
- This note does not claim the original hypothesis is false; it claims the original test was under-specified.

## Source

Jurafsky, Daniel, and James H. Martin. *Speech and Language Processing*. 3rd ed. draft, 2026-01-06, ch. 23 (pp. 533–538, 554–555), ch. 24 (pp. 568–572). Page numbers are PDF pages. Nature: `[original]` for the textbook categories; `[proposal]` for the coding manual. Evidence strength: strong for the categories, weak for the untested H1–H4.