import unittest,json
from datetime import datetime
from fede_2026_precedence_context_reconciliation import build,PUBLIC,market_prefix

class PrecedenceContextTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=build()
    def test_reproducible(self):
        self.assertEqual(self.r,json.loads(PUBLIC.read_text(encoding="utf-8")))
    def test_market_coverage(self):
        for models in self.r["symbols"].values():
            for m,expected in (("M1",[1,3]),("M2",[16,17]),("M3",[24,25,26])):
                self.assertEqual([x["market"]["completed_session_minutes"] for x in models[m]],expected)
    def test_prior_vs_at_cut(self):
        for models in self.r["symbols"].values():
            for rows in models.values():
                for x in rows:
                    m=x["market"]
                    self.assertEqual(m["historical_strict_close_events"],m["events_strictly_before_cut"]+m["events_at_cut"])
                    self.assertTrue(all(datetime.fromisoformat(e["observed_at"])<=datetime.fromisoformat(x["cut_ny"]) for e in m["events"]))
    def test_no_source_coverage_from_geometry(self):
        for models in self.r["symbols"].values():
            for rows in models.values():
                for x in rows:
                    s=x["source"]
                    self.assertEqual(s["covered_source_scopes"],[])
                    self.assertEqual(set(s["model_states"].values()),{"unresolved"})
                    self.assertIsNone(s["prior_execution"])
                    self.assertIsNone(s["selected_for_manual_review"])
                    self.assertFalse(s["m3_no_entry_fallback_satisfied"])
    def test_no_dol_inferred(self):
        for models in self.r["symbols"].values():
            for rows in models.values():
                for x in rows:
                    self.assertIsNone(x["source"]["contextual_dol"])
                    self.assertIsNone(x["source"]["local_target_selection"])
    def test_no_authorization(self):
        self.assertFalse(self.r["execution_authorized"])
        self.assertEqual(self.r["source_assertions_added"],0)
    def test_missing_prefix(self):
        with self.assertRaises(ValueError):market_prefix([],None,None)
