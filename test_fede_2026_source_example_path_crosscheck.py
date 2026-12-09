import json
import unittest
from fede_2026_source_example_path_crosscheck import build,PUBLIC,fit

class SourceExamplePathCrosscheckTests(unittest.TestCase):
    def test_fit_exact_and_degenerate(self):
        r,s,b=fit([1,2,3,4],[20,15,10,5])
        self.assertEqual((s,b),(-5,25))
        self.assertEqual(r["normalized_rmse"],0)
        self.assertTrue(r["negative_slope"])
        for x,y in (([1,1,1],[3,2,1]),([1,2],[3,4]),([1,2,3],[4,4,4])):
            with self.assertRaises(ValueError):
                fit(x,y)

    def test_source_crosscheck_reproducible(self):
        r=build()
        self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        for name,case in r["cases"].items():
            syms=case["symbols"]
            for sym in ("NQ","MNQ"):
                self.assertTrue(syms[sym]["fit"]["negative_slope"])
                self.assertLess(syms[sym]["fit"]["normalized_rmse"],0.006)
                self.assertEqual(syms[sym]["within_local_leg"],1)
            self.assertGreater(syms["ES"]["fit"]["normalized_rmse"],0.19)
        for sym in ("NQ","MNQ"):
            m1=r["cases"]["M1"]["symbols"][sym]
            self.assertEqual(m1["same_close_bearish_inversions"],2)
            self.assertEqual([(g["creation_bar"],g["first_strict_wick_bar"],g["strict_close_bar"]) for g in m1["gap_observations"]],
                             [("09:26","09:30","09:32"),("09:31","09:32","09:32")])
            m2=r["cases"]["M2"]["symbols"][sym]
            self.assertEqual(m2["same_close_bearish_inversions"],1)
            g=m2["gap_observations"][0]
            self.assertEqual((g["creation_bar"],g["first_strict_wick_bar"],g["strict_close_bar"]),("09:44","09:45","09:46"))
            self.assertTrue(g["wick_precedes_close"])
            self.assertLess(abs(g["predicted_gap_y_top"]-595),8)
            self.assertLess(abs(g["predicted_gap_y_bottom"]-630),4)
        for key in ("exact_feed_verified","source_path_rule_adjudicated","definitive_ifvg_rule_confirmed","raw_prices_published"):
            self.assertFalse(r[key])
        self.assertEqual((r["signals"],r["backtest_trades"]),(0,0))
