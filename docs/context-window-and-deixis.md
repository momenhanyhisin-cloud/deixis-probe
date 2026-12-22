# Context windows and deixis: what the model can and cannot resolve

Source: Robert Ghrist, *The Mathematics of Machine Intelligence* (Chinese translation, 2026-12-22), ch. 39–40, especially pp. 294–296, 301–305. Related knowledge units: K553–K570.

## The architectural constraint

A self-attention layer computes every token's new vector from all tokens in its context, with weights `softmax(k_j · q_i / sqrt(d))` recomputed for each input (pp. 294–296). Two consequences matter for deixis coding:

1. **The model sees only what is in the window.** If an antecedent lies before the window start, it is absent, not down-weighted. A pronoun with no antecedent inside the window must be coded as *antecedent outside window / unavailable*, not as *no antecedent* or *ambiguous*.
2. **Causal masks change what "context" means.** In a decoder with a causal mask, position `i` only sees tokens `1..i` (p. 304). For encoder models such as BERT, all positions are visible; for GPT-style models, only the prefix is. The coding manual must record which regime produced a judgment.

## Why attention weights are not a reading of salience

Attention weights are a distribution over positions, computed from queries and keys, dynamic per input, and discarded after the forward pass (p. 296). The book presents them as routing weights, not as explanations. Therefore a deixis coder must not treat "the model put high attention on the noun" as evidence that the model resolved the pronoun to that noun. Resolution is a behavioural claim and needs an independent probe (e.g., substituting the candidate antecedent and checking the output).

## Position and order

Without positional information, self-attention is equivariant to permuting tokens; reversing "the dog chased the cat" leaves the attention layer unable to tell who chased whom (p. 301). Rotary position encoding supplies relative offset `i - j`, not absolute order semantics (pp. 301–302). Hence a model can distinguish positions but is not guaranteed to represent grammatical roles; deixis coding must not infer role from position alone.

## Coding rules to add to the recode manual

- Record `context_regime`: `encoder_bidirectional`, `decoder_causal`, or `human_full_text`.
- Record `antecedent_location`: `within_window`, `before_window`, `after_window` (for causal models), or `not_present`.
- If `before_window` or `not_present`, code the item as `cannot_resolve_from_context`, not as `ambiguous_referent`.
- Never use raw attention weights as the justification field in a human recode row; use textual evidence or a controlled substitution probe.

## What this does not do

This is a coding-guideline note, not a change to the automatic agreement scripts. The double-coding data must still come from two independent human coders; no synthetic second coder is generated.
