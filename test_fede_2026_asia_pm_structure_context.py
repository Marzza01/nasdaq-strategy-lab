import json
import unittest
from datetime import datetime,timedelta,timezone
from fede_2026_asia_pm_structure_context import build,PUBLIC,snapshot,pivots,htf_state

def ref(side,price,pivot,available):
    return dict(side=side,price=price,pivot=pivot,available=available)
def bar(close,high=None,low=None):
    return {"close":close,"high":close if high is None else high,"low":close if low is None else low}

class AsiaStructureTests(unittest.TestCase):
    def test_reproduce(self):
        r,days=build()
        self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual(r["dates"],132)
        self.assertEqual(r["counts"],{"inversions":2573,"any_aligned":675,"any_opposed":533,
            "both_aligned_and_opposed":92,"neither":1457,"any_aligned_close_continuation":296,
            "any_aligned_same_tf_close_continuation":259,"any_aligned_with_poi_and_unreached_target":606})
        self.assertEqual([x["aligned"] for x in r["structure_by_configuration"].values()],[254,264,132,110,42,13])
        for x in r["structure_by_configuration"].values():
            self.assertEqual(sum(v for k,v in x.items() if k.startswith("state_") and k!="state_or_direction_changed"),2573)
            self.assertLessEqual(x["aligned_same_tf_close_continuation"],x["aligned_close_continuation"])
        for day in days:
            for x in day["records"]:
                self.assertIsNone(x["model"])
                self.assertIsNone(x["selected_structure"])
                self.assertFalse(x["execution_authorized"])
                for cfg in x["configurations"].values():
                    for phase,cut in (("at_formation",x["created"]),("at_decision",x["decision"])):
                        z=cfg[phase]
                        for pivot in z["pivots"]:
                            self.assertLessEqual(pivot["available"],cut)
                        if z["direction"] is not None:
                            self.assertGreater(z["pullback_fraction"],0)
                            self.assertLess(z["pullback_fraction"],1)
                            if z["post_confirmation_same_tf_close_break"]:
                                self.assertTrue(z["post_confirmation_close_break"])
        self.assertFalse(r["htf_trend_adjudicated"])
        self.assertEqual((r["signals"],r["backtest_trades"]),(0,0))

    def test_ordered_pullback_and_confirmation_cutoff(self):
        refs=[ref(1,110,0,5),ref(-1,100,5,10),ref(1,120,10,15),ref(-1,105,15,20)]
        bars=[bar(110) for _ in range(30)]
        bars[19]=bar(121)
        bars[20]=bar(121)
        self.assertEqual(snapshot(refs,bars,19,5)["state"],"insufficient")
        a=snapshot(refs,bars,20,5)
        self.assertEqual(a["direction"],1)
        self.assertEqual(a["pullback_fraction"],0.75)
        self.assertFalse(a["post_confirmation_close_break"])
        b=snapshot(refs,bars,21,5)
        self.assertTrue(b["post_confirmation_close_break"])
        self.assertFalse(b["post_confirmation_same_tf_close_break"])
        bars[24]=bar(122)
        self.assertTrue(snapshot(refs,bars,25,5)["post_confirmation_same_tf_close_break"])
        self.assertEqual(snapshot(refs,bars,21,5),snapshot(refs,bars[:21],21,5))

    def test_ambiguity_at_selection_boundary(self):
        refs=[ref(-1,98,0,5),ref(1,110,0,5),ref(-1,100,5,10),ref(1,120,10,15),ref(-1,105,15,20)]
        self.assertEqual(snapshot(refs,[bar(110)]*25,25,5)["state"],"ambiguous_same_bar")

    def test_opposite_and_htf_unknown(self):
        refs=[ref(-1,100,0,5),ref(1,110,5,10),ref(-1,90,10,15),ref(1,105,15,20)]
        self.assertEqual(snapshot(refs,[bar(100)]*25,20,5)["direction"],-1)
        self.assertEqual(htf_state(refs,19),"insufficient")
        self.assertEqual(htf_state(refs,20),"lower_highs_lows")
