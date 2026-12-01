import unittest
from datetime import datetime,timezone,timedelta
from fede_ifvg_path_gate import evaluate_single_clear_fvg_path, apply_path_gate_to_evidence
from fede_b2026_candidate import B2026Evidence
def bars(ranges,tf):
    start=datetime(2026,11,9,14,30,tzinfo=timezone.utc)
    return [{"timestamp":start+timedelta(minutes=tf*i),"open":o,"high":h,"low":l,"close":c}
            for i,(o,h,l,c) in enumerate(ranges)]
class FedePathGateTests(unittest.TestCase):
    def test_switch_timeframe_to_single_gap(self):
        one=bars([(99,100,98,99),(101,102,100.5,101),(103,104,102.5,103),(105,106,104.5,105),(107,108,106.5,107)],1)
        three=bars([(99,100,98,99),(101,102,100.5,101),(103,104,102.5,103)],3)
        r=evaluate_single_clear_fvg_path({1:one,3:three},current_price=99.5,liquidity_target=110,
            as_of_indices={1:4,3:2},visual_review={1:True,3:True})
        self.assertEqual(r["status"],"single_clear_fvg_confirmed")
        self.assertEqual(r["selected_timeframe_minutes"],3)
        self.assertIs(r["single_clear_fvg_on_path_evidence"],True)
        self.assertEqual(r["timeframes"][0]["path_fvg_count"],3)
    def test_manual_visual_review_required(self):
        b=bars([(99,100,98,99),(101,102,100.5,101),(103,104,102.5,103)],1)
        r=evaluate_single_clear_fvg_path({1:b},current_price=99.5,liquidity_target=110,
            as_of_indices={1:2},visual_review={1:None})
        self.assertEqual(r["status"],"needs_manual_visual_review")
        self.assertIsNone(r["single_clear_fvg_on_path_evidence"])
    def test_missing_target_never_passes(self):
        r=evaluate_single_clear_fvg_path({1:[]},current_price=105,liquidity_target=None,
            as_of_indices={1:0},visual_review={1:True})
        self.assertEqual(r["status"],"needs_manual_liquidity_target")
    def test_multiple_clear_timeframes_need_manual_choice(self):
        b1=bars([(99,100,98,99),(101,102,100.5,101),(103,104,102.5,103)],1)
        b3=bars([(99,100,98,99),(101,102,100.5,101),(103,104,102.5,103)],3)
        r=evaluate_single_clear_fvg_path({1:b1,3:b3},current_price=99.5,liquidity_target=110,
            as_of_indices={1:2,3:2},visual_review={1:True,3:True})
        self.assertEqual(r["status"],"manual_timeframe_selection_required")
        self.assertFalse(r["eligible"])
    def test_path_result_integrates_with_candidate_gate(self):
        b=bars([(99,100,98,99),(101,102,100.5,101),(103,104,102.5,103)],1)
        r=evaluate_single_clear_fvg_path({1:b},current_price=99.5,liquidity_target=110,
            as_of_indices={1:2},visual_review={1:True})
        evidence=B2026Evidence(timestamp=datetime(2026,11,9,14,30,tzinfo=timezone.utc))
        updated=apply_path_gate_to_evidence(evidence,r)
        self.assertTrue(updated.single_clear_fvg_on_path)
        self.assertIsNone(evidence.single_clear_fvg_on_path)
    def test_future_gap_excluded(self):
        b=bars([(99,100,98,99),(101,102,100.5,101),(103,104,102.5,103)],1)
        r=evaluate_single_clear_fvg_path({1:b},current_price=101.5,liquidity_target=110,
            as_of_indices={1:1},visual_review={1:True})
        self.assertEqual(r["status"],"blocked_no_single_clear_fvg_on_any_timeframe")
if __name__=="__main__": unittest.main()

