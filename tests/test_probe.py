import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from deixis.__main__ import main
from deixis.probe import HEADER, check_file, write_template


def row(**kw):
    base = {
        "pair_id": "P1", "prompt_a": "Ann met Bea. She waved to ---",
        "prompt_b": "Bea met Ann. She waved to ---", "measure": "prob(name repeat)",
        "measure_base": "0.62", "measure_swap_roles": "0.11",
        "measure_no_antecedent": "0.18", "measure_outside_window": "0.15",
        "checkpoint": "ckpt-7b", "cache_type": "full", "cache_window": "",
        "decoding": "greedy", "temperature": "", "seed": "",
        "null_reported": "no", "notes": "",
    }
    base.update(kw)
    return base


class TestProbe(unittest.TestCase):
    def write(self, rows):
        d = tempfile.TemporaryDirectory()
        p = Path(d.name) / "probe.csv"
        with open(p, "w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=HEADER)
            w.writeheader()
            for r in rows:
                w.writerow(r)
        return d, p

    def test_template_has_header_only(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "t.csv"
            write_template(str(p))
            with open(p, encoding="utf-8") as fh:
                rows = list(csv.reader(fh))
            self.assertEqual(rows, [HEADER])

    def test_valid_row_passes(self):
        d, p = self.write([row()])
        try:
            self.assertTrue(check_file(str(p))["ok"])
        finally:
            d.cleanup()

    def test_missing_control_fails(self):
        d, p = self.write([row(measure_no_antecedent="")])
        try:
            rep = check_file(str(p))
            self.assertFalse(rep["ok"])
            self.assertEqual(rep["issues"][0]["field"], "measure_no_antecedent")
        finally:
            d.cleanup()

    def test_sliding_cache_requires_window(self):
        d, p = self.write([row(cache_type="sliding")])
        try:
            rep = check_file(str(p))
            self.assertEqual(rep["issues"][0]["field"], "cache_window")
        finally:
            d.cleanup()

    def test_empty_table_fails(self):
        d, p = self.write([])
        try:
            self.assertEqual(check_file(str(p))["issues"][0]["kind"], "empty_probe_table")
        finally:
            d.cleanup()

    def test_cli_exit_codes(self):
        d, p = self.write([row()])
        try:
            self.assertEqual(main(["probe-check", "--csv", str(p)]), 0)
            self.assertEqual(main(["probe-check", "--csv", str(p), "--json", str(Path(d.name) / "out.json")]), 0)
            self.assertTrue(json.loads((Path(d.name) / "out.json").read_text())["ok"])
        finally:
            d.cleanup()


if __name__ == "__main__":
    unittest.main()
