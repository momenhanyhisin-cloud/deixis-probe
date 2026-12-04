"""Data loading and integrity checks for the 60-token demonstrative sample.

The CSV comes from a Columbia School Linguistics data-collection assignment:
this/that/these/those used as determiners, 30 tokens from Austen's Pride and
Prejudice (Gutenberg 1342) and 30 from Twain's Huckleberry Finn (Gutenberg 76),
each with the preceding (P), target (T) and following (F) sentence.
"""

from __future__ import annotations

import csv
import re
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOKENS = ROOT / "data" / "tokens.csv"
MANUAL = ROOT / "data" / "manual_codes.csv"

PROXIMAL = {"this", "these"}
DISTAL = {"that", "those"}

_WORD = re.compile(r"[A-Za-z]+(?:['’-][A-Za-z]+)*")


@dataclass
class Token:
    id: int
    form: str
    head: str
    source: str
    chapter: str
    register: str
    p: str
    t: str
    f: str

    @property
    def group(self) -> str:
        return "proximal" if self.form in PROXIMAL else "distal"


def load_tokens(path: Path = TOKENS) -> list[Token]:
    rows = list(csv.DictReader(open(path, encoding="utf-8-sig")))
    out = []
    for r in rows:
        out.append(Token(int(r["id"]), r["form"], r["head_word"], r["source"],
                         r["chapter"], r["register"], r["preceding_sentence"],
                         r["target_sentence"], r["following_sentence"]))
    return out


def token_position(tok: Token) -> int:
    """Character offset of the collected form inside T.

    Rule: the first whole-word occurrence of the form in T. The assignment
    bolded the target form; the CSV lost the bolding, so we recover it by
    this rule and verify that the next word equals the recorded head word.
    """
    for m in re.finditer(r"\b" + tok.form + r"\b", tok.t, re.IGNORECASE):
        return m.start()
    raise ValueError(f"token {tok.id}: form {tok.form!r} not found in T")


def head_after(t: str, pos: int, form: str) -> str:
    rest = t[pos + len(form):]
    m = _WORD.search(rest)
    return m.group(0).lower() if m else ""


def check_integrity(tokens: list[Token]) -> list[str]:
    """Return a list of problems; empty means all checks pass."""
    problems = []
    if len(tokens) != 60:
        problems.append(f"expected 60 tokens, got {len(tokens)}")
    ids = [t.id for t in tokens]
    if ids != list(range(1, 61)):
        problems.append("ids are not 1..60 in order")
    for t in tokens:
        if t.form not in PROXIMAL | DISTAL:
            problems.append(f"token {t.id}: unknown form {t.form!r}")
        pos = token_position(t)
        nxt = head_after(t.t, pos, t.form)
        if nxt != t.head.lower():
            problems.append(
                f"token {t.id}: first-occurrence rule gives head {nxt!r}, "
                f"recorded head is {t.head!r}")
    return problems


def load_manual(path: Path = MANUAL) -> dict[int, dict]:
    rows = list(csv.DictReader(open(path, encoding="utf-8-sig")))
    return {int(r["id"]): r for r in rows}
