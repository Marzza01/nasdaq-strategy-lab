import unittest
import pandas as pd
from fede_b2026_structure_poi_adjudication_packet import (_location,_fvg_poi_screen,build_packet,build_protected_swing_review,PROTECTED_SWING_SOURCE_CHECKLIST,PROTECTED_REVIEW_FIELDS)

class StructurePOIAdjudicationPacketTests(unittest.TestCase):
    def test_price_location_is_descriptive_only(self):
        self.assertEqual(_location(99,100,110),"below")
        self.assertEqual(_location(105,100,110),"inside_or_at")
        self.assertEqual(_location(111,100,110),"above")

    def test_conservative_poi_screen_requires_causal_intact_aligned_reaction(self):
        row=dict(direction_aligned=True,formed_before_penetration_bar=True,
            prior_far_edge_reached=False,prior_tf_body_close_beyond=False,
            first_contact_available_et="2026-10-07T10:26:00-04:00",
            first_later_directional_exit_close_et="2026-10-07T10:27:00-04:00",
            first_later_opposite_far_edge_close_et=None)
        self.assertTrue(_fvg_poi_screen(row,pd.Timestamp("2026-10-07T10:28:00-04:00")))
        self.assertFalse(_fvg_poi_screen(row,pd.Timestamp("2026-10-07T10:26:00-04:00")))
        bad=dict(row,prior_far_edge_reached=True)
        self.assertFalse(_fvg_poi_screen(bad,pd.Timestamp("2026-10-07T10:28:00-04:00")))
        bad=dict(row,direction_aligned=False)
        self.assertFalse(_fvg_poi_screen(bad,pd.Timestamp("2026-10-07T10:28:00-04:00")))
        bad=dict(row,first_later_opposite_far_edge_close_et="2026-10-07T10:27:00-04:00")
        self.assertFalse(_fvg_poi_screen(bad,pd.Timestamp("2026-10-07T10:28:00-04:00")))

    def test_protected_swing_worksheet_is_event_specific_and_blank(self):
        _,_,_,events,_=build_packet()
        review=build_protected_swing_review(events)
        self.assertEqual(len(review),6)
        self.assertEqual(review.event_id.tolist(),events.event_id.tolist())
        self.assertEqual(len(PROTECTED_REVIEW_FIELDS),8)
        for field in PROTECTED_REVIEW_FIELDS:
            self.assertTrue((review[field]=="").all(),field)
        for field in ("source_frame_reference","source_audio_timestamp","reviewer_rationale"):
            self.assertTrue((review[field]=="").all(),field)
        self.assertTrue((review.review_status=="pending").all())
        self.assertTrue(review.source_rule_reference.str.contains("Day 26").all())

    def test_full_packet_preserves_causality_and_manual_gates(self):
        pivots,ranges,pois,events,s=build_packet()
        self.assertEqual(s["variants"],7)
        self.assertEqual(s["unique_sweep_groups"],6)
        self.assertEqual(s["primary_unique_events"],6)
        self.assertEqual(s["alternative_same_sweep_variants"],1)
        self.assertGreater(s["primary_pivot_candidate_rows"],0)
        self.assertGreater(s["primary_range_candidate_pairs"],0)
        self.assertEqual(s["daily_weekly_pivot_candidate_rows"],70)
        self.assertEqual(s["daily_weekly_range_candidate_pairs"],23)
        self.assertEqual(s["primary_pivot_candidate_rows"],324)
        self.assertEqual(s["primary_range_candidate_pairs"],137)
        self.assertIn("1d",s["pivot_candidates_by_timeframe"])
        self.assertIn("1w",s["range_candidates_by_timeframe"])
        self.assertEqual(sum(sum(v.values()) for v in s["range_candidates_by_event_timeframe"].values()),s["primary_range_candidate_pairs"])
        june_weekly=pivots.loc[(pivots.trading_date.astype(str)=="2026-06-03") & pivots.timeframe_label.eq("1w")]
        self.assertTrue(june_weekly.empty)
        self.assertEqual(s["source_review_questions"],7)
        self.assertEqual(s["source_review_questions_still_pending"],7)
        self.assertEqual(s["source_review_questions_partially_answered"],7)
        self.assertEqual(s["protected_swing_review_checklist_items"],8)
        self.assertEqual(s["protected_swing_review_worksheet_rows"],6)
        self.assertEqual(s["protected_swing_review_worksheet_fields"],8)
        self.assertEqual(s["protected_swing_review_worksheet_populated_fields"],0)
        self.assertEqual(s["protected_swing_review_worksheet_path"],"reports\\fede_b2026_protected_swing_review_2026-12-03.csv")
        self.assertEqual([x["video_id"] for x in s["protected_swing_source_references"]], ["l568b_-taTY","IBQs-wdBQ6g"])
        self.assertEqual(len(PROTECTED_SWING_SOURCE_CHECKLIST),8)
        self.assertTrue((pivots.selected_protected_swing=="").all())
        self.assertTrue((ranges.selected_protected_swing=="").all())
        self.assertEqual(s["source_preview_sheets"],10)
        self.assertIn("ten timestamped Spanish auto-caption VTT sources indexed",s["source_preview_scope"])
        self.assertEqual(s["conservative_fvg_poi_evidence_candidates"],3)
        self.assertEqual(s["conservative_fvg_poi_candidates_by_event"],
            {"2026-07-31":1,"2026-09-25":1,"2026-10-07":1})
        self.assertEqual(s["weekly_sequence_limited_events"],["2026-06-03"])
        self.assertTrue(s["all_pivots_causally_confirmed"])
        self.assertTrue(s["all_range_bounds_causally_confirmed_before_freeze"])
        self.assertTrue(s["no_future_bars_added"])
        self.assertEqual(s["manual_daily_bias_labels"],0)
        self.assertEqual(s["manual_external_range_selections"],0)
        self.assertEqual(s["manual_protected_swing_selections"],0)
        self.assertEqual(s["manual_poi_adjudications"],0)
        self.assertEqual(s["manual_model_selections"],0)
        self.assertEqual(s["trade_signals"],0)
        self.assertEqual(s["backtest_trades"],0)
        self.assertTrue((pivots.loc[pivots.snapshot.eq("pre_penetration"),"age_minutes_at_snapshot"]>=0).all())
        self.assertTrue((pivots.loc[pivots.snapshot.eq("at_decision"),"age_minutes_at_snapshot"]>=0).all())
        self.assertTrue((ranges.range_height_points>0).all())
        candidates=pois.loc[pois.conservative_fvg_poi_evidence_candidate]
        self.assertTrue((pd.to_datetime(candidates.first_contact_available_et)<=pd.to_datetime(candidates.decision_et)).all())
        self.assertTrue((events.manual_daily_bias=="").all())
        self.assertTrue((events.manual_external_range=="").all())
        self.assertTrue((events.manual_protected_swing=="").all())

if __name__=="__main__":unittest.main()
