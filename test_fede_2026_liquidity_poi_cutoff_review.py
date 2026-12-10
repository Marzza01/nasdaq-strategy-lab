import json,unittest
from fede_2026_liquidity_poi_cutoff_review import build,inspect,PUBLIC

class CutoffReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r=build()
        cls.m=cls.r["symbols"]["NQ"]
    def test_report(self):
        self.assertEqual(self.r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual(self.m,self.r["symbols"]["MNQ"])
    def test_cutoffs(self):
        self.assertEqual([r["cut"][11:16] for r in self.m["M1"]],["09:31","09:33","09:33","09:33"])
        self.assertEqual([r["cut"][11:16] for r in self.m["M2"]],["09:46","09:47"])
    def test_poi_same_bar_not_sequence(self):
        for r in (self.m["M1"][0],self.m["M2"][0]):
            self.assertTrue(r["poi"]["contact_and_comparator_same_bar"])
            self.assertFalse(r["intrabar_order_resolved"])
    def test_pairs_not_promoted(self):
        for r in self.m["M1"]:
            self.assertEqual(len(r["pairs"]),3)
            self.assertTrue(all(p["source_pair_selected"] is None for p in r["pairs"]))
    def test_no_future_observations(self):
        for rows in self.m.values():
            for r in rows:
                for p in r["references"]:
                    for k in ("available_at","breach_observed","reclaim_observed"):
                        self.assertTrue(p[k] is None or p[k]<=r["cut"])
                for t in r["targets"].values():
                    self.assertTrue(t["first_reach"] is None or t["first_reach"]<=r["cut"])
    def test_no_authorization(self):
        self.assertFalse(self.r["execution_authorized"])
        self.assertEqual(self.r["source_assertions_added"],0)
        self.assertTrue(all(r["source_selection"] is None and not r["execution_authorized"] for rows in self.m.values() for r in rows))
    def test_invalid_prefix(self):
        with self.assertRaises(ValueError):inspect([],"M1",926,"wick_observed")
    def test_m1_context_changes_between_cutoffs(self):
        early,late=self.m["M1"][:2]
        self.assertFalse(early["poi"]["cut_close_below"])
        self.assertTrue(late["poi"]["cut_close_below"])
        self.assertEqual(sum(p["both_breached_by_cut"] for p in early["pairs"]),1)
        self.assertEqual(sum(p["both_reclaimed_by_cut"] for p in early["pairs"]),0)
        self.assertEqual(sum(p["both_reclaimed_by_cut"] for p in late["pairs"]),3)
    def test_targets_ahead_and_unreached(self):
        for rows in self.m.values():
            for r in rows:
                self.assertTrue(all(t["ahead_of_cut_close"] and t["first_reach"] is None for t in r["targets"].values()))
    def test_m2_no_inferred_sweep(self):
        for r in self.m["M2"]:
            self.assertEqual(r["references"],[])
            self.assertEqual(r["pairs"],[])
            self.assertTrue(r["poi"]["cut_close_below"])
