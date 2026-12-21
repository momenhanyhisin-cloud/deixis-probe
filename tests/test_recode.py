import csv
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from deixis.recode import (FIELDS, HEADER, RecodeError, agreement, cohen_kappa,
                           template_rows, write_disagreements, write_template)
from deixis import recode


def fill_rows(rows, value_by_field):
    out = []
    for r in rows:
        d = dict(r)
        for f in FIELDS:
            d[f] = value_by_field.get(f, "not_valid_placeholder")
        for f, vals in value_by_field.items():
            if isinstance(vals, list):
                d[f] = vals[int(r["id"]) - 1]
        out.append(d)
    return out


class TestRecode(unittest.TestCase):
    def test_template_has_60_blank_rows(self):
        rows = template_rows()
        self.assertEqual(len(rows), 60)
        self.assertTrue(all(r["unit_type"] == "" and r["note"] == "" for r in rows))
        self.assertEqual(rows[0]["id"], "1")
        self.assertIn("preceding_sentence", rows[0])
        self.assertIn("target_sentence", rows[0])
        self.assertIn("following_sentence", rows[0])
        self.assertTrue(rows[0]["target_sentence"])

    def test_write_template_copies_forms(self):
        with tempfile.TemporaryDirectory() as d:
            p = write_template(Path(d) / "t.csv")
            rows = list(csv.DictReader(p.open(encoding="utf-8")))
            self.assertEqual(len(rows), 60)
            self.assertEqual(rows[0]["form"], "this")
            self.assertEqual(rows[-1]["id"], "60")

    def test_kappa_perfect_and_known(self):
        self.assertAlmostEqual(cohen_kappa(["a", "b", "a", "b"], ["a", "b", "a", "b"]), 1.0)
        # Both raters split 2/2, agree on 2 of 4 -> po=0.5, pe=0.5 -> kappa=0
        self.assertAlmostEqual(cohen_kappa(["a", "a", "b", "b"], ["a", "b", "a", "b"]), 0.0)
        self.assertIsNone(cohen_kappa(["a", "a"], ["a", "a"]))

    def _write(self, d: Path, name: str, rows: list[dict]):
        import csv as _csv
        p = d / name
        with p.open("w", encoding="utf-8", newline="") as fh:
            w = _csv.DictWriter(fh, fieldnames=HEADER)
            w.writeheader()
            w.writerows(rows)
        return p

    def test_agreement_reports_fields_and_disagreements(self):
        base = fill_rows(template_rows(), {
            "unit_type": ["determiner"] * 60,
            "mention_type": ["definite_NP"] * 60,
            "information_status": ["discourse_old"] * 60,
            "grammatical_role": ["subject"] * 59 + ["object"],
            "centering_status": ["Cb_continue"] * 60,
            "distance_sentences": ["0"] * 60,
            "competitor": ["0"] * 60,
            "position": ["NA"] * 60,
        })
        other = [dict(r) for r in base]
        other[0]["information_status"] = "inferrable"
        with tempfile.TemporaryDirectory() as d:
            a = self._write(Path(d), "a.csv", base)
            b = self._write(Path(d), "b.csv", other)
            res = agreement(a, b)
        self.assertEqual(res["n_tokens"], 60)
        self.assertEqual(res["fields"]["information_status"]["agree"], 59)
        self.assertAlmostEqual(res["fields"]["information_status"]["agreement"], 0.9833, places=3)
        self.assertEqual(res["disagreements"][0]["field"], "information_status")
        self.assertIsNone(res["fields"]["unit_type"]["kappa"])

    def test_rejects_empty_or_invalid_or_mismatched(self):
        base = fill_rows(template_rows(), {
            "unit_type": ["determiner"] * 60, "mention_type": ["definite_NP"] * 60,
            "information_status": ["discourse_old"] * 60, "grammatical_role": ["subject"] * 60,
            "centering_status": ["Cb_continue"] * 60, "distance_sentences": ["0"] * 60,
            "competitor": ["0"] * 60, "position": ["NA"] * 60,
        })
        bad = [dict(r) for r in base]
        bad[0]["position"] = "front"
        missing = [dict(r) for r in base if r["id"] != "60"]
        blank = [dict(r) for r in base]
        blank[1]["information_status"] = ""
        with tempfile.TemporaryDirectory() as d:
            a = self._write(Path(d), "a.csv", base)
            for name, rows in (("bad.csv", bad), ("missing.csv", missing), ("blank.csv", blank)):
                b = self._write(Path(d), name, rows)
                with self.assertRaises(RecodeError):
                    agreement(a, b)

    def test_disagreements_export_leaves_resolution_blank(self):
        base = fill_rows(template_rows(), {
            "unit_type": ["determiner"] * 60, "mention_type": ["definite_NP"] * 60,
            "information_status": ["discourse_old"] * 60, "grammatical_role": ["subject"] * 60,
            "centering_status": ["Cb_continue"] * 60, "distance_sentences": ["0"] * 60,
            "competitor": ["0"] * 60, "position": ["NA"] * 60,
        })
        other = [dict(r) for r in base]
        other[0]["information_status"] = "inferrable"
        with tempfile.TemporaryDirectory() as d:
            a = self._write(Path(d), "a.csv", base)
            b = self._write(Path(d), "b.csv", other)
            out = Path(d) / "disagreements.csv"
            n = write_disagreements(a, b, out)
            rows = list(csv.DictReader(out.open(encoding="utf-8")))
        self.assertEqual(n, 1)
        self.assertEqual(rows[0]["field"], "information_status")
        self.assertEqual(rows[0]["value_a"], "discourse_old")
        self.assertEqual(rows[0]["value_b"], "inferrable")
        self.assertEqual(rows[0]["resolved_value"], "")
        self.assertEqual(rows[0]["note"], "")

    def test_cli_exit_2_on_missing_file(self):
        self.assertEqual(recode.main_agreement(Path("does-not-exist-a.csv"),
                                               Path("does-not-exist-b.csv")), 2)
        self.assertEqual(recode.main_disagreements(Path("does-not-exist-a.csv"),
                                                   Path("does-not-exist-b.csv"),
                                                   Path("out.csv")), 2)


if __name__ == "__main__":
    unittest.main()
