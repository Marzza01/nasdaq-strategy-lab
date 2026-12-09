import json
import unittest
from fede_2026_m3_poi_target_crosscheck import build,PUBLIC,review

class M3POITargetTests(unittest.TestCase):
    def test_reproducible(self):
        r=build()
        self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        for sym in ("NQ","MNQ"):
            x=r["symbols"][sym]
            self.assertEqual(x["poi"],{"formation_bar":"08:50","available":"08:55",
                "first_contact_bar":"09:53","lower_edge_reached_by_cut":False})
            low=x["swept_low"]
            self.assertEqual(low["1m_confirmed"],{"1":["09:22"],"2":["09:23"]})
            self.assertEqual(low["5m_confirmed"],{"1":["09:30"],"2":["09:35"]})
            self.assertEqual(low["first_strict_breach_bar"],"09:52")
            self.assertEqual(low["first_recovery_close_bar"],"09:53")
            self.assertTrue(low["1m_close_below_observed"])
            self.assertFalse(low["5m_close_below_observed"])
            high=x["upper_reference"]
            self.assertEqual(high["1m_confirmed"],{"1":["09:50"],"2":[]})
            self.assertIsNone(high["first_touch_after_origin_by_cut"])
            self.assertEqual(high["first_touch_after_cut"],"09:55")
            for v in x["frames"].values():
                self.assertTrue(v["fit"]["negative_slope"])
                self.assertLess(v["fit"]["normalized_rmse"],.01)
                self.assertLess(abs(v["mark_minus_local_reference_points"]["swept_line"]),1)
                self.assertTrue(2.5<v["mark_minus_local_reference_points"]["poi_upper"]<4.5)
            self.assertLess(abs(x["frames"]["915"]["mark_minus_local_reference_points"]["upper_line"]),1)
            self.assertTrue(-33<x["frames"]["915"]["tool_target_minus_upper_line_points"]<-31)
        for key in ("subminute_ohlc_verified","source_30s_trigger_adjudicated","exact_poi_bounds_verified",
                    "target_selection_rule_confirmed","source_execution_verified","raw_prices_published"):
            self.assertFalse(r[key])
        self.assertEqual((r["signals"],r["backtest_trades"]),(0,0))

    def test_missing_prefix_rejected(self):
        with self.assertRaisesRegex(ValueError,"Bounded"):
            review([])
