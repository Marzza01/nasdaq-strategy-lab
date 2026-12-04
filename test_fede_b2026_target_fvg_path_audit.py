import unittest
import pandas as pd
from fede_b2026_target_fvg_path_audit import directional_candidates,touch_before_entry,build_report

class TargetFvgPathAuditTests(unittest.TestCase):
    def test_directional_target_selection_uses_only_relevant_side(self):
        context={"prev_day_high":110,"prev_week_high":120,
                 "prev_day_low":90,"prev_week_low":80}
        long=directional_candidates("long",100,context)
        short=directional_candidates("short",100,context)
        self.assertEqual([x["name"] for x in long],["prev_day_high","prev_week_high"])
        self.assertEqual([x["name"] for x in short],["prev_day_low","prev_week_low"])
        self.assertEqual(long[0]["distance"],10)
        self.assertEqual(short[0]["distance"],10)
        self.assertEqual(directional_candidates("long",125,context),[])
        with self.assertRaises(ValueError):directional_candidates("flat",100,context)

    def test_target_touch_is_causal_and_directional(self):
        idx=pd.date_range("2026-07-30T18:00:00-04:00",periods=3,freq="min")
        bars=pd.DataFrame({"high":[100,111,109],"low":[99,101,98]},index=idx)
        long=touch_before_entry(bars,110,"long")
        short=touch_before_entry(bars,98,"short")
        self.assertTrue(long["touched"])
        self.assertEqual(long["minutes"],1)
        self.assertEqual(long["first_available_at"],"2026-07-30T18:02:00-04:00")
        self.assertTrue(short["touched"])
        self.assertEqual(short["minutes"],1)
        self.assertIsNone(touch_before_entry(bars,120,"long")["first_available_at"])

    def test_real_six_sweeps_seven_variants_and_fvg_reconciliation(self):
        targets,paths,s=build_report()
        self.assertEqual(s["unique_sweep_groups"],6)
        self.assertEqual(s["timeframe_variants"],7)
        self.assertEqual(s["directional_prior_day_week_targets"],13)
        self.assertEqual(s["favorable_target_path_combinations"],65)
        self.assertTrue(s["all_proxy_selections_match_existing_directional_generator"])
        self.assertTrue(s["all_source_timeframe_counts_reconcile"])
        self.assertEqual(s["proxy_targets_already_touched_before_ifvg"],1)
        self.assertEqual(s["source_timeframe_variants_with_exactly_one_geometric_fvg"],1)
        self.assertEqual(s["source_timeframe_variants_with_exactly_one_untouched_fvg"],6)
        self.assertEqual(s["source_timeframe_variants_with_exactly_one_not_fully_filled_fvg"],2)
        self.assertEqual(s["primary_unique_sweeps_with_exactly_one_untouched_fvg"],6)
        self.assertEqual(s["alternative_same_sweep_variants"],1)
        self.assertEqual(s["july31_next_same_side_target"]["price"],29363.5)
        self.assertFalse(s["july31_next_same_side_target"]["already_touched_before_ifvg"])
        self.assertEqual(s["july31_next_same_side_target"]["geometric_counts"],{"1":204,"2":106,"3":79,"5":46,"15":18})
        self.assertEqual(s["july31_next_same_side_target"]["untouched_counts"],{"1":3,"2":5,"3":4,"5":2,"15":3})
        self.assertEqual(s["july31_next_same_side_target"]["exactly_one_untouched_timeframes"],[])
        self.assertEqual(targets.loc[targets.selected_proxy,"rank_by_distance"].tolist(),[1]*7)
        self.assertEqual(int(targets.loc[targets.selected_proxy,"target_touched_before_ifvg"].sum()),1)
        touched=targets.loc[targets.selected_proxy & targets.target_touched_before_ifvg].iloc[0]
        self.assertEqual(touched.trading_date,"2026-07-31")
        self.assertEqual(touched.first_target_touch_available_at,"2026-07-30T18:03:00-04:00")
        self.assertFalse(paths.source_rule_pass.any())
        self.assertFalse(paths.visual_clarity_adjudicated.any())
        self.assertEqual(len(paths),65)
        self.assertEqual(int(paths.loc[paths.selected_proxy & paths.path_timeframe_minutes.eq(paths.ifvg_timeframe_minutes),"event_id"].nunique()),7)
        self.assertEqual(int(paths.loc[paths.selected_proxy & paths.path_timeframe_minutes.eq(paths.ifvg_timeframe_minutes) & paths.is_primary_variant,"sweep_group_id"].nunique()),6)
        alt=paths.loc[paths.is_primary_variant.eq(False) & paths.selected_proxy & paths.path_timeframe_minutes.eq(15)].iloc[0]
        self.assertEqual((alt.geometric_count,alt.untouched_count,alt.not_fully_filled_count),(1,0,1))
        self.assertEqual(int(paths.loc[paths.selected_proxy & paths.path_timeframe_minutes.eq(paths.ifvg_timeframe_minutes),"sweep_group_id"].nunique()),6)

if __name__=="__main__":unittest.main()
