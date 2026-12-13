import unittest,json
from fede_m1_target_hierarchy467 import build,PUBLIC
class HierarchyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=build()
    def test_report(self):
        self.assertEqual(self.r,json.loads(PUBLIC.read_text(encoding="utf-8")))
    def test_full_session_final_cut(self):
        for v in self.r["results"].values():
            x=v["session18_33"]
            self.assertEqual(x["target_rank"],4)
            self.assertEqual(x["target_distance_ticks"],102)
            self.assertEqual(x["levels"][3]["timeframes"],[1,5,15,30])
            self.assertTrue(x["alternatives"]["min_tf_5_width_1"]["matches_illustrated"])
            self.assertFalse(x["alternatives"]["min_tf_1_width_1"]["matches_illustrated"])
    def test_no_source_promotion(self):
        self.assertIsNone(self.r["source_timeframe_priority"])
        self.assertFalse(self.r["source_target_rule_confirmed"])
        for rs in self.r["results"].values():
            for x in rs.values():
                self.assertFalse(x["execution_authorized"])
                self.assertIsNone(x["source_selected"])
