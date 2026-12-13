import unittest,json
from fede_m1_source_acceptance429 import build,PUBLIC
class SourceAcceptanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=build()
    def test_case_regressions(self):
        for sym,days in self.r["results"].items():
            a,b=days["17"],days["20"]
            self.assertEqual(a["current_strict_close_gap_count"],2)
            self.assertEqual(b["current_strict_close_gap_count"],1)
            self.assertEqual(a["conditional_gap"]["formation"][11:16],"13:31")
            self.assertEqual(b["conditional_gap"]["formation"][11:16],"13:36")
            self.assertTrue(a["conditional_sequence"]["contact_before_gap_available"])
            self.assertTrue(a["conditional_sequence"]["gap_available_before_close"])
            self.assertTrue(a["illustrated_target_comparator"]["exact_touch_unobserved"])
            self.assertIsNone(b["visually_supported_parent_comparator"])
            self.assertGreater(b["strict_close_intact_parent_count"],1)
            self.assertGreater(a["opening_high_price_groups"],a["highs_narrated"])
            self.assertFalse(a["source_model_certified"])
            self.assertFalse(b["source_trade_reproduced"])
    def test_reproduce(self):self.assertEqual(self.r,json.loads(PUBLIC.read_text(encoding="utf-8")))
