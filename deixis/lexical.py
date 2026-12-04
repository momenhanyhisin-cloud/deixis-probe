"""Lexical activation proxy: is the head word mentioned in the window?

Window = the preceding sentence P plus the part of the target sentence T
before the demonstrative. This is all the context the released CSV carries.

Normalisation is deliberately minimal: lowercase, and strip a trailing
plural -s from the head (dances -> dance). No stemming, no lemmatisation,
no synonym knowledge. That makes the proxy fully reproducible and fully
auditable -- and deliberately weak. The gap between this proxy and the
manual semantic coding is itself one of the results.
"""

from __future__ import annotations

import re

from .data import Token, token_position

_WORD = re.compile(r"[a-z]+(?:['’-][a-z]+)*")


def normalise(head: str) -> str:
    h = head.lower()
    if h.endswith("s") and len(h) > 3:
        h = h[:-1]
    return h


def words(text: str) -> set[str]:
    return {m.group(0) for m in _WORD.finditer(text.lower())}


def window(tok: Token) -> str:
    pos = token_position(tok)
    return tok.p + " " + tok.t[:pos]


def lexical_active(tok: Token) -> int:
    """1 if the (normalised) head word occurs in the window, else 0.

    Both the head and the window words get the same minimal normalisation
    (lowercase, strip plural -s). No stemming: 'danced' in P therefore does
    NOT match head 'dances'. Morphological variants beyond the plural, and
    synonym coreference, are known misses of this proxy.
    """
    ws = {normalise(w) for w in words(window(tok))}
    return int(normalise(tok.head) in ws)
