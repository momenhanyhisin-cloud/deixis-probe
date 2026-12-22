# Causal masks, KV cache and intervention probes for deixis

This design note extends `context-window-and-deixis.md` with implementation
details from jshn9515, *Deep Learning Notes* (chs. 9, 10, 18; K745–K753,
K759–K761). The design part changes no existing rule or coding template and
none of the 60 coded tokens; section 5 adds an opt-in template/validator.

## 1. Three implementation facts that affect coding

**Causal mask.** A decoder's self-attention adds an upper-triangular mask before
softmax, so position `i` attends only to positions `1..i` (K760). During
training the whole sequence is processed in parallel, but the mask prevents
position `i` from reading any future token; removing the mask would leak the
label "the next token". Consequence for the manual: `after_window` is not a
"weak" antecedent for a causal decoder — it is invisible, exactly like an
antecedent that is not in the text.

**KV cache.** At generation step `t`, keys and values of earlier tokens do not
change, so they are cached and only the new token's query (and key/value) is
computed (K749). The cache is a memory optimisation. It does not enlarge the
context window, and it does not change which tokens position `t` can see. A
sliding-window cache that discards old entries, however, *does* turn previously
visible antecedents into `before_window` items; that must be recorded as an
implementation detail, not as a property of the text.

**Attention weights are dynamic routing.** Query–key scores are scaled by
`1/sqrt(d_k)` to keep the softmax from saturating, then normalised to sum to 1
(K747). The resulting weights are re-computed for every input and every layer.
They are not a stored property of a token and not a probability that an
antecedent is correct.

## 2. What FlashAttention does not change

FlashAttention tiles Q, K, V into SRAM and maintains a running maximum and
normaliser (online softmax); it changes memory traffic, not the attention
formula (K750). Its backward pass recomputes intermediate score/probability
blocks instead of storing the full matrix (K751). Therefore a difference in
speed or memory between two implementations is not evidence that one "sees"
coreference better. Only a behavioural probe can support that claim.

## 3. A minimal substitution probe (proposal D-P1–D-P5)

To test whether a decoder resolves a pronoun to candidate antecedent A rather
than B, use a minimal-pair substitution and measure the model's next-token
distribution, not its attention map:

- **D-P1 Minimal pair.** Build two prompts identical except that candidate A is
  replaced by a same-category, same-length, same-position distractor. Keep the
  prefix before the pronoun identical.
- **D-P2 Target measure.** Define in advance what output counts as resolution
  (e.g., probability assigned to a name-repeat continuation, or a forced-choice
  score between two continuations). Report the measure and its normalisation.
- **D-P3 Controls.** Include (a) a swapped-roles control where A and B exchange
  grammatical roles, (b) a no-antecedent control, and (c) a distractor outside
  the context window. The three should not be pooled.
- **D-P4 Cache and regime.** Record `context_regime` (`decoder_causal`), cache
  type (`full` or sliding window with size), model checkpoint, and decoding
  temperature (if sampling) or `greedy` (if argmax). Greedy output is a point
  estimate, not a probability.
- **D-P5 Report the null.** If swapping A and B does not change the measure
  beyond seed/decoding noise, record "no behavioural resolution detected"; do
  not fall back on attention weights as a positive result.

## 4. Relationship to the recode manual

The existing `position` variable (topic / subject / object / other) records
syntactic-discourse position; this note adds no new human-code field. It only
says: when an automatic or model-assisted probe is reported alongside human
codes, the probe must name the mask, cache and measure. A model's self-report
("I resolved it to A") remains inadmissible as evidence, as stated in
`agentic-guardrails.md`.

## 5. Implemented: `probe-template` / `probe-check`

D-P1–D-P5 are now a reporting gate in `deixis/probe.py`:

```bash
python -m deixis probe-template --out data/probe_template.csv
python -m deixis probe-check --csv data/probe_template.csv
```

One CSV row is one minimal pair: `prompt_a`/`prompt_b` (D-P1), a named `measure`
with four numbers `measure_base`, `measure_swap_roles`, `measure_no_antecedent`
and `measure_outside_window` (D-P2, D-P3), `checkpoint`/`cache_type`/
`cache_window`/`decoding`/`temperature`/`seed` (D-P4), and `null_reported`/
`notes` for the null result (D-P5). The checker rejects an empty table, duplicate
ids, identical prompts, non-numeric measures, a sliding cache without a window,
or sampled decoding without temperature and seed. Exit 0 means complete, 1 means
incomplete. It is a template/validator only: no model is run and none of the 60
tokens are changed.
