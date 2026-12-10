import unittest,json
from fede_2026_objective_alternatives import build,PUBLIC,point_inventory

class ObjectiveAlternativesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=build()
    def test_reproducible(self):
        self.assertEqual(self.r,json.loads(PUBLIC.read_text(encoding="utf-8")))
    def test_cutoffs(self):
        for x in self.r["symbols"].values():
            self.assertEqual([a["cut"][11:16] for a in x["M1"]],["09:31","09:33"])
            self.assertEqual([a["cut"][11:16] for a in x["M2"]],["09:46","09:47"])
    def test_local_points(self):
        for x in self.r["symbols"].values():
            for m in ("M1","M2"):
                for row in x[m]:
                    for role in row["roles"].values():
                        self.assertTrue(role["ahead"] and role["unreached_since_formation"])
                        self.assertTrue(role["confirmed_inventory_match"])
                        self.assertEqual(role["distance_rank_if_present"],role["distinct_levels_nearer"]+1)
    def test_m3_touch_changes_context(self):
        for x in self.r["symbols"].values():
            a,b,c=x["M3"]
            self.assertTrue(b["candidate"]["eligible_under_local_inventory"])
            self.assertIsNone(b["candidate"]["first_overlap"])
            self.assertFalse(c["candidate"]["eligible_under_local_inventory"])
            self.assertIsNotNone(c["candidate"]["first_overlap"])
            self.assertIsNone(c["candidate"]["first_far_threshold"])
    def test_no_source_promotion(self):
        self.assertFalse(self.r["source_ranking_confirmed"])
        self.assertEqual(self.r["source_decision_assertions"],0)
        self.assertFalse(self.r["execution_authorized"])
        for x in self.r["symbols"].values():
            self.assertTrue(all(a["context_only"] and not a["native_trigger_available"] for a in x["M3"]))
    def test_invalid_prefix(self):
        with self.assertRaises(ValueError):point_inventory([],"M1")
