from pathlib import Path
import hashlib
import json
import unittest

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "Fede" / "Source_Library" / "IFVG_Playlist_2024"
DOCS = ROOT / "Fede" / "Research_Package_v14" / "Docs Modelo de Fede"
VIDEO_ID = "hZuUgysaoUw"
REVIEW_NAME = "FEDE_FUNDING_ACCOUNTS_AND_TRADE_COPYING_PRIMARY_REVIEW_2026-12-08.md"


class FedeFundingAccountsSourceReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads((SRC / "manifest.json").read_text(encoding="utf-8"))
        cls.video = next(v for v in cls.manifest["videos"] if v["video_id"] == VIDEO_ID)
        cls.vtt_path = next(SRC.glob(VIDEO_ID + ".*.vtt"))
        cls.vtt_bytes = cls.vtt_path.read_bytes()
        cls.review = (DOCS / REVIEW_NAME).read_text(encoding="utf-8")
        cls.inventory = (DOCS / "Fede_IFVG_27_Video_Playlist_Source_Inventory_v1_2026-12-08.md").read_text(encoding="utf-8")
        cls.coverage = (DOCS / "Fede_Source_Coverage_Matrix_v34_2026-12-08.md").read_text(encoding="utf-8")
        cls.methodology = (DOCS / "Fede_Methodology_Status_Matrix_v38_2026-12-08.md").read_text(encoding="utf-8")

    def test_primary_caption_track_hash_and_cue_count(self):
        self.assertEqual(self.video["caption_track"], "es-orig")
        self.assertEqual(len(self.vtt_bytes), self.video["bytes"])
        self.assertEqual(hashlib.sha256(self.vtt_bytes).hexdigest(), self.video["sha256"])
        cues = sum(1 for line in self.vtt_bytes.decode("utf-8-sig").splitlines() if "-->" in line)
        self.assertEqual(cues, 745)
        self.assertEqual(self.video["cue_count"], cues)

    def test_review_has_source_identity_and_asr_limit(self):
        self.assertIn("ASR_CONTENT_REVIEWED", self.review)
        self.assertIn(VIDEO_ID, self.review)
        self.assertIn("original audio and account statements were not independently verified", self.review)
        self.assertIn("00:04:47", self.review)
        self.assertIn("00:10:56", self.review)

    def test_funding_and_copier_are_not_misclassified_as_entry_methodology(self):
        self.assertIn("not a new entry methodology", self.review)
        self.assertIn("Apex Copier", self.review)
        self.assertIn("NinjaTrader", self.review)
        self.assertIn("one trade is copied to the other accounts", self.review)
        self.assertIn("not cash owned or withdrawable", self.review)

    def test_risk_and_trailing_drawdown_caveats_are_recorded(self):
        for phrase in [
            "0.5% risk per trade",
            "5% trailing drawdown",
            "ten consecutive losing trades",
            "not a reliable universal survival calculation",
        ]:
            self.assertIn(phrase, self.review)

    def test_inventory_and_matrices_are_current_and_2026_gate_stays_blocked(self):
        self.assertIn("| ASR content review | 24 |", self.inventory)
        self.assertIn("| Captions available; content review pending | 0 |", self.inventory)
        self.assertIn(
            "| 22 | hZuUgysaoUw | How I Got $750,000 in Funding in 14 Days (Step-by-Step Guide) | 13:01 | 745 | ASR_REVIEWED | " + REVIEW_NAME + " |",
            self.inventory,
        )
        for doc in (self.coverage, self.methodology):
            self.assertIn("unresolved_body_vs_wick", doc)
        self.assertIn("IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026=False", self.methodology)
        self.assertIn("B-2026 backtest remains blocked", self.methodology)


if __name__ == "__main__":
    unittest.main()
