from pathlib import Path
import hashlib
import json
import unittest

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "Fede" / "Source_Library" / "IFVG_Playlist_2024"
DOCS = ROOT / "Fede" / "Research_Package_v14" / "Docs Modelo de Fede"
VIDEO_ID = "KNJv6YVXxOI"
REVIEW_NAME = "FEDE_FOREX_SMC_ICT_STRATEGY_2024_PRIMARY_REVIEW_2026-12-08.md"
TERM_JSON = ROOT / "reports" / "fede_vpr_bpr_terminology_review_2026-12-04.json"


class FedeForexSMCICTStrategyReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads((SRC / "manifest.json").read_text(encoding="utf-8"))
        cls.video = next(v for v in cls.manifest["videos"] if v["video_id"] == VIDEO_ID)
        cls.vtt_path = next(SRC.glob(VIDEO_ID + ".*.vtt"))
        cls.vtt_bytes = cls.vtt_path.read_bytes()
        cls.review = (DOCS / REVIEW_NAME).read_text(encoding="utf-8")
        cls.inventory = (DOCS / "Fede_IFVG_27_Video_Playlist_Source_Inventory_v1_2026-12-08.md").read_text(encoding="utf-8")
        cls.coverage = (DOCS / "Fede_Source_Coverage_Matrix_v38_2026-12-08.md").read_text(encoding="utf-8")
        cls.methodology = (DOCS / "Fede_Methodology_Status_Matrix_v42_2026-12-08.md").read_text(encoding="utf-8")
        cls.term_json = json.loads(TERM_JSON.read_text(encoding="utf-8"))

    def test_primary_caption_track_hash_and_cue_count(self):
        self.assertEqual(self.video["caption_track"], "es-orig")
        self.assertEqual(len(self.vtt_bytes), self.video["bytes"])
        self.assertEqual(hashlib.sha256(self.vtt_bytes).hexdigest(), self.video["sha256"])
        cues = sum(1 for line in self.vtt_bytes.decode("utf-8-sig").splitlines() if "-->" in line)
        self.assertEqual(cues, 913)
        self.assertEqual(self.video["cue_count"], cues)

    def test_review_captures_daily_bias_inducement_and_entry_variants(self):
        for phrase in [
            "Daily Bias / external liquidity",
            "Inducement",
            "Limit at the OB",
            "MSS then retracement",
            "IFVG confirmation",
            "Better potential R:R, but greater risk",
        ]:
            self.assertIn(phrase, self.review)

    def test_ping_pong_and_unicorn_are_separate_concepts(self):
        self.assertIn("Ping Pong Zone", self.review)
        self.assertIn("Breaker Block + FVG confluence/target area", self.review)
        self.assertIn("not a fully specified detector", self.review)

    def test_vpr_is_mentioned_but_not_defined(self):
        row = next(x for x in self.term_json["vpr_occurrences"] if x["video_id"] == VIDEO_ID)
        self.assertEqual(row["review_status"], "ASR_CONTENT_REVIEWED")
        self.assertIn("not expanded", row["boundary"])
        self.assertIn("BPR is not defined", row["boundary"])

    def test_inventory_and_2026_gate_are_current(self):
        self.assertIn("| ASR content review | 26 |", self.inventory)
        self.assertIn("| Cross-source terminology only | 1 |", self.inventory)
        self.assertIn("| Partial visual/ASR review | 0 |", self.inventory)
        self.assertIn("| Captions available; content review pending | 0 |", self.inventory)
        self.assertIn(
            "| 16 | KNJv6YVXxOI | The Best Forex Strategy 2024 - SMC x ICT | 13:50 | 913 | ASR_REVIEWED | " + REVIEW_NAME + " |",
            self.inventory,
        )
        for doc in (self.coverage, self.methodology):
            self.assertIn("unresolved_body_vs_wick", doc)
        self.assertIn("IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026=False", self.methodology)
        self.assertIn("B-2026 backtest remains blocked", self.methodology)


if __name__ == "__main__":
    unittest.main()
