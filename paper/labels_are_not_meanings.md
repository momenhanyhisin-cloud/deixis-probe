# Labels Are Not Meanings: A Columbia School Critique of NLP Evaluation Constructs, and a Construct-Stability Audit

**Jin Xi** · Zhengzhou University · research note / theory draft (companion to `deixis-probe`, `bias-lens`, `evidex`)

**Status: proposal, not yet empirically tested.** The S metric and flip-rate distributions
below are defined and illustrated from released audits, but no dedicated empirical study of
S has been run; see the expansion protocol for the pre-registered plan.

> Label key: [F] = fact grounded in a cited source or in the author's released repositories;
> [P] = the author's proposal (original to this note); [D] = derived calculation from a
> reported number; [I] = inference, explicitly flagged. Nothing here is presented as an
> established empirical result beyond what the repositories already report.

## Abstract

NLP evaluation treats its labels ("AI-generated", "SUPPORT", "toxic", "fluent") as fixed
categories whose meaning is given by definition. Columbia School (CS) linguistics treats
linguistic forms as *signals* whose meanings must be validated by their distribution in real
discourse, and rejects a priori categories [F]. We argue this is exactly the missing move in
evaluation validity: an evaluation label is a signal, and its meaning is only as stable as its
distribution across meaning-preserving context changes. We propose a **construct-stability
audit**: hold the target construct constant by design, vary context (register, paraphrase,
language), and measure how often the instrument's label flips. A label that flips under
meaning-preserving change is tracking a contextual signal, not the construct it names. We
illustrate with two released audits (register flip in bias-lens; lexical non-transfer in
evidex) and give a pre-registerable metric and reporting contract. The contribution is a
bridge, not a new dataset: it turns a functional-linguistic tenet into a testable validity
criterion for evaluation instruments.

## 1 What Columbia School actually claims [F]

The Columbia School, founded by William Diver at Columbia in the mid-1960s, analyses actual
discourse rather than introspective sentences, and treats grammatical forms as signals of
meanings that contribute to communication [F: @csling]. Its analyses
are corpus-based and functional: the communication function constrains grammatical hypotheses
[F]. Reid argues Diver's signal–meaning pair is Saussure's linguistic sign, and the grammatical
system the functional equivalent of langue [F: @reid2006]. Practitioners reject a priori
categories: Stern reanalysed English -self pronouns not as "reflexive" but as a constant signal
of insistence on a referent, and Gorup analysed Serbo-Croatian *se* as a signal in a semantic
substance (participant focus) rather than via reflexive/impersonal/middle categories [F: @davis2006]. The methodological core: **a category is a hypothesis
about distribution, not a definition** [F/I: this gloss is the author's summary of the cited
practice].

## 2 The mismatch in NLP evaluation [P]

Evaluation benchmarks invert this. A label is stipulated ("this text is AI-generated"), an
instrument is fitted to reproduce it, and a single marginal score (AUC/accuracy) is reported.
The label's *meaning* is never validated against its distribution across contexts. Yet the
released audits show the label behaves like a context-sensitive signal: a perplexity detector's
"AI-generated" flag rate moves 0.50 → 0.90 when only register changes and authorship is held
constant [F: bias-lens REPORT]; a lexical claim–evidence signature that is perfect on templated
pairs collapses on paraphrased real abstracts [F: evidex README]. In CS terms, the instrument
has learned a signal (register distance; term overlap) and the benchmark has mislabelled that
signal as the construct (authorship; support) [P].

## 3 Proposal: the construct-stability audit [P]

**Setup.** Instrument f, intended construct K, and a family T of *meaning-preserving*
transformations with respect to K (register rewrite holding authorship constant; paraphrase
holding entailment constant; round-trip translation holding content constant). Each t in T is
constructed so that K is unchanged by design — this is the counterfactual control that wild
data cannot provide.

**Metric.** flip-rate(f, t) = fraction of items whose f-label changes under t. Define
construct stability S(f, T) = 1 − max_t flip-rate(f, t), reported with a paired bootstrap CI
and with per-transformation rates, never only the max. Pre-register T and a minimum acceptable
S before fitting f.

**Reading.** High S means the label is stable under meaning-preserving change — evidence it
tracks K. Low S means the label is a contextual signal; the instrument should either be
re-scoped (report what it actually measures) or abstain. This generalises "stratified flag
rates" from a reporting nicety into a *validity criterion* [P].

## 4 Worked illustrations (released numbers only)

**bias-lens.** T = {formal→casual register rewrite}, K = machine authorship (held constant: one
model). Reported flag rates 0.50 (formal) vs 0.90 (casual), paired gap −0.40 with bootstrap 95%
CI [−0.80, 0.00] [F]. **This gap is not a flip-rate.** It is the difference between two marginal
flag rates; flip-rate counts items whose label changes *within a matched pair*. The two coincide
only under conditions we have not established, so we deliberately report **no point estimate of
S** for bias-lens [D]. What the released numbers license is the qualitative reading: at n = 10 the
"AI-generated" label is not validated as authorship, and the next step is a paired design that
computes flip-rate item by item rather than differencing two rates. We report the gap, not a
claim of proven bias.

**evidex.** T = {templated→real paraphrase}, K = support. The lexical signature gives every
synthetic SUPPORT/CONTRADICT bm25_norm 1.000 but real best-candidate 0.860 (rank 1), and only
1/1132 real pairs reaches 80% span coverage [F]. No flip-rate is computable without human
labels, so we report *non-transfer* qualitatively and gate S behind annotation [F]. The audit
thus also tells us when a stability number is not yet licensable — consistent with the
negative-complete principle.

## 5 Why this is a Columbia School move [P/I]

CS validates a meaning by showing the signal's distribution is explained by that meaning
across authentic contexts [F]. The construct-stability audit is the evaluation-side analogue:
validate a label by showing its assignment is explained by the construct across
meaning-preserving contexts, and treat systematic flips as evidence the label names a different
signal. This imports CS's anti-a-priori stance into benchmark design: labels become hypotheses
to be distributionally tested, not definitions to be fitted [P]. It also reframes the
author's earlier deixis work: testing whether a deictic "activation" hypothesis survives
contact with coded data [F: deixis-probe] is the same epistemic move applied to a linguistic
category rather than an evaluation label [I].

## 6 Limitations and falsifiability [P]

1. "Meaning-preserving" is itself a construct; T must be validated (e.g., human judgement that
   register rewrite preserves authorship) or the audit inherits the same validity problem.
2. S depends on the chosen T; a narrow T can overstate stability. Pre-registration and multiple
   T families are required.
3. Small samples: no S is reported for the released bias-lens numbers; once a paired design
   exists, its CI at n = 10 will be wide. The audit reports power, not certainty.
4. Falsifier: if an instrument shows high S across diverse, validated T yet still errs on
   held-out construct ground truth, stability is insufficient and the criterion must be
   augmented (e.g., with calibration or causal probes). We state this in advance.

## 7 Conclusion

Treating evaluation labels as CS signals turns validity from an assumption into a
distributional test. The construct-stability audit is a small, pre-registerable, reproducible
criterion that any evaluation instrument can report alongside its score. It is offered as a
proposal with two released illustrations and an explicit falsifier, not as an established law.

## References
