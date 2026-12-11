import unittest,json
from fede_2026_m1_aug20_causal_bracket import build,inspect,PUBLIC,ORIGIN,CUT
from fede_2026_asia_pm_candidates import DATA,load,contiguous

class Aug20CausalBracketTests(unittest.TestCase):
    def test_reproduced_comparison(self):
        r=build()
        self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        for sym in ("NQ","MNQ"):
            x=r["symbols"][sym]
            self.assertEqual(x["formation_minutes"],[36])
            for n in ("980","995"):
                s=x["samples"][n]
                self.assertEqual(s["calibration_minutes"],list(range(35,41)))
                self.assertLess(s["calibration"]["normalized_rmse"],.02)
                self.assertTrue(s["stop_offsets"]["opening_to_cut_high"]["below_all"])
                self.assertLess(abs(s["entry_offset"]["offset_points"]),.5)
                self.assertEqual(s["displayed_stop_ticks"],255)
            self.assertIsNone(x["source_selected_gap"])
        self.assertEqual(r["symbols"]["ES"]["strict_close_candidate_count"],0)
        self.assertGreater(r["symbols"]["ES"]["samples"]["995"]["calibration"]["normalized_rmse"],.2)
        self.assertNotEqual(r["aug17_last_drawing_stop_ticks"],r["aug20_last_drawing_stop_ticks"])
        self.assertIsNone(r["source_fixed_stop"])
        self.assertFalse(r["execution_authorized"])
    def test_prefix_guard(self):
        bars=contiguous(load(DATA),ORIGIN,CUT+1)
        for b in (bars,bars[:CUT-1],bars[1:]):
            with self.assertRaises(ValueError):inspect(b)
