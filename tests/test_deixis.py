"""Tests: data integrity, the first-occurrence rule, lexical proxy, exact stats.

Run: python -m unittest discover -s tests
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from deixis.data import check_integrity, load_manual, load_tokens, token_position, head_after
from deixis.lexical import lexical_active, normalise
from deixis.stats import fisher_two_sided, odds_ratio, wilson
from deixis.analysis import run


class TestData(unittest.TestCase):
    def test_integrity_passes(self):
        self.assertEqual(check_integrity(load_tokens()), [])

    def test_first_occurrence_head_matches_all_60(self):
        for t in load_tokens():
            pos = token_position(t)
            self.assertEqual(head_after(t.t, pos, t.form), t.head.lower(),
                             f"token {t.id}")

    def test_manual_covers_all_ids(self):
        manual = load_manual()
        self.assertEqual(sorted(manual), list(range(1, 61)))

    def test_only_token_34_excluded(self):
        manual = load_manual()
        excluded = [i for i, r in manual.items() if r["active"] == ""]
        self.assertEqual(excluded, [34])


class TestLexical(unittest.TestCase):
    def test_plural_normalisation(self):
        self.assertEqual(normalise("dances"), "dance")
        self.assertEqual(normalise("this"), "thi")  # naive rule, documented
        self.assertEqual(normalise("people"), "people")

    def test_exact_head_match(self):
        toks = {t.id: t for t in load_tokens()}
        self.assertEqual(lexical_active(toks[1]), 1)   # truth in P
        self.assertEqual(lexical_active(toks[42]), 1)  # side in P
        self.assertEqual(lexical_active(toks[51]), 1)  # sparks in P

    def test_morphology_miss_is_expected(self):
        toks = {t.id: t for t in load_tokens()}
        # 'danced' in P does not match head 'dances': a documented proxy miss
        self.assertEqual(lexical_active(toks[30]), 0)

    def test_generic_mention_false_positive(self):
        toks = {t.id: t for t in load_tokens()}
        # P's 'a thing' is generic habitual, not Tom's plan; proxy says 1
        self.assertEqual(lexical_active(toks[39]), 1)


class TestStats(unittest.TestCase):
    def test_fisher_tea_tasting(self):
        # Fisher's original tea-tasting example, two-sided p = 0.485714...
        self.assertAlmostEqual(fisher_two_sided(3, 1, 1, 3), 0.4857142857, places=6)

    def test_fisher_known_small_p(self):
        # [[1,9],[11,3]] two-sided p = 0.0027594561 (scipy reference value)
        self.assertAlmostEqual(fisher_two_sided(1, 9, 11, 3), 0.0027594561, places=6)

    def test_fisher_symmetry(self):
        self.assertAlmostEqual(fisher_two_sided(5, 29, 2, 23),
                               fisher_two_sided(2, 23, 5, 29), places=9)

    def test_fisher_extreme_table(self):
        self.assertAlmostEqual(fisher_two_sided(10, 0, 0, 10), 2 / 184756, places=9)

    def test_odds_ratio(self):
        self.assertEqual(odds_ratio(2, 4, 3, 6), 1.0)
        self.assertIsNone(odds_ratio(1, 0, 2, 3))

    def test_wilson_bounds(self):
        lo, hi = wilson(16, 34)
        self.assertTrue(0 < lo < 16 / 34 < hi < 1)
        self.assertEqual(wilson(0, 0), (0.0, 1.0))


class TestAnalysis(unittest.TestCase):
    def test_run_reproducible(self):
        self.assertEqual(run(), run())

    def test_main_tables_sum_to_59(self):
        res = run()
        for name in ("semantic", "lexical"):
            t = res["main"][name]["table"]
            self.assertEqual(sum(t[0]) + sum(t[1]), 59)


if __name__ == "__main__":
    unittest.main()
