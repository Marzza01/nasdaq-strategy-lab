import hashlib
import json
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parent
REPORT=ROOT/"reports"/"fede_b2026_six_event_visual_chronology_triage_2026-12-04.json"
AUDIT=ROOT/"reports"/"fede_b2026_manual_review_6_unique_audit.json"
class TestFedeB2026SixEventVisualChronologyTriage(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.data=json.loads(REPORT.read_text(encoding="utf-8")); cls.audit=json.loads(AUDIT.read_text(encoding="utf-8")); cls.events={x["trading_date"]:x for x in cls.data["event_reviews"]}
 def test_six_unique_events_seven_chart_rows_and_duplicate_tf_group(self):
  self.assertEqual(self.data["scope"]["unique_events"],6); self.assertEqual(self.data["scope"]["source_chart_rows"],7); self.assertEqual(self.data["scope"]["alternative_timeframe_groups"],1); self.assertEqual(len(self.data["event_reviews"]),6); self.assertIn("5;15",self.events["2026-09-25"]["alternative_ifvg_timeframes_minutes"])
 def test_only_july_31_has_distinct_in_window_chronology(self):
  self.assertEqual(self.data["summary"]["within_candidate_window_distinct_bar_sequence"],1); self.assertEqual(self.events["2026-07-31"]["visual_chronology_status"],"chronology_only_pass_candidate"); self.assertEqual(self.events["2026-07-31"]["penetration_to_reclaim_minutes"],14.0); self.assertIn("1m context contains 35 bars and is now visually reviewed",self.events["2026-07-31"]["visual_note"])
  self.assertEqual(self.data["scope"]["visual_charts_reviewed"],8); self.assertEqual(self.data["scope"]["decision_charts_reviewed"],7); self.assertEqual(self.data["scope"]["one_minute_context_visual_review_status"],"visually_reviewed")
  context=next(x for x in self.events["2026-07-31"]["visual_crosscheck"]["charts"] if x["role"]=="1m_context_chart"); self.assertEqual(context["visual_review_status"],"visually_reviewed"); self.assertEqual(context["rendered_png_sha256"],"755E82A92AAF720DA1D35A5F548B2024029601AF0D75D5DC59E7D44677B2C223")
  rendered_png=ROOT/context["rendered_png"]; self.assertTrue(rendered_png.is_file()); self.assertEqual(hashlib.sha256(rendered_png.read_bytes()).hexdigest().upper(),context["rendered_png_sha256"])
 def test_same_bar_and_outside_window_candidates_are_not_passed(self):
  self.assertEqual(self.data["summary"]["within_candidate_window_same_bar_order_ambiguous"],3); self.assertEqual(self.data["summary"]["outside_candidate_window_penetration"],2)
  for date in ("2026-06-03","2026-10-07","2026-10-14"): self.assertEqual(self.events[date]["visual_chronology_status"],"intrabar_order_ambiguous")
  for date in ("2026-08-07","2026-09-25"): self.assertEqual(self.events[date]["visual_chronology_status"],"exclude_from_candidate_window_sample")
 def test_manual_adjudication_and_trade_counts_remain_zero(self):
  self.assertEqual(self.data["summary"]["manual_decisions_populated"],0); self.assertEqual(self.audit["manual_decision_fields_populated"],0); self.assertEqual(self.audit["source_ob_adjudications"],0); self.assertEqual(self.audit["source_breaker_adjudications"],0); self.assertTrue(self.data["no_signals"]); self.assertTrue(self.data["no_backtest_trades"]); self.assertFalse(self.data["summary"]["live_trading_authorized"])
 def test_target_proxies_are_not_claimed_as_official_targets(self):
  self.assertTrue(self.data["target_proxy_review"]["all_six_proxies_are_on_the_geometric_side_of_candidate_direction"]); self.assertEqual(self.data["target_proxy_review"]["distance_points_min"],159.25); self.assertEqual(self.data["target_proxy_review"]["distance_points_max"],892.5); self.assertIn("not source-confirmed",self.data["target_proxy_review"]["interpretation"])
if __name__=="__main__": unittest.main()
