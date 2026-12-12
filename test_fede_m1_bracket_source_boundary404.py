import unittest
from fede_m1_bracket_source_boundary404 import build,buffers
class BoundaryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=build()
    def test_frozen_stop_not_supported_by_both(self):
        x=self.r["anchor_comparisons"]["invalidation_bar_high"]
        self.assertEqual(x["common_buffer_ticks"]["8"],[])
        self.assertFalse(x["frozen_one_tick_compatible_all_at_4tick_allowance"])
    def test_opening_extreme_below_drawn_stop_not_assumed(self):
        x=self.r["anchor_comparisons"]["opening_to_cut_high"]
        self.assertTrue(all(a["offset_points"]<0 for a in x["observations"]))
        self.assertEqual(x["common_buffer_ticks"]["8"],[])
    def test_buffer_arithmetic(self):
        self.assertEqual(buffers({"loo_min":0.25,"loo_max":0.5},1),[0,1,2,3])
        self.assertEqual(buffers({"loo_min":-3,"loo_max":-2},1),[])
        with self.assertRaises(ValueError):buffers({"loo_min":1,"loo_max":0},1)
    def test_management_scope(self):
        m=self.r["management"]
        self.assertEqual(m["risk_percent_range"],["0.5","0.7"])
        self.assertFalse(m["be_mandatory"])
        for key in ("source_exact_be_price","source_partial_quantity","source_minimum_rr","source_reentry_after_be"):
            self.assertIsNone(m[key])
        self.assertFalse(self.r["source_rule_certified"])
    def test_drawings_not_fixed_ratio(self):
        self.assertEqual(len({x["stop_ticks"] for x in self.r["drawings"]}),2)
        self.assertEqual(len({x["ratio_exact"] for x in self.r["drawings"]}),4)
