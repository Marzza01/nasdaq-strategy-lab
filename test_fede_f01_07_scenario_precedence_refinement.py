import json
import unittest
from pathlib import Path
from fede_f01_07_scenario_precedence_refinement import ROOT, build_audit, norm

REPORT=ROOT/"reports"/"fede_f01_07_scenario_precedence_refinement_2026-12-05.json"
DOC=ROOT/"FEDE_F01_07_SCENARIO_PRECEDENCE_REFINEMENT_2026-12-05.md"

class FedeScenarioPrecedenceRefinementTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls): cls.data=build_audit()

 def test_primary_source_is_definitive_2026_video(self):
  s=self.data["primary_source"]
  self.assertEqual(s["video_id"],"IzV6U0RjU7k")
  self.assertEqual(s["published"],"2026-08-27")
  self.assertIn("automatic",s["transcript_quality"])

 def test_scenario_order_is_m1_m2_m3(self):
  p=self.data["scenario_precedence"]
  self.assertEqual(p["evaluation_order"],["M1","M2","M3"])
  self.assertIn("Fallback",p["interpretation"])

 def test_models_are_not_strictly_mutually_exclusive(self):
  p=self.data["scenario_precedence"]
  self.assertTrue(p["same_day_cooccurrence_supported"])
  self.assertFalse(self.data["summary"]["strict_mutual_exclusivity"])
  self.assertEqual(p["cooccurrence_evidence"],["13:20-13:27","16:04-16:21"])

 def test_cooccurrence_does_not_authorize_stacking_trades(self):
  p=self.data["scenario_precedence"]
  self.assertIn("Once a variable has been traded",p["execution_guard"])
  self.assertIn("TP or SL",p["execution_guard"])
  self.assertIn("one trade per session",p["session_plan_verbatim"].lower())
  self.assertTrue(self.data["summary"]["one_trade_guard_preserved"])

 def test_m1_m2_trend_alignment_is_ideal_not_hard_veto(self):
  s=self.data["model_direction_and_timeframes"]["m1_m2_trend_alignment"].lower()
  self.assertIn("ideal",s)
  self.assertIn("not",s)
  self.assertTrue(self.data["summary"]["m1_m2_trend_ideal_preserved"])

 def test_m3_counterdirectional_long_is_one_example(self):
  m=self.data["model_direction_and_timeframes"]["m3_counter_directional_example"]
  self.assertEqual(m["date"],"2026-08-20")
  self.assertEqual(m["timeframe"],"30s")
  self.assertEqual(m["direction"],"long")
  self.assertIn("more bearish",m["global_context"])
  self.assertIn("One counter-directional",m["interpretation"])
  self.assertFalse(self.data["summary"]["m3_general_countertrend_rule"])

 def test_htf_context_is_not_universalized_to_1m(self):
  h=self.data["model_direction_and_timeframes"]["htf_context"]
  self.assertIn("for a 1m entry",h.lower())
  self.assertIn("30s",h)
  self.assertTrue(self.data["summary"]["m3_30s_example_verified"])

 def test_m2_5m_fvg_to_1m_ifvg_is_example_specific(self):
  m=self.data["model_direction_and_timeframes"]["m2_poi_example"]
  self.assertEqual(m["poi_timeframe"],"5m")
  self.assertEqual(m["poi"],"FVG")
  self.assertEqual(m["entry_timeframe"],"1m")
  self.assertEqual(m["entry_reference"],"IFVG sell")
  self.assertTrue(m["unique_fvg_on_path_to_target"])
  self.assertIn("Specific worked example",m["interpretation"])

 def test_source_assets_have_hashes(self):
  kinds={x["kind"] for x in self.data["source_assets"]}
  self.assertIn("Descript automatic transcript",kinds)
  self.assertIn("YouTube Spanish automatic captions",kinds)
  self.assertEqual(len(self.data["source_assets"]),5)
  self.assertTrue(all(len(x["sha256"])==64 for x in self.data["source_assets"]))

 def test_asr_discrepancies_are_preserved(self):
  d=self.data["transcription_discrepancies"]
  self.assertTrue(any(x["descript_asr"]=="IFBG" and x["youtube_caption"]=="IFVG" for x in d))
  self.assertTrue(any("4H" in x["descript_asr"] and "5-minute FVG" in x["youtube_caption_and_4k_visual"] for x in d))

 def test_f01_07_remains_partial_and_not_trade_eligible(self):
  self.assertEqual(self.data["status"],"partial")
  s=self.data["summary"]
  self.assertEqual(s["manual_adjudications_created"],0)
  self.assertEqual(s["trade_signals"],0)
  self.assertEqual(s["backtest_trades"],0)
  self.assertEqual(s["live_orders"],0)

 def test_report_written_and_contains_correction(self):
  self.assertTrue(REPORT.exists())
  self.assertTrue(DOC.exists())
  d=json.loads(REPORT.read_text(encoding="utf-8"))
  self.assertTrue(d["scenario_precedence"]["same_day_cooccurrence_supported"])
  md=norm(DOC.read_text(encoding="utf-8"))
  self.assertIn("no significa que solo pueda aparecer un modelo",md)
  self.assertIn("13 20 13 27",md)
  self.assertIn("18 30 18 45",md)

if __name__=="__main__": unittest.main()
