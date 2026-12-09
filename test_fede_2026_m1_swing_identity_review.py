import json
import unittest
from fede_2026_m1_swing_identity_review import build,inspect,PUBLIC

class M1SwingIdentityReviewTests(unittest.TestCase):
    def test_reproduction(self):
        r=build()
        self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        for x in r["symbols"].values():
            a,b,c=x["references"]
            self.assertEqual([q["reference_bar"] for q in (a,b,c)],["09:10","09:27","09:30"])
            self.assertEqual([q["first_strict_breach"] for q in (a,b,c)],["09:25","09:30","09:31"])
            self.assertEqual(a["pivot_confirmation"],{"1":["09:12"],"2":["09:13"]})
            self.assertEqual(b["pivot_confirmation"],{"1":["09:29"],"2":["09:30"]})
            self.assertEqual(c["pivot_confirmation"],{"1":[],"2":[]})
            self.assertTrue(all(b["confirmed_by_breach_bar_start"].values()))
            self.assertFalse(any(c["confirmed_by_breach_bar_start"].values()))
            self.assertEqual(c["completed_bar_extreme_available"],"09:31")
            self.assertFalse(x["opening_0930_high_confirmed_pivot_before_0931"])
            self.assertEqual([[v["relation"] for v in q["historical_inversions_vs_first_breach"]] for q in (a,b,c)],
                             [["formed_after","formed_after"],["formed_before","formed_after"],["formed_before","formed_on_breach_bar"]])
            self.assertTrue(all(v["first_strict_close_bar"]=="09:32" for q in (a,b,c) for v in q["historical_inversions_vs_first_breach"]))
            self.assertFalse(x["both_comparators_formed_before_any_single_candidate_first_breach"])
            self.assertTrue(all(q["source_selected"] is None for q in (a,b,c)))
        for k in ("source_sweep_selected","source_leg_selected","source_trigger_selected"):
            self.assertIsNone(r[k])
        for k in ("strict_pre_sweep_rule_transfer_authorized","source_2026_ifvg_rule_confirmed","execution_authorized"):
            self.assertFalse(r[k])
        self.assertEqual((r["signals"],r["backtest_trades"]),(0,0))

    def test_incomplete_rejected(self):
        with self.assertRaisesRegex(ValueError,"complete"):
            inspect([])
