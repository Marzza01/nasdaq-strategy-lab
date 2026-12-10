import unittest,json
from fede_2026_htf_alignment_sensitivity import build,classify,PUBLIC

class AlignmentSensitivityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=build()
    def test_reproducible(self):
        self.assertEqual(self.r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual(len(self.r["records"]),32)
    def test_statuses(self):
        b="higher_highs_lows";s="lower_highs_lows"
        for states,direction,expected in [
            ((b,b,b),"bullish","aligned_with_comparator"),((s,s,s),"bullish","aligned_against_comparator"),
            ((b,b,s),"bullish","directional_conflict"),((b,b,"mixed_or_equal"),"bullish","non_directional"),
            ((b,"insufficient","mixed_or_equal"),"bullish","insufficient")]:
            self.assertEqual(classify(dict(zip((15,60,240),states)),direction)["status"],expected)
    def test_variants(self):
        for r in self.r["records"]:
            self.assertEqual(len(r["variants"]),8)
            self.assertEqual(sum(r["status_counts"].values()),8)
        self.assertTrue(all(sum(x.values())==32 for x in self.r["variant_counts"].values()))
    def test_across_coverage(self):
        for r in self.r["records"]:
            self.assertTrue(all(v["status"]!="insufficient" for k,v in r["variants"].items() if k.startswith("across")))
    def test_no_source_promotion(self):
        self.assertEqual(self.r["source_assertions_added"],0)
        for r in self.r["records"]:
            self.assertIsNone(r["source_htf_bias"]);self.assertIsNone(r["source_alignment"]);self.assertIsNone(r["source_model"])
            self.assertFalse(r["daily_bias_formula_applied"]);self.assertFalse(r["execution_authorized"])
    def test_invalid(self):
        with self.assertRaises(ValueError):classify({15:"insufficient"},"bullish")
