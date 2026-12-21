"""Recoding template and double-coding agreement for the proposed scheme.

This module implements the workflow described in ``docs/recode-manual.md`` and
``docs/discourse-activation-manual.md``. It produces a *blank* template (no
labels are invented) and computes per-field agreement and Cohen's kappa for two
completed coding files.

The original ``data/manual_codes.csv`` and every number in ``REPORT.md`` are
untouched: the recode is a separate, prospective instrument.
"""

from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path

from .data import TOKENS, load_tokens

# Ordered fields that two coders must fill independently. `note` is free text
# and is not part of agreement; `form` is context copied from tokens.csv.
FIELDS = [
    "unit_type",
    "mention_type",
    "information_status",
    "grammatical_role",
    "centering_status",
    "distance_sentences",
    "competitor",
    "position",
]

DOMAINS = {
    "unit_type": ["determiner", "pronoun", "degree_adverb", "elliptical_NP", "other"],
    "mention_type": ["pronoun", "proper_name", "definite_NP", "demonstrative", "generic", "other", "NA"],
    "information_status": ["discourse_new", "hearer_new", "discourse_old", "inferrable", "NA"],
    "grammatical_role": ["subject", "object", "possessor", "other", "NA"],
    "centering_status": ["Cb_continue", "Cb_retain", "Cb_shift", "no_antecedent", "NA"],
    "competitor": ["0", "1", "NA"],
    "position": ["topic", "subject", "object", "other", "NA"],
}

CONTEXT_COLS = ["preceding_sentence", "target_sentence", "following_sentence"]
HEADER = ["id", "form"] + CONTEXT_COLS + FIELDS + ["note"]


class RecodeError(ValueError):
    """Invalid template, incomplete coding, or mismatched coder files."""


def template_rows(tokens_path: Path = TOKENS) -> list[dict]:
    rows = []
    for t in load_tokens(tokens_path):
        row = {
            "id": str(t.id),
            "form": t.form,
            "preceding_sentence": t.p,
            "target_sentence": t.t,
            "following_sentence": t.f,
            "note": "",
        }
        row.update({f: "" for f in FIELDS})
        rows.append(row)
    return rows


def write_template(out: Path, tokens_path: Path = TOKENS) -> Path:
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=HEADER)
        w.writeheader()
        w.writerows(template_rows(tokens_path))
    return out


def _valid(field: str, value: str) -> bool:
    if field in DOMAINS:
        return value in DOMAINS[field]
    if field == "distance_sentences":
        return value.isdigit() or value == "NA"
    return True


def _read_codes(path: Path) -> dict[str, dict[str, str]]:
    path = Path(path)
    if not path.exists():
        raise RecodeError(f"coding file not found: {path}")
    with path.open(encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        if reader.fieldnames is None:
            raise RecodeError(f"{path}: empty file")
        missing_cols = [f for f in ["id"] + FIELDS if f not in reader.fieldnames]
        if missing_cols:
            raise RecodeError(f"{path}: missing columns {missing_cols}")
        out: dict[str, dict[str, str]] = {}
        for lineno, row in enumerate(reader, start=2):
            rid = (row.get("id") or "").strip()
            if not rid:
                raise RecodeError(f"{path}:{lineno}: empty id")
            if rid in out:
                raise RecodeError(f"{path}:{lineno}: duplicate id {rid}")
            cleaned = {}
            for f in FIELDS:
                v = (row.get(f) or "").strip()
                if not v:
                    raise RecodeError(f"{path}:{lineno}: id {rid}: empty {f}")
                if not _valid(f, v):
                    raise RecodeError(
                        f"{path}:{lineno}: id {rid}: invalid {f}={v!r} "
                        f"(allowed: {DOMAINS.get(f, 'non-negative integer')})")
                cleaned[f] = v
            out[rid] = cleaned
    return out


def cohen_kappa(a: list[str], b: list[str]) -> float | None:
    """Cohen's kappa for two aligned label lists; None if undefined."""
    if len(a) != len(b):
        raise RecodeError("label lists differ in length")
    n = len(a)
    if n == 0:
        return None
    observed = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    expected = sum(ca[k] * cb.get(k, 0) for k in ca) / (n * n)
    if abs(1.0 - expected) < 1e-12:
        return None
    return (observed - expected) / (1.0 - expected)


def agreement(path_a: Path, path_b: Path) -> dict:
    a = _read_codes(path_a)
    b = _read_codes(path_b)
    if set(a) != set(b):
        only_a = sorted(set(a) - set(b), key=lambda x: int(x) if x.isdigit() else x)
        only_b = sorted(set(b) - set(a), key=lambda x: int(x) if x.isdigit() else x)
        raise RecodeError(
            f"coder id sets differ: only in A={only_a}, only in B={only_b}")
    ids = sorted(a, key=lambda x: int(x) if x.isdigit() else x)
    fields = {}
    for f in FIELDS:
        la = [a[i][f] for i in ids]
        lb = [b[i][f] for i in ids]
        agree = sum(x == y for x, y in zip(la, lb))
        fields[f] = {
            "n": len(ids),
            "agree": agree,
            "agreement": round(agree / len(ids), 4) if ids else None,
            "kappa": (None if (k := cohen_kappa(la, lb)) is None else round(k, 4)),
            "labels_a": dict(sorted(Counter(la).items())),
            "labels_b": dict(sorted(Counter(lb).items())),
        }
    return {
        "n_tokens": len(ids),
        "fields": fields,
        "disagreements": [
            {"id": i, "field": f, "a": a[i][f], "b": b[i][f]}
            for i in ids for f in FIELDS if a[i][f] != b[i][f]
        ],
    }


def write_disagreements(path_a: Path, path_b: Path, out: Path) -> int:
    """Write only the disagreeing cells for adjudication, one row per cell."""
    result = agreement(path_a, path_b)
    a = _read_codes(path_a)
    b = _read_codes(path_b)
    forms = {}
    for tok in load_tokens():
        forms[str(tok.id)] = tok.form
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(
            fh,
            fieldnames=["id", "form", "field", "value_a", "value_b",
                        "resolved_value", "note"],
        )
        w.writeheader()
        for d in result["disagreements"]:
            w.writerow({
                "id": d["id"],
                "form": forms.get(d["id"], ""),
                "field": d["field"],
                "value_a": d["a"],
                "value_b": d["b"],
                "resolved_value": "",
                "note": "",
            })
    return len(result["disagreements"])


def main_template(out: Path) -> None:
    path = write_template(out)
    print(f"wrote {path} ({len(template_rows())} blank rows, with P/T/F context)")


def main_agreement(path_a: Path, path_b: Path, out: Path | None = None) -> int:
    try:
        res = agreement(path_a, path_b)
    except RecodeError as exc:
        print(f"deixis agreement: {exc}")
        return 2
    if out:
        Path(out).write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n",
                             encoding="utf-8")
    print(f"{'field':20s} {'agree':>6s} {'rate':>6s} {'kappa':>7s}")
    for f, r in res["fields"].items():
        k = "undefined" if r["kappa"] is None else f"{r['kappa']:.3f}"
        print(f"{f:20s} {r['agree']:>6d} {r['agreement']:>6.2f} {k:>7s}")
    print(f"{len(res['disagreements'])} disagreement(s) over {res['n_tokens']} tokens")
    return 0


def main_disagreements(path_a: Path, path_b: Path, out: Path) -> int:
    try:
        n = write_disagreements(path_a, path_b, out)
    except RecodeError as exc:
        print(f"deixis disagreements: {exc}")
        return 2
    print(f"{n} disagreeing cell(s) -> {out}")
    return 0
