import unittest,json,hashlib
from fede_protected_swing_source_crosswalk476 import build,PUBLIC,DAY26_TIMES,DAY47_TIMES
from pathlib import Path
class SourceCrosswalk476Tests(unittest.TestCase):
 @classmethod
 def setUpClass(cls): cls.r=build()
 def test_source_roles_are_separate(self):
  s=self.r["sources"]
  self.assertNotEqual(s["day47_smt_hierarchy"]["video_id"],s["july_2025_four_step_checklist"]["video_id"])
  self.assertTrue(self.r["crosswalk"]["no_symmetric_high_low_formula"])
  self.assertTrue(s["day47_smt_hierarchy"]["not_a_protected_high_low_lifecycle_rule"])
 def test_day26_protected_high_and_smt_expiry_are_separate(self):
  s=self.r["sources"]["day26_protected_high"]["source_supported"]
  self.assertTrue(s["speaker_calls_high_protected"])
  self.assertTrue(s["smt_confluence_expires_at_intended_objective"])
  self.assertTrue(s["smt_level_may_later_become_liquidity"])
  self.assertTrue(self.r["sources"]["day26_protected_high"]["not_established"]["protected_swing_invalidation_at_smt_expiry"])
 def test_day47_hierarchy_and_visual_limits(self):
  s=self.r["sources"]["day47_smt_hierarchy"]
  self.assertTrue(s["source_supported"]["external_liquidity_swing_more_relevant_than_internal_swing"])
  self.assertTrue(s["source_supported"]["prefer_smt_aligned_with_higher_timeframe_trend"])
  self.assertFalse(s["visual_limits"]["same_timeframe_pairing_proven"])
  self.assertEqual([x["offset_seconds"] for x in s["frames"]],list(DAY47_TIMES))
 def test_july_protected_low_stays_versioned_separate(self):
  s=self.r["sources"]["july_2025_four_step_checklist"]
  self.assertTrue(s["source_supported"]["positive_low_after_liquidity_sweep"])
  self.assertTrue(s["source_supported"]["five_minute_or_higher_fvg_reaction_in_full_setup"])
  self.assertFalse(s["limits"]["symmetric_high_rule_established"])
 def test_six_case_queue_unchanged_and_pending(self):
  q=self.r["six_case_queue"]
  self.assertEqual(q["rows"],6)
  self.assertTrue(q["same_generic_reference_on_all_six_rows"])
  self.assertEqual(q["populated_manual_fields"],0)
  self.assertEqual(q["pending_rows"],6)
  self.assertFalse(q["row_specific_source_frame_or_audio_reference_present"])
 def test_visual_frame_hashes(self):
  d=self.r["sources"]["day26_protected_high"]["new_frames"]
  self.assertEqual([x["offset_seconds"] for x in d],list(DAY26_TIMES))
  for group in (d,self.r["sources"]["day47_smt_hierarchy"]["frames"]):
   for x in group:
    folder="day26_protected_swing_source_review_2026-12-13/frames/" if x["file"].startswith("day26_") else "day47_protected_swing_source_review_2026-12-13/frames/"
    p=Path("reports")/folder/x["file"]
    self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),x["sha256"])
 def test_no_2026_promotion_or_execution(self):
  self.assertFalse(self.r["source_selector_certified"])
  self.assertFalse(self.r["protected_swing_lifecycle_certified"])
  self.assertFalse(self.r["crosswalk"]["definitive_2026_rule_confirmed"])
  self.assertEqual(self.r["trade_signals"],0)
  self.assertEqual(self.r["backtest_trades"],0)
  self.assertEqual(self.r["live_orders"],0)
 def test_deterministic_report(self):
  r=json.loads(PUBLIC.read_text(encoding="utf-8"))
  self.assertEqual(r["section"],476)
  self.assertEqual(r["six_case_queue"],self.r["six_case_queue"])
if __name__=="__main__": unittest.main()
