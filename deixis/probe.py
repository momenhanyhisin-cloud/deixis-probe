"""D-P1–D-P5: minimal-pair substitution probe template and checker.

This is a reporting gate for behavioural deixis probes, not a model runner.
One CSV row is one minimal pair (both prompts) plus the three required
controls.  The checker verifies that the fields needed to replicate and
falsify the probe are present; it cannot prove the model actually resolved a
pronoun.

Columns:
  pair_id, prompt_a, prompt_b, measure, measure_base, measure_swap_roles,
  measure_no_antecedent, measure_outside_window, checkpoint, cache_type,
  cache_window, decoding, temperature, seed, null_reported, notes
"""

from __future__ import annotations

import csv
import json
from pathlib import Path

HEADER = [
    "pair_id", "prompt_a", "prompt_b", "measure", "measure_base",
    "measure_swap_roles", "measure_no_antecedent", "measure_outside_window",
    "checkpoint", "cache_type", "cache_window", "decoding", "temperature",
    "seed", "null_reported", "notes",
]

_MEASURES = ["measure_base", "measure_swap_roles", "measure_no_antecedent", "measure_outside_window"]


def write_template(path: str) -> str:
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="") as fh:
        csv.writer(fh).writerow(HEADER)
    return str(out)


def _num(value: str):
    try:
        x = float(value)
    except (TypeError, ValueError):
        return None
    if x != x or x in (float("inf"), float("-inf")):
        return None
    return x


def check_file(path: str) -> dict:
    with open(path, encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.DictReader(fh))
    issues = []
    seen = set()
    valid_rows = 0
    for idx, row in enumerate(rows, start=2):
        pid = (row.get("pair_id") or "").strip()
        if not pid:
            issues.append({"row": idx, "field": "pair_id", "kind": "missing"})
            continue
        if pid in seen:
            issues.append({"row": idx, "field": "pair_id", "kind": "duplicate", "value": pid})
            continue
        seen.add(pid)
        missing = [k for k in ("prompt_a", "prompt_b", "measure", "checkpoint") if not (row.get(k) or "").strip()]
        if missing:
            issues.append({"row": idx, "pair_id": pid, "field": ",".join(missing), "kind": "missing"})
        if (row.get("prompt_a") or "").strip() == (row.get("prompt_b") or "").strip():
            issues.append({"row": idx, "pair_id": pid, "field": "prompt_a/prompt_b", "kind": "identical"})
        for key in _MEASURES:
            if _num(row.get(key)) is None:
                issues.append({"row": idx, "pair_id": pid, "field": key, "kind": "not_number"})
        cache = (row.get("cache_type") or "").strip().lower()
        if cache not in ("full", "sliding"):
            issues.append({"row": idx, "pair_id": pid, "field": "cache_type", "kind": "must_be_full_or_sliding"})
        elif cache == "sliding" and not (row.get("cache_window") or "").strip():
            issues.append({"row": idx, "pair_id": pid, "field": "cache_window", "kind": "missing_for_sliding"})
        decoding = (row.get("decoding") or "").strip().lower()
        if decoding not in ("greedy", "sample"):
            issues.append({"row": idx, "pair_id": pid, "field": "decoding", "kind": "must_be_greedy_or_sample"})
        elif decoding == "sample":
            t = _num(row.get("temperature"))
            if t is None or t <= 0:
                issues.append({"row": idx, "pair_id": pid, "field": "temperature", "kind": "must_be_positive_for_sample"})
        seed = (row.get("seed") or "").strip()
        if decoding == "sample" and not seed:
            issues.append({"row": idx, "pair_id": pid, "field": "seed", "kind": "missing_for_sample"})
        if not missing and not any(i.get("pair_id") == pid for i in issues):
            valid_rows += 1
    if not rows:
        issues.append({"row": 0, "field": "rows", "kind": "empty_probe_table"})
    return {"ok": not issues, "rows": len(rows), "valid_rows": valid_rows, "issues": issues}


def render(report: dict) -> str:
    lines = [f"deixis probe check: {report['rows']} row(s), {len(report['issues'])} issue(s)"]
    for i in report["issues"]:
        lines.append(f"  row {i['row']}: {i.get('pair_id','')} {i['field']} — {i['kind']}")
    lines.append("PROBE TABLE OK" if report["ok"] else "PROBE TABLE INCOMPLETE")
    return "\n".join(lines)
