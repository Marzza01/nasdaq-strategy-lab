import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
M2 = ROOT / "reports" / "fede_definitive_2026_model2_poi_visual_evidence_2026-12-05" / "manifest.json"
M3 = ROOT / "reports" / "fede_definitive_2026_model3_context_sequence_2026-12-05" / "manifest.json"
ANSWERS = ROOT / "reports" / "methodology_source_review_partial_answers_2026-12-03.json"
QUESTIONS = ROOT / "reports" / "methodology_source_review_questions_2026-12-03.json"
TRACKER = ROOT / "reports" / "methodology_task_tracker_2026-12-03.json"
REPORT = ROOT / "FEDE_F01_07_HTF_POI_SOURCE_REVIEW_2026-12-05.md"
MODEL3_REPORT = ROOT / "FEDE_DEFINITIVE_2026_MODEL3_PRIMARY_VISUAL_REVIEW_2026-12-05.md"


class FedeF01_07HtfPoiVisualCrosscheckTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m2 = json.loads(M2.read_text(encoding="utf-8"))
        cls.m3 = json.loads(M3.read_text(encoding="utf-8"))
        cls.answers = json.loads(ANSWERS.read_text(encoding="utf-8"))
        cls.questions = json.loads(QUESTIONS.read_text(encoding="utf-8"))
        cls.tracker = json.loads(TRACKER.read_text(encoding="utf-8"))
        cls.report = REPORT.read_text(encoding="utf-8")
        cls.model3_report = MODEL3_REPORT.read_text(encoding="utf-8")

    def _assert_manifest_hashes(self, manifest_path, manifest):
        self.assertEqual(manifest["frame_count"], len(manifest["frames"]))
        base = manifest_path.parent
        for frame in manifest["frames"]:
            path = base / frame["file"]
            self.assertTrue(path.is_file(), frame["file"])
            payload = path.read_bytes()
            self.assertEqual(len(payload), frame["bytes"], frame["file"])
            self.assertEqual(hashlib.sha256(payload).hexdigest(), frame["sha256"], frame["file"])
            self.assertEqual((frame["width"], frame["height"]), (3840, 2160))

    def test_model2_4k_manifest_and_frame_hashes(self):
        self.assertEqual(self.m2["source"]["video_id"], "IzV6U0RjU7k")
        self.assertEqual(self.m2["frame_count"], 11)
        self._assert_manifest_hashes(M2, self.m2)
        timestamps = {x["timestamp"] for x in self.m2["frames"]}
        for ts in ["17:24", "17:27", "17:30", "17:33", "17:36", "17:42", "18:11"]:
            self.assertIn(ts, timestamps)

    def test_model3_4k_manifest_and_frame_hashes(self):
        self.assertEqual(self.m3["source"]["video_id"], "IzV6U0RjU7k")
        self.assertEqual(self.m3["frame_count"], 9)
        self._assert_manifest_hashes(M3, self.m3)
        timestamps = {x["timestamp"] for x in self.m3["frames"]}
        for ts in ["15:20", "15:25", "15:28", "16:02", "16:21"]:
            self.assertIn(ts, timestamps)

    def test_m3_20_august_long_is_not_conflated_with_19_august_short(self):
        self.assertIn("20-Aug-2026", self.report)
        self.assertIn("a long position tool", self.report)
        self.assertIn("target: 35 points", self.report)
        self.assertIn("58.25", self.report)
        self.assertIn("41.50", self.report)
        self.assertIn("closed P&L displayed: +35 points", self.report)
        self.assertIn("0.60", self.report)
        self.assertIn("0.84", self.report)
        self.assertIn("15:31", self.report)
        self.assertIn("19-Aug-2026", self.report)
        self.assertIn("not the same", self.report)
        self.assertIn("one counter-directional example", self.report)

    def test_model2_5m_fvg_poi_precedes_1m_ifvg_sell(self):
        self.assertIn("5m FVG POI", self.report)
        self.assertIn("1m IFVG sell reference", self.report)
        self.assertIn("one unique FVG", self.report)

    def test_htf_context_is_supported_but_not_a_deterministic_formula(self):
        self.assertIn("1H, 4H and 15m", self.report)
        self.assertIn("manual context gate", self.report)
        self.assertIn("They do not provide a matching 1H/4H chart replay", self.report)
        self.assertIn("does not give", self.report)

    def test_f01_07_remains_partial_and_not_signal_eligible(self):
        answer = next(x for x in self.answers["answers"] if x["id"] == "F01-07")
        self.assertEqual(answer["review_status"], "partial")
        self.assertFalse(answer["audio_human_verified"])
        self.assertFalse(answer["source_matched_replay_verified"])
        self.assertIsNone(answer["exact_reference_levels"])
        self.assertFalse(answer["eligible_for_trade_signal"])
        self.assertEqual(answer["model3_visual_adjudication"]["direction"], "long")
        self.assertEqual(answer["separate_1531_short_visual_adjudication"]["date"], "2026-08-19")
        self.assertEqual(answer["model2_visual_adjudication"]["poi_timeframe"], "5m")
        self.assertEqual(answer["model2_visual_adjudication"]["entry_timeframe"], "1m")
        question = next(x for x in self.questions["cases"] if x["id"] == "F01-07")
        self.assertEqual(question["review_status"], "partial")
        self.assertIn("model2_poi_visual_evidence", question["source_frame_reference"])

    def test_f01_remains_active_and_f02_pending(self):
        f01 = next(x for x in self.tracker["tasks"] if x["id"] == "F01")
        f02 = next(x for x in self.tracker["tasks"] if x["id"] == "F02")
        self.assertEqual(f01["status"], "in_progress")
        self.assertEqual(f02["status"], "pending")

    def test_model3_report_contains_the_superseding_adjudication(self):
        self.assertIn("20-Aug-2026", self.model3_report)
        self.assertIn("different 1m chart dated 19-Aug-2026", self.model3_report)
        self.assertIn("one 20-Aug example shows a counter-directional long retracement", self.model3_report)


if __name__ == "__main__":
    unittest.main()
