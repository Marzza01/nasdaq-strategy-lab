import unittest,json
from datetime import timedelta
from fede_2026_m1_m2_joint_geometry import build,inspect,PUBLIC,CASES

class JointGeometryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=build()
    def test_manifest_and_input_identity(self):
        self.assertEqual(self.r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertTrue(self.r["matching_prior_minute_inputs"])
        self.assertTrue(self.r["cross_feed_chronology_identical"])
    def test_m1_sweep_and_gap_combinations(self):
        for sym in ("NQ","MNQ"):
            x=self.r["symbols"][sym]["M1"];rows=x["sweep_trigger_combinations"]
            self.assertEqual(len(rows),6)
            self.assertEqual(sum(r["trigger_available_by_breach_start"] for r in rows),2)
            self.assertEqual(sum(r["trigger_available_by_breach_start"] and r["pivot_confirmed_by_breach_start"]["1"] for r in rows),1)
            self.assertTrue(all(not r["source_selection_confirmed"] for r in rows))
    def test_m1_distinct_first_wick_close_clocks(self):
        x=self.r["symbols"]["MNQ"]["M1"];a,b=x["triggers"]
        self.assertEqual(a["first_wick_beyond_available_at"][11:19],"09:31:00")
        self.assertEqual(a["first_strict_close_beyond_available_at"][11:19],"09:33:00")
        self.assertFalse(a["wick_and_close_same_bar"])
        self.assertTrue(b["wick_and_close_same_bar"])
        self.assertEqual(a["wick_vs_poi_first_contact"],"same_bar")
        self.assertEqual(b["formation_vs_poi_first_contact"],"after")
    def test_m2_joint_target_order_and_coverage(self):
        for sym in ("NQ","MNQ"):
            x=self.r["symbols"][sym]["M2"];a=x["triggers"][0]
            self.assertEqual(a["first_wick_beyond_available_at"][11:19],"09:46:00")
            self.assertEqual(a["first_strict_close_beyond_available_at"][11:19],"09:47:00")
            self.assertTrue(x["intermediate_final_strict_order"])
            for target in x["targets"].values():
                self.assertTrue(target["strictly_below_decision_close"])
                self.assertIsNone(target["first_reach_after_formation_available_at"])
                self.assertTrue(all(target["pivot_available_at"].values()))
    def test_no_source_promotion(self):
        for models in self.r["symbols"].values():
            for x in models.values():
                for k in ("source_sweep_selected","source_trigger_selected","source_target_selected"):
                    self.assertIsNone(x[k])
                self.assertFalse(x["same_bar_order_resolved"])
                self.assertFalse(x["execution_authorized"])
        self.assertEqual(self.r["source_assertions_added"],0)
        self.assertFalse(self.r["source_2026_trigger_rule_confirmed"])
    def test_reject_missing_or_wrong_prefix(self):
        with self.assertRaisesRegex(ValueError,"prefix"):inspect([],"M1")
        origin,n,*_=CASES["M2"]
        rows=[dict(timestamp=origin+timedelta(minutes=i)) for i in range(n)]
        rows[-1]["timestamp"]+=timedelta(minutes=1)
        with self.assertRaisesRegex(ValueError,"prefix"):inspect(rows,"M2")
