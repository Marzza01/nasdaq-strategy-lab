import unittest,json
from datetime import datetime
from fede_2026_source_schedule import NY
from fede_2026_asia_pm_candidates import DATA,load,contiguous
from fede_2026_m1_stop_source_audit import build,review,PUBLIC

class StopSourceTests(unittest.TestCase):
    def test_reproducible_discrimination(self):
        r=build()
        self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        for s,x in r["symbols"].items():
            self.assertEqual(x["calibration_clocks"],[f"09:{i}" for i in range(25,33)])
            self.assertLess(x["calibration"]["normalized_rmse"],.006)
            offsets=x["stop_offsets"]
            for k in ("high_09:27","high_09:32","ifvg_926_upper","ifvg_931_upper"):
                self.assertTrue(offsets[k]["strictly_above_all_fits"],(s,k))
            for k in ("high_09:30","high_09:31","opening_to_cut_high","poi_upper","ifvg_931_triplet_high"):
                self.assertTrue(offsets[k]["strictly_below_all_fits"],(s,k))
            self.assertAlmostEqual(x["drawn_gross_reward_risk"],1.928105)
            self.assertGreater(x["entry_vs_trigger_close"]["leave_one_out_min"],19)
            self.assertIsNone(x["source_stop_selected"])
        self.assertEqual(r["narrated_example_gross_rr"],1.3)
        self.assertFalse(r["drawing_and_narration_equivalence_confirmed"])
        self.assertFalse(r["historical_daily_definition"]["transferred_to_2026"])
        self.assertFalse(r["execution_authorized"])
    def test_prefix_guard(self):
        bars=contiguous(load(DATA),datetime(2026,8,16,18,tzinfo=NY),934)
        with self.assertRaises(ValueError):review(bars)
        with self.assertRaises(ValueError):review(bars[:932])
        bad=bars[:933];bad[1]=bad[2]
        with self.assertRaises(ValueError):review(bad)
