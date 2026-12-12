import unittest,json
from copy import deepcopy
from fede_cisd_scope424 import build,compare,historical_case,PUBLIC
class ScopeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=build();cls.q=historical_case()
    def test_source_scope(self):
        d=self.r["documentary"];self.assertTrue(d["october28"]["cisd_mentioned"])
        self.assertEqual(d["scans"]["oct28"]["matching_seconds"],[555,557])
        self.assertFalse(d["october28"]["mandatory_initial_entry"])
        self.assertIsNone(d["historical"]["canonical_anchor"])
        self.assertFalse(d["august_rule_changed"])
    def test_distinct_levels(self):
        c=self.r["market_comparison"]["comparators"]
        self.assertEqual(c["last_opposite_close"]["observations"]["strict_close"],"2026-10-09T14:12:00+00:00")
        self.assertEqual(c["last_opposite_open"]["observations"]["strict_close"],"2026-10-09T14:13:00+00:00")
        self.assertIsNone(c["first_opposite_open"]["observations"]["strict_close"])
        self.assertEqual(c["selected_high_low"]["observations"]["strict_close"],"2026-10-09T14:13:00+00:00")
        self.assertFalse(self.r["market_comparison"]["source_cisd_confirmed"])
    def test_prefix_and_invalid(self):
        q=deepcopy(self.q);q["tape"]["cut"]="2026-10-09T14:11:30+00:00";q["tape"]["bars"]=q["tape"]["bars"][:5]
        r=compare(q);self.assertIsNone(r["comparators"]["next_completed_open"]["available_at"])
        self.assertTrue(all(v["observations"]["strict_close"] is None for v in r["comparators"].values()))
        q=deepcopy(self.q);q["high_low_reference"]="2026-10-09T14:12:00+00:00"
        with self.assertRaises(ValueError):compare(q)
        q=deepcopy(self.q);q["tape"]["bars"].pop(2)
        with self.assertRaises(ValueError):compare(q)
    def test_reproduce(self):self.assertEqual(self.r,json.loads(PUBLIC.read_text(encoding="utf-8")))
