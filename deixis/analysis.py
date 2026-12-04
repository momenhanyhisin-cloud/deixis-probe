"""Main analysis: test the activation hypothesis under two codings.

Hypothesis (from the data-collection assignment, stated before any testing):
this/these signal a referent currently activated in the discourse; that/those
signal a referent that is not. Operationalised here as: the referent is
mentioned or evoked within the available window (P + T-before-token).

Prediction under test: the window-active rate is higher for proximal
(this/these) than for distal (that/those) forms.

Two codings are analysed:
  lexical  -- automatic head-word match (deixis.lexical), fully reproducible
  semantic -- manual coreference judgement (data/manual_codes.csv),
              single AI-assisted coder, notes released for re-judgement

Sensitivity analyses: drop the degree-adverb token (34, a collection error),
and additionally drop generic/kind-referring tokens and the elliptical NP.
"""

from __future__ import annotations

import json
from pathlib import Path

from .data import ROOT, Token, check_integrity, load_manual, load_tokens
from .lexical import lexical_active
from .stats import fisher_two_sided, odds_ratio, wilson


def _table(tokens, codes) -> dict:
    """2x2: group (proximal/distal) x active (1/0)."""
    a = sum(1 for t in tokens if t.group == "proximal" and codes[t.id] == 1)
    b = sum(1 for t in tokens if t.group == "proximal" and codes[t.id] == 0)
    c = sum(1 for t in tokens if t.group == "distal" and codes[t.id] == 1)
    d = sum(1 for t in tokens if t.group == "distal" and codes[t.id] == 0)
    n1, n2 = a + b, c + d
    return {
        "table": [[a, b], [c, d]],
        "proximal_rate": round(a / n1, 4) if n1 else None,
        "distal_rate": round(c / n2, 4) if n2 else None,
        "proximal_n": n1, "distal_n": n2,
        "proximal_wilson95": [round(x, 4) for x in wilson(a, n1)],
        "distal_wilson95": [round(x, 4) for x in wilson(c, n2)],
        "fisher_two_sided_p": round(fisher_two_sided(a, b, c, d), 6),
        "odds_ratio": odds_ratio(a, b, c, d),
    }


def run() -> dict:
    tokens = load_tokens()
    problems = check_integrity(tokens)
    if problems:
        raise RuntimeError("data integrity failed: " + "; ".join(problems))
    manual = load_manual()

    lex = {t.id: lexical_active(t) for t in tokens}
    sem = {i: int(r["active"]) for i, r in manual.items() if r["active"] != ""}
    excluded = [i for i, r in manual.items() if r["active"] == ""]
    generic = [i for i, r in manual.items() if r["generic"] == "1"]
    elliptical = [i for i, r in manual.items() if r["flag"] == "elliptical"]

    kept = [t for t in tokens if t.id not in excluded]
    strict = [t for t in kept if t.id not in generic + elliptical]

    by_source = {}
    for src in sorted({t.source for t in kept}):
        sub = [t for t in kept if t.source == src]
        by_source[src] = {
            "semantic": _table(sub, sem),
            "lexical": _table(sub, lex),
        }

    agree = sum(1 for t in kept if lex[t.id] == sem[t.id])
    disagreements = [
        {"id": t.id, "form": t.form, "head": t.head,
         "lexical": lex[t.id], "semantic": sem[t.id],
         "note": manual[t.id]["note"]}
        for t in kept if lex[t.id] != sem[t.id]
    ]

    return {
        "n_tokens": len(tokens),
        "excluded": {"ids": excluded, "reason": "degree adverb, not determiner"},
        "generic_ids": generic,
        "elliptical_ids": elliptical,
        "main": {
            "semantic": _table(kept, sem),
            "lexical": _table(kept, lex),
        },
        "sensitivity_no_generic_no_elliptical": {
            "semantic": _table(strict, sem),
            "lexical": _table(strict, lex),
        },
        "by_source": by_source,
        "coding_agreement": {
            "n": len(kept), "agree": agree,
            "rate": round(agree / len(kept), 4),
            "disagreements": disagreements,
        },
        "per_token": [
            {"id": t.id, "form": t.form, "head": t.head, "source": t.source,
             "group": t.group, "lexical": lex[t.id],
             "semantic": sem.get(t.id), "note": manual[t.id]["note"]}
            for t in tokens
        ],
    }


def main() -> None:
    res = run()
    out = ROOT / "results" / "activation.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(res, ensure_ascii=False, separators=(",", ":")) + "\n",
                   encoding="utf-8")
    print(f"wrote {out}\n")
    for name in ("semantic", "lexical"):
        m = res["main"][name]
        a, b = m["table"][0]
        c, d = m["table"][1]
        print(f"{name:9s} proximal {a}/{a+b} = {m['proximal_rate']:.3f}   "
              f"distal {c}/{c+d} = {m['distal_rate']:.3f}   "
              f"Fisher p = {m['fisher_two_sided_p']:.4f}")
    print(f"\ncoding agreement: {res['coding_agreement']['agree']}"
          f"/{res['coding_agreement']['n']}")
