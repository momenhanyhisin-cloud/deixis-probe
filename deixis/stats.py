"""Exact statistics for 2x2 tables, pure standard library.

Fisher's exact test (two-sided, by summing hypergeometric probabilities
no greater than the observed one), the sample odds ratio, and Wilson
score intervals for proportions. Small samples are the whole point of
this project, so asymptotic tests are avoided.
"""

from __future__ import annotations

import math


def _hypergeom(a: int, b: int, c: int, d: int) -> float:
    """P(table [[a,b],[c,d]]) under fixed margins."""
    n = a + b + c + d
    return (math.comb(a + b, a) * math.comb(c + d, c)) / math.comb(n, a + c)


def fisher_two_sided(a: int, b: int, c: int, d: int) -> float:
    """Two-sided Fisher exact p for [[a,b],[c,d]]."""
    p_obs = _hypergeom(a, b, c, d)
    r1, r2 = a + b, c + d
    col1 = a + c
    total = 0.0
    lo = max(0, col1 - r2)
    hi = min(r1, col1)
    for x in range(lo, hi + 1):
        p = _hypergeom(x, r1 - x, col1 - x, r2 - (col1 - x))
        if p <= p_obs * (1 + 1e-9):
            total += p
    return min(1.0, total)


def odds_ratio(a: int, b: int, c: int, d: int) -> float | None:
    """Sample odds ratio (a/b)/(c/d); None when undefined."""
    if b == 0 or c == 0:
        return None
    if a == 0 or d == 0:
        return 0.0 if a == 0 else None
    return (a * d) / (b * c)


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Wilson score interval for a proportion k/n."""
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))
