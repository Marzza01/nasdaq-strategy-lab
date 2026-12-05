import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DAY26 = ROOT / "reports" / "_source_caption_temp" / "l568b_-taTY.es.vtt"
CHECKLIST = ROOT / "reports" / "_source_caption_temp" / "1lyqcNHUeo8.es-orig.vtt"
ANSWERS = ROOT / "reports" / "methodology_source_review_partial_answers_2026-12-03.json"
REPORT = ROOT / "FEDE_PROTECTED_SWING_F01_CROSSCHECK_2026-12-05.md"
STRUCTURE = ROOT / "FEDE_STRUCTURE_EXTERNAL_INTERNAL_PRIMARY_REVIEW_2026-12-04.md"


class FedeProtectedSwingF01CrosscheckTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.answers = json.loads(ANSWERS.read_text(encoding="utf-8"))
        cls.report = REPORT.read_text(encoding="utf-8")
        cls.structure = STRUCTURE.read_text(encoding="utf-8")

    def test_primary_caption_hashes_match(self):
        self.assertEqual(hashlib.sha256(DAY26.read_bytes()).hexdigest(),
                         "0d1b233d56cb7f032dd11e59176f2f4f28d9ca9fec425649129f576814e545cb")
        self.assertEqual(hashlib.sha256(CHECKLIST.read_bytes()).hexdigest(),
                         "0fcf02f451be7cd2355daedc99e997bd0c51dcad73082025cfeedb9ecab2dee9")

    def test_day26_protected_high_is_contextual_not_universal(self):
        self.assertIn("SMT is in favor of the higher-timeframe trend", self.report)
        self.assertIn("A downside structure break occurs", self.report)
        self.assertIn("medium timeframe", self.report)
        self.assertIn("does not establish a general protected-high invalidation or expiry rule", self.report)

    def test_checklist_protected_low_positive_and_negative_examples(self):
        self.assertIn("sweeps a low", self.report)
        self.assertIn("reacts from a 5m FVG", self.report)
        self.assertIn("lower-timeframe IFVG", self.report)
        self.assertIn("there was no prior liquidity take", self.report)

    def test_smt_expiry_is_not_protected_swing_expiry(self):
        self.assertIn("intended movement/objective being sought is reached", self.report)
        self.assertIn("does not resolve the invalidation or expiry of the Protected High/Protected Low swing itself", self.report)

    def test_no_symmetry_is_inferred(self):
        self.assertIn("not proven to be the symmetric inverse", self.report)
        self.assertIn("Do not reverse one to manufacture the other", self.report)

    def test_formal_answers_remain_partial_and_not_signal_eligible(self):
        for cid in ["F01-01","F01-02","F01-04"]:
            a = next(x for x in self.answers["answers"] if x["id"] == cid)
            self.assertEqual(a["review_status"], "partial")
            self.assertFalse(a["original_audio_verified"])
            self.assertFalse(a["source_matched_replay_verified"])
            self.assertFalse(a["eligible_for_trade_signal"])
            self.assertEqual(len(a["protected_swing_crosscheck"]["sources"]), 2)

    def test_structure_review_keeps_selector_and_lifecycle_open(self):
        self.assertIn("Protected-swing qualification is separate from external-swing selection", self.structure)
        self.assertIn("do not define a universal Daily/4H/1H external-swing selector", self.report)
        self.assertIn("protected-swing expiry", self.report)


if __name__ == "__main__":
    unittest.main()
