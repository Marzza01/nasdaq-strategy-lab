import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VTT = ROOT / "reports" / "_source_caption_temp" / "gDNUxyVEpdY.es.vtt"
AUDIT = ROOT / "reports" / "fede_extended_bootcamp_caption_audit_2026-12-03.json"
ANSWER = ROOT / "reports" / "methodology_source_review_partial_answers_2026-12-03.json"
REPORT = ROOT / "FEDE_DAY08_TREND_STRUCTURE_PRIMARY_CROSSCHECK_2026-12-05.md"
STRUCTURE = ROOT / "FEDE_STRUCTURE_EXTERNAL_INTERNAL_PRIMARY_REVIEW_2026-12-04.md"
CAUSAL = ROOT / "FEDE_CAUSAL_SWING_BREAK_AUDIT_2026-12-04.md"


class FedeDay8TrendStructureCrosscheckTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.audit = json.loads(AUDIT.read_text(encoding="utf-8"))
        cls.answers = json.loads(ANSWER.read_text(encoding="utf-8"))
        cls.vtt = VTT.read_text(encoding="utf-8")
        cls.report = REPORT.read_text(encoding="utf-8")
        cls.structure = STRUCTURE.read_text(encoding="utf-8")
        cls.causal = CAUSAL.read_text(encoding="utf-8")

    def test_primary_caption_source_identity_and_hash(self):
        src = next(x for x in self.audit["sources"] if x["lesson_day"] == 8)
        self.assertEqual(src["title"], "Reconocimiento de Tendencias")
        self.assertEqual(src["video_id"], "gDNUxyVEpdY")
        self.assertEqual(hashlib.sha256(VTT.read_bytes()).hexdigest(), src["sha256"])
        self.assertIn("00:02:34", self.vtt)
        self.assertIn("00:04:17", self.vtt)
        self.assertIn("00:09:14", self.vtt)

    def test_day8_source_scope_is_historical_and_not_human_verified(self):
        self.assertIn("This is 2025 Bootcamp material", self.report)
        self.assertIn("not human-verbatim verified", self.report)
        self.assertIn("not enough to infer that every 2026 BOS/CHoCH", self.report)

    def test_day8_trend_and_break_observations_are_preserved(self):
        self.assertIn("higher highs and higher lows", self.report)
        self.assertIn("does not close below", self.report)
        self.assertIn("false break/liquidity take", self.report)
        self.assertIn("movement on a lower timeframe may be a retracement", self.report)

    def test_f01_04_partial_answer_includes_day8_without_closing_gate(self):
        answer = next(x for x in self.answers["answers"] if x["id"] == "F01-04")
        self.assertEqual(answer["review_status"], "partial")
        self.assertFalse(answer["original_audio_verified"])
        self.assertFalse(answer["source_matched_replay_verified"])
        self.assertFalse(answer["eligible_for_trade_signal"])
        self.assertEqual(answer["day8_historical_crosscheck"]["video_id"], "gDNUxyVEpdY")
        self.assertIn("definitive-2026 close-vs-wick qualification", answer["provisional_answer"])

    def test_existing_structure_and_causal_audits_keep_the_version_boundary(self):
        self.assertIn("Additional historical trend-continuity cross-check - Bootcamp Day 8", self.structure)
        self.assertIn("Additional historical source cross-check - Day 8", self.causal)
        self.assertIn("No structure labels, trade signals", self.causal)


if __name__ == "__main__":
    unittest.main()
