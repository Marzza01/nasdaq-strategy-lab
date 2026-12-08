import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parent
REPORT = ROOT / "reports" / "fede_2024_ifvg_strategy_primary_review_2026-12-04.json"
DOC = ROOT / "FEDE_2024_IFVG_STRATEGY_PRIMARY_REVIEW_2026-12-04.md"


class Fede2024IfvgStrategyPrimaryReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(REPORT.read_text(encoding="utf-8"))
        cls.doc = DOC.read_text(encoding="utf-8")

    def test_source_identity_and_caption_provenance(self):
        source = self.data["source"]
        self.assertEqual(source["video_id"], "rg6Pk9doyAU")
        self.assertEqual(source["upload_date"], "2023-12-27")
        self.assertEqual(source["duration_seconds"], 1461)
        self.assertEqual(source["caption_track"], "es-orig")
        self.assertEqual(source["cue_count"], 1287)
        self.assertEqual(
            source["sha256"],
            "4c4e64d89a568092bc5f5085a4b2bb392666a063130b44b4618b16d0ad8e27ed",
        )

    def test_historical_rules_are_version_scoped(self):
        rules = {item["topic"]: item for item in self.data["historical_rules"]}
        self.assertIn("09:30-11:00 ET", rules["Session"]["rule"])
        self.assertIn("Previous Day Candle Close", rules["Daily Bias"]["rule"])
        self.assertIn("body must close through the FVG", rules["IFVG"]["rule"])
        self.assertIn("50%", rules["Entry location"]["rule"])
        self.assertIn("not universal rules", rules["Trade management"]["rule"])
        self.assertIn("historical_version_only", self.data["status"])

    def test_video_does_not_verify_breaker_or_cisd(self):
        absent = set(self.data["not_mentioned"])
        self.assertTrue({"Breaker Block", "CISD", "SMT divergence", "Unicorn Model"} <= absent)
        self.assertIn("third-party, unverified secondary evidence", self.data["version_comparison"]["scribd_course_text"])

    def test_vpr_term_is_recorded_as_unresolved(self):
        item = self.data["unresolved_terms"][0]
        self.assertEqual(item["term"], "VPR")
        self.assertIn("00:16:41", item["timestamps"])
        self.assertIn("Do not equate VPR with BPR", item["meaning"])

    def test_caption_ambiguity_is_preserved(self):
        ambiguity = self.data["caption_ambiguities"][0]
        self.assertEqual(ambiguity["timestamp"], "00:20:07-00:21:00")
        self.assertIn("conflicting", ambiguity["issue"])
        self.assertIn("original audio/chart review", ambiguity["issue"])

    def test_no_trade_generation(self):
        self.assertEqual(self.data["trade_signals"], 0)
        self.assertEqual(self.data["backtest_trades"], 0)
        self.assertEqual(self.data["live_orders"], 0)
        self.assertIn("Historical reference only", self.data["implementation_decision"])

    def test_report_states_audio_and_visual_limitations(self):
        self.assertIn("not the original audio or chart frames", self.doc)
        self.assertIn("Original chart frames were not reviewed", self.doc)
        self.assertIn("Do not merge into the definitive 2026 model", self.doc)


if __name__ == "__main__":
    unittest.main()
