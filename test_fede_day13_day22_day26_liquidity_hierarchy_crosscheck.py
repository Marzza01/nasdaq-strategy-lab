import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
AUDIT = ROOT / "reports" / "fede_extended_bootcamp_caption_audit_2026-12-03.json"
ANSWERS = ROOT / "reports" / "methodology_source_review_partial_answers_2026-12-03.json"
REPORT = ROOT / "FEDE_DAY13_DAY22_DAY26_LIQUIDITY_HIERARCHY_CROSSCHECK_2026-12-05.md"
STRUCTURE = ROOT / "FEDE_STRUCTURE_EXTERNAL_INTERNAL_PRIMARY_REVIEW_2026-12-04.md"
CAUSAL = ROOT / "FEDE_CAUSAL_SWING_BREAK_AUDIT_2026-12-04.md"
DAY32 = ROOT / "FEDE_DAY32_INTERNAL_EXTERNAL_VISUAL_CROSSCHECK_2026-12-05.md"


class FedeLiquidityHierarchyCrosscheckTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.audit = json.loads(AUDIT.read_text(encoding="utf-8"))
        cls.answers = json.loads(ANSWERS.read_text(encoding="utf-8"))
        cls.report = REPORT.read_text(encoding="utf-8")
        cls.structure = STRUCTURE.read_text(encoding="utf-8")
        cls.causal = CAUSAL.read_text(encoding="utf-8")
        cls.day32 = DAY32.read_text(encoding="utf-8")

    def test_source_ids_cue_counts_and_hashes(self):
        expected = {13:("Tomas de Liquidez","66XrQphkgbE",1338),22:("Daily Bias","pF3-VLd0Tgg",2292),26:("SMT","l568b_-taTY",1152)}
        for day,(title,video_id,cues) in expected.items():
            src = next(x for x in self.audit["sources"] if x["lesson_day"] == day)
            self.assertEqual((src["title"],src["video_id"],src["cue_count"]),(title,video_id,cues))
            vtt = ROOT / "reports" / "_source_caption_temp" / f"{video_id}.es.vtt"
            self.assertEqual(hashlib.sha256(vtt.read_bytes()).hexdigest(),src["sha256"])

    def test_day13_causal_range_and_swing_side_liquidity(self):
        self.assertIn("which high caused the relevant low", self.report)
        self.assertIn("everything inside is internal liquidity", self.report)
        self.assertIn("above swing highs and below swing lows", self.report)

    def test_day22_daily_internal_external_definition_and_mtf_example(self):
        self.assertIn("Daily FVGs internal liquidity", self.report)
        self.assertIn("highs and lows of the Daily timeframe external liquidity", self.report)
        self.assertIn("1H structure break, a 4H structure break", self.report)
        self.assertIn("objective toward internal liquidity", self.report)

    def test_day26_timeframe_relevance_not_numeric_weight(self):
        self.assertIn("3-minute swing low may not deserve as much weight", self.report)
        self.assertIn("previous-day low", self.report)
        self.assertIn("does not define exact numeric weights", self.report)

    def test_f01_01_02_03_06_remain_partial_and_manual(self):
        for case in ["F01-01","F01-02","F01-03","F01-06"]:
            answer = next(x for x in self.answers["answers"] if x["id"] == case)
            self.assertEqual(answer["review_status"],"partial")
            self.assertFalse(answer["original_audio_verified"])
            self.assertFalse(answer["source_matched_replay_verified"])
            self.assertFalse(answer["eligible_for_trade_signal"])
            self.assertEqual(len(answer["day13_day22_day26_crosscheck"]["sources"]),3)

    def test_day32_mnq_mes_visual_scope_is_not_overridden(self):
        self.assertIn("MES panel remains visible as a Daily comparison chart", self.day32)
        self.assertIn("not as proof that both instruments share the same internal range", self.day32)
        self.assertIn("does not add a matching MES FVG boundary", self.day32)

    def test_source_reviews_keep_2025_version_boundary(self):
        self.assertIn("Additional liquidity-hierarchy cross-check - Days 13, 22 and 26", self.structure)
        self.assertIn("Additional causal-liquidity cross-check - Day 13", self.causal)
        self.assertIn("2025 source", self.report)
        self.assertIn("not human-verified", self.report)


if __name__ == "__main__":
    unittest.main()
