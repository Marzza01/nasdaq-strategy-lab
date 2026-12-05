import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VTT = ROOT / "reports" / "_source_caption_temp" / "SuJNZM2pzmI.es.vtt"
AUDIT = ROOT / "reports" / "fede_extended_bootcamp_caption_audit_2026-12-03.json"
ANSWERS = ROOT / "reports" / "methodology_source_review_partial_answers_2026-12-03.json"
REPORT = ROOT / "FEDE_DAY09_STRUCTURE_BREAK_PRIMARY_CROSSCHECK_2026-12-05.md"
STRUCTURE = ROOT / "FEDE_STRUCTURE_EXTERNAL_INTERNAL_PRIMARY_REVIEW_2026-12-04.md"
CAUSAL = ROOT / "FEDE_CAUSAL_SWING_BREAK_AUDIT_2026-12-04.md"


class FedeDay9StructureBreakCrosscheckTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.audit = json.loads(AUDIT.read_text(encoding="utf-8"))
        cls.answers = json.loads(ANSWERS.read_text(encoding="utf-8"))
        cls.vtt = VTT.read_text(encoding="utf-8")
        cls.report = REPORT.read_text(encoding="utf-8")
        cls.structure = STRUCTURE.read_text(encoding="utf-8")
        cls.causal = CAUSAL.read_text(encoding="utf-8")

    def test_primary_caption_source_identity_and_hash(self):
        src = next(x for x in self.audit["sources"] if x["lesson_day"] == 9)
        self.assertEqual(src["title"], "Quiebre de Estructuras")
        self.assertEqual(src["video_id"], "SuJNZM2pzmI")
        self.assertEqual(hashlib.sha256(VTT.read_bytes()).hexdigest(), src["sha256"])
        for marker in ["00:03:47", "00:14:33", "00:16:34", "00:17:41"]:
            self.assertIn(marker, self.vtt)

    def test_bos_mss_and_close_displacement_are_preserved(self):
        self.assertIn("break of continuity/continuation of the existing trend", self.report)
        self.assertIn("CHoCH/MSS", self.report)
        self.assertIn("close completely above or below the relevant high/low", self.report)
        self.assertIn("displacement", self.report)
        self.assertIn("false structure break/liquidity generation or take", self.report)

    def test_causal_swing_and_internal_range_are_preserved(self):
        self.assertIn("last low caused the higher high", self.report)
        self.assertIn("high that caused the lower low", self.report)
        self.assertIn("movement between the higher low and the higher high is classified as internal structure", self.report)

    def test_narrow_internal_exception_is_not_generalized(self):
        self.assertIn("lower probability", self.report)
        self.assertIn("not something he recommends trading", self.report)
        self.assertIn("a definitive-2026 Model 3 rule", self.report)

    def test_f01_answers_remain_partial_and_manual(self):
        a1 = next(x for x in self.answers["answers"] if x["id"] == "F01-01")
        a4 = next(x for x in self.answers["answers"] if x["id"] == "F01-04")
        for answer in [a1, a4]:
            self.assertEqual(answer["review_status"], "partial")
            self.assertFalse(answer["original_audio_verified"])
            self.assertFalse(answer["source_matched_replay_verified"])
            self.assertFalse(answer["eligible_for_trade_signal"])
            self.assertEqual(answer["day9_historical_crosscheck"]["video_id"], "SuJNZM2pzmI")
        self.assertIn("universal Daily/4H/1H swing selector", a1["provisional_answer"])
        self.assertIn("not a universal 2026 rule", a4["provisional_answer"])

    def test_existing_structure_and_causal_audits_keep_the_version_boundary(self):
        self.assertIn("Additional historical structure-break cross-check - Bootcamp Day 9", self.structure)
        self.assertIn("Additional historical structure-break cross-check - Day 9", self.causal)


if __name__ == "__main__":
    unittest.main()
