import json
import unittest
from fede_2026_m1_poi_target_crosscheck import build,PUBLIC,first

class M1POITargetTests(unittest.TestCase):
    def test_reproducible(self):
        r=build()
        self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        for sym in ("NQ","MNQ"):
            x=r["symbols"][sym]
            self.assertEqual(x["poi"],{"creation_bar":"08:30","available":"09:00",
                "first_postformation_contact":"09:30","upper_edge_reached_by_decision":False,
                "first_close_below_lower_after_opening_contact":"09:31"})
            self.assertEqual(x["target"]["pivot_available"],{"1":["08:51"],"2":["08:52"]})
            self.assertIsNone(x["target"]["first_touch_by_decision"])
            self.assertEqual(x["target"]["first_later_touch"],"09:38")
            self.assertEqual([v["first_strict_breach_by_decision"] for v in x["illustrative_highs"]],["09:25","09:30"])
            self.assertEqual([v["first_close_inside_after_breach"] for v in x["illustrative_highs"]],["09:27","09:32"])
            self.assertEqual(x["same_close_inversion_creation_bars"],["09:26","09:31"])
            for f in x["frames"].values():
                self.assertTrue(f["fit"]["negative_slope"])
                self.assertLess(f["fit"]["normalized_rmse"],.006)
                self.assertLess(abs(f["mark_minus_local_reference_points"]["target_line"]),.1)
                self.assertLess(abs(f["mark_minus_local_reference_points"]["poi_upper"]),.3)
                self.assertTrue(-1.6<f["mark_minus_local_reference_points"]["poi_lower"]<-1)
            self.assertTrue(19<x["frames"]["1182"]["tool_entry_minus_inversion_close_points"]<20)
        self.assertTrue(r["illustrative_highs_not_source_selected"])
        for key in ("exact_feed_verified","source_poi_rule_confirmed","source_target_rule_confirmed","source_execution_verified","raw_prices_published"):
            self.assertFalse(r[key])
        self.assertEqual((r["signals"],r["backtest_trades"]),(0,0))

    def test_cutoff(self):
        self.assertIsNone(first([0,1,2],0,2,lambda x:x==2))
        self.assertEqual(first([0,1,2],0,3,lambda x:x==2),2)
