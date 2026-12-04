import json
import unittest
import pandas as pd
from fede_oct07_case_adjudication import OUT

class Oct07CaseTests(unittest.TestCase):
    def test_observed_sequence(self):
        a=json.loads(OUT.read_text())
        self.assertEqual(a["liquidity"]["earlier_session_minutes_above"],781)
        self.assertEqual(a["liquidity"]["sweep_high"],31286)
        self.assertLess(a["liquidity"]["sweep_close"],a["liquidity"]["reference"])
        self.assertLess(a["poi"]["exit_close"],a["poi"]["lower"])
        self.assertLess(a["ifvg"]["inversion_close"],a["ifvg"]["lower"])
        times=[a["ifvg"]["formed_et"],a["liquidity"]["reclaim_available"],a["poi"]["exit_available"],a["ifvg"]["available_et"]]
        self.assertEqual(sorted(map(pd.Timestamp,times)),list(map(pd.Timestamp,times)))
        self.assertFalse(a["earlier_manipulation_absence_verified"])
        self.assertFalse(a["eligible_for_backtest"])
        self.assertIsNone(a["manual_model"])

    def test_targets_and_paths(self):
        a=json.loads(OUT.read_text())
        self.assertEqual(len(a["target_candidates"]),7)
        self.assertEqual(len(a["path_matrix"]),35)
        for t in a["target_candidates"]:
            for ref in t["references"]:
                if t["reference_type"]=="session_pivot_low":
                    self.assertLessEqual(pd.Timestamp(ref["available_et"]),pd.Timestamp(a["cutoff_et"]))
                    self.assertEqual(ref["observed_minutes_touch_or_below_after_confirmation"],0)
        self.assertEqual(len({(r["target"],r["tf"]) for r in a["path_matrix"]}),35)
        self.assertTrue(all(r["clear_fvg_manual"] is None for r in a["path_matrix"]))
        r=next(r for r in a["path_matrix"] if r["target"]==31219 and r["tf"]==3)
        self.assertEqual((r["untouched_before_tail"],r["untouched_at_decision"]),(1,0))

    def test_cross_market_not_adjudicated(self):
        a=json.loads(OUT.read_text())["cross_market"]
        self.assertGreater(a["nq_current_high"],a["nq_reference_high"])
        self.assertLess(a["es_current_high"],a["es_reference_high"])
        self.assertTrue(a["reference_times_differ"])
        self.assertIsNone(a["source_smt_mapping"])
