import json
import unittest
from fede_2026_m2_poi_target_crosscheck import build,PUBLIC,first_observed

class M2POITargetTests(unittest.TestCase):
    def test_reproducible(self):
        r=build()
        self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        for sym in ("NQ","MNQ"):
            x=r["symbols"][sym]
            self.assertEqual(x["target"]["pivot_available"],{"1":["07:55"],"2":["08:00"]})
            self.assertEqual(x["intermediate"]["pivot_available"],{"1":["09:44"],"2":["09:45"]})
            self.assertIsNone(x["target"]["first_hit_after_bar_before_decision"])
            self.assertIsNone(x["intermediate"]["first_hit_after_bar_before_decision"])
            self.assertEqual(x["target"]["first_hit_after_decision"],"09:49")
            self.assertEqual(x["intermediate"]["first_hit_after_decision"],"09:48")
            self.assertTrue(x["one_minute_inversion_identity"])
            self.assertEqual(x["five_minute_poi"],{"creation_bar":"09:40","available":"09:45",
                "first_postformation_contact_bar":"09:45","contact_by_inversion":True,
                "upper_edge_reached_by_inversion":False,"decision_close_below_lower":True})
            for frame in x["frames"].values():
                self.assertTrue(frame["fit"]["negative_slope"])
                self.assertLess(frame["fit"]["normalized_rmse"],.01)
                self.assertLess(abs(frame["mark_minus_local_reference_points"]["target_line"]),2)
            f=x["frames"]["1081"]
            self.assertLess(abs(f["mark_minus_local_reference_points"]["intermediate_line"]),.25)
            self.assertLess(abs(f["mark_minus_local_reference_points"]["tool_entry"]),.25)
            self.assertLess(f["mark_minus_local_reference_points"]["poi_lower"],-2.5)
            self.assertTrue(-3.3<f["tool_target_minus_line_points"]<-2.9)
        self.assertGreater(r["symbols"]["ES"]["frames"]["1050"]["fit"]["normalized_rmse"],.1)
        for key in ("exact_poi_bounds_verified","target_selection_rule_confirmed","source_execution_verified","raw_prices_published"):
            self.assertFalse(r[key])
        self.assertEqual((r["signals"],r["backtest_trades"]),(0,0))

    def test_hit_cutoff(self):
        bars=[{"low":100},{"low":98},{"low":97}]
        self.assertIsNone(first_observed(bars,0,1,98,"low"))
        self.assertEqual(first_observed(bars,0,2,98,"low"),1)
        self.assertEqual(first_observed(bars,2,3,98,"low"),2)
