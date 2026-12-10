import unittest,json
from datetime import datetime
from fede_2026_individual_adjudication_queue import build,PUBLIC,inspect
from fede_2026_model_review_contract import SHARED,SPECIFIC

class IndividualQueueTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=build()
    def test_reproducible(self):
        self.assertEqual(self.r,json.loads(PUBLIC.read_text(encoding="utf-8")))
    def test_unique_comparators(self):
        rows=self.r["records"]
        self.assertEqual(len(rows),32)
        self.assertEqual(len({r["id"] for r in rows}),32)
        self.assertEqual(self.r["counts"],{"NQ":16,"MNQ":16})
        self.assertEqual(self.r["prior_records"],26)
    def test_causal_clocks(self):
        for r in self.r["records"]:
            d=r["local_descriptors"]
            self.assertLess(datetime.fromisoformat(r["formation"]),datetime.fromisoformat(d["first_wick_observed"]))
            self.assertLessEqual(datetime.fromisoformat(d["first_wick_observed"]),datetime.fromisoformat(r["observed_at"]))
            self.assertEqual(d["strict_close_observed"],r["observed_at"])
            self.assertGreaterEqual(d["wick_lead_seconds"],0)
    def test_all_review_fields_unresolved(self):
        for r in self.r["records"]:
            for m,fields in r["source_review"].items():
                self.assertEqual(set(fields),set(SHARED+SPECIFIC[m]))
                self.assertTrue(all(v is None for v in fields.values()))
            self.assertIsNone(r["source_opportunity_state"])
            self.assertIsNone(r["source_rejection_reason"])
            self.assertFalse(r["execution_authorized"])
    def test_descriptors_not_source(self):
        for r in self.r["records"]:
            d=r["local_descriptors"]
            self.assertFalse(d["intrabar_order_resolved"])
            self.assertLessEqual(d["reclaim_on_comparator_bar_count"],d["session_first_reclaim_proxy_count"])
            for p in d["poi_session_observations"].values():
                self.assertLessEqual(p["range_overlap_count"],p["same_direction_zones_with_session_observation"])
                self.assertLessEqual(p["far_threshold_count"],p["same_direction_zones_with_session_observation"])
        self.assertEqual(self.r["source_assertions_added"],0)
    def test_missing_prefix(self):
        with self.assertRaises(ValueError):inspect([],None,None,1,None)
