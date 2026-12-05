import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DAY22_MANIFEST = ROOT / "reports" / "fede_day22_primary_visual_evidence_2026-12-04" / "manifest.json"
DEF2026_MANIFEST = ROOT / "reports" / "fede_definitive_2026_primary_visual_evidence_2026-12-05" / "manifest.json"
ANSWERS = ROOT / "reports" / "methodology_source_review_partial_answers_2026-12-03.json"
QUESTIONS = ROOT / "reports" / "methodology_source_review_questions_2026-12-03.json"
REPORT = ROOT / "FEDE_F01_03_F01_07_POI_REACTION_TIMEFRAME_CROSSCHECK_2026-12-05.md"


class FedePOIReactionTimeframeCrosscheckTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.day22 = json.loads(DAY22_MANIFEST.read_text(encoding="utf-8"))
        cls.def2026 = json.loads(DEF2026_MANIFEST.read_text(encoding="utf-8"))
        cls.answers = json.loads(ANSWERS.read_text(encoding="utf-8"))
        cls.questions = json.loads(QUESTIONS.read_text(encoding="utf-8"))
        cls.report = REPORT.read_text(encoding="utf-8")

    def answer(self, key):
        return next(x for x in self.answers["answers"] if x["id"] == key)

    def question(self, key):
        return next(x for x in self.questions["cases"] if x["id"] == key)

    def test_day22_original_frame_timeframes_are_corrected(self):
        frames = {x["timestamp"]: x for x in self.day22["frame_extraction"]["frames"]}
        self.assertIn("1H chart", frames["17:22"]["description"])
        self.assertIn("4H chart", frames["17:42"]["description"])
        self.assertIn("15m chart", frames["20:00"]["description"])
        self.assertNotIn("4H chart", frames["17:22"]["description"])
        self.assertNotIn("1H chart", frames["17:42"]["description"])
        self.assertNotIn("1m chart", frames["20:00"]["description"])

    def test_day22_visual_correction_is_auditable_and_hashes_match(self):
        review = self.day22["visual_adjudication"]
        self.assertEqual(review["review_date"], "2026-12-05")
        frames = {x["timestamp"]: x for x in self.day22["frame_extraction"]["frames"]}
        for ts in ["17:22", "17:42", "20:00"]:
            entry = next(x for x in review["frame_timeframe_corrections"] if x["timestamp"] == ts)
            path = ROOT / "reports" / "fede_day22_primary_visual_evidence_2026-12-04" / entry["file"]
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), entry["sha256"])
            self.assertEqual(frames[ts]["description"], entry["verified_description"])

    def test_f01_03_primary_source_matches_formal_question(self):
        self.assertIn("pF3-VLd0Tgg", self.answer("F01-03")["source_url"])
        self.assertIn("pF3-VLd0Tgg", self.question("F01-03")["url"])
        self.assertEqual(self.question("F01-03")["start_seconds"], 1140)
        self.assertEqual(self.question("F01-03")["end_seconds"], 1500)
        self.assertEqual(self.answer("F01-03")["visual_timeframe_crosscheck"]["formal_question_window"], "19:00-25:00; unchanged")

    def test_f01_03_preserves_supplementary_day22_context(self):
        spans = self.question("F01-03")["supplementary_source_spans"]
        self.assertTrue(any(x["start"] == "17:20" and x["end"] == "17:53" for x in spans))
        self.assertIn("| 17:22 | 1H |", self.report)
        self.assertIn("| 17:42 | 4H |", self.report)
        self.assertIn("Daily internal liquidity", self.report)
        self.assertIn("FVG invalidation", self.report)

    def test_definitive_2026_m3_visual_sequence_is_source_indexed(self):
        frames = {x["timestamp"]: x for x in self.def2026["frame_extraction"]["frames"]}
        expected = {"14:04":"1m","14:12":"5m","14:32":"5m","14:48":"1m","15:01":"30s","15:11":"1m"}
        cross = self.answer("F01-07")["visual_timeframe_crosscheck"]["model3_chart_sequence"]
        self.assertEqual({x["timestamp"]:x["timeframe"] for x in cross}, expected)
        for ts in expected:
            self.assertEqual(frames[ts]["width"], 3840)
            self.assertEqual(frames[ts]["height"], 2160)
            path = ROOT / "reports" / "fede_definitive_2026_primary_visual_evidence_2026-12-05" / frames[ts]["file"]
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), frames[ts]["sha256"])

    def test_both_f01_answers_remain_partial_and_not_signal_eligible(self):
        for key in ["F01-03","F01-07"]:
            a = self.answer(key)
            self.assertEqual(a["review_status"], "partial")
            self.assertFalse(a["original_audio_verified"])
            self.assertFalse(a["source_matched_replay_verified"])
            self.assertFalse(a["eligible_for_trade_signal"])

    def test_report_does_not_infer_universal_poi_ranking_or_htf_formula(self):
        self.assertIn("does not give a numeric weighting or conflict-precedence formula", self.report)
        self.assertIn("no universal FVG/OB/Breaker ranking is established", self.report)
        self.assertIn("No trade signal", self.report)


if __name__ == "__main__":
    unittest.main()
