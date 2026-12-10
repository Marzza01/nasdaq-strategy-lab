import json,unittest
from fede_2026_aug20_short_m3_chronology import build,PUBLIC,inspect

class Aug20ChronologyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=build()
    def test_report(self):
        self.assertEqual(self.r,json.loads(PUBLIC.read_text(encoding="utf-8")))
    def test_gap_and_queue(self):
        for sym in ("NQ","MNQ"):
            g=self.r["symbols"][sym]["gap_candidates"]
            self.assertEqual(len(g),1)
            self.assertEqual(g[0]["formed_bar"],"09:36")
            self.assertEqual(g[0]["strict_close_observed"],"09:41")
            self.assertEqual(len(g[0]["queue_record_ids"]),1)
    def test_m3_chronology(self):
        for sym in ("NQ","MNQ"):
            r=self.r["symbols"][sym]["retrospective_thresholds"]
            self.assertEqual(r["m3_reference_first_breach_observed"],"09:53")
            self.assertEqual(r["m3_reference_first_recovery_observed"],"09:54")
            self.assertFalse(r["native_m3_trigger_available"])
    def test_no_source_promotion(self):
        self.assertIsNone(self.r["source_model"]);self.assertIsNone(self.r["source_actual_execution"])
        self.assertFalse(self.r["source_prior_opportunity_certified"])
        self.assertFalse(self.r["execution_authorized"])
        self.assertIsNone(self.r["symbols"]["ES"]["retrospective_thresholds"])
    def test_invalid_prefix(self):
        with self.assertRaises(ValueError):inspect([],"NQ",[],{})
