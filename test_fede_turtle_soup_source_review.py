from pathlib import Path
import hashlib
import json
import unittest

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "Fede" / "Source_Library" / "IFVG_Playlist_2024"
DOCS = ROOT / "Fede" / "Research_Package_v14" / "Docs Modelo de Fede"
VIDEO_ID = "wlsa-_ef7vI"
REVIEW_NAME = "FEDE_TURTLE_SOUP_STRATEGY_PRIMARY_REVIEW_2026-12-08.md"


class FedeTurtleSoupSourceReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads((SRC / "manifest.json").read_text(encoding="utf-8"))
        cls.video = next(v for v in cls.manifest["videos"] if v["video_id"] == VIDEO_ID)
        cls.vtt_path = next(SRC.glob(VIDEO_ID + ".*.vtt"))
        cls.vtt_bytes = cls.vtt_path.read_bytes()
        cls.review = (DOCS / REVIEW_NAME).read_text(encoding="utf-8")
        cls.inventory = (DOCS / "Fede_IFVG_27_Video_Playlist_Source_Inventory_v1_2026-12-08.md").read_text(encoding="utf-8")
        cls.coverage = (DOCS / "Fede_Source_Coverage_Matrix_v31_2026-12-08.md").read_text(encoding="utf-8")
        cls.methodology = (DOCS / "Fede_Methodology_Status_Matrix_v35_2026-12-08.md").read_text(encoding="utf-8")

    def test_primary_caption_track_hash_and_cue_count(self):
        self.assertEqual(self.video["caption_track"], "es-orig")
        self.assertEqual(len(self.vtt_bytes), self.video["bytes"])
        self.assertEqual(hashlib.sha256(self.vtt_bytes).hexdigest(), self.video["sha256"])
        cue_count = sum(1 for line in self.vtt_bytes.decode("utf-8-sig").splitlines() if "-->" in line)
        self.assertEqual(cue_count, 1169)
        self.assertEqual(self.video["cue_count"], cue_count)

    def test_review_has_source_identity_and_asr_limit(self):
        self.assertIn("ASR_CONTENT_REVIEWED", self.review)
        self.assertIn(VIDEO_ID, self.review)
        self.assertIn("original audio and chart frames were not independently adjudicated", self.review)
        self.assertIn("00:12:04", self.review)
        self.assertIn("00:12:54", self.review)

    def test_turtle_soup_is_distinct_from_ifvg_and_not_any_poi_sweep(self):
        self.assertIn("distinct liquidity-reversal model", self.review)
        self.assertIn("not automatically Turtle Soup", self.review)
        self.assertIn("not an IFVG invalidation rule", self.review)
        self.assertIn("Turtle Soup wick-sweep description", self.review)

    def test_review_captures_external_internal_liquidity_and_confluences(self):
        for phrase in [
            "External + internal liquidity",
            "Sweep versus displacement",
            "SMT",
            "structure break",
            "protected swing",
            "Asia and London",
        ]:
            self.assertIn(phrase, self.review)

    def test_inventory_and_matrices_are_current_and_2026_gate_stays_blocked(self):
        self.assertIn("| ASR content review | 22 |", self.inventory)
        self.assertIn("| Captions available; content review pending | 0 |", self.inventory)
        self.assertIn(
            "| 18 | wlsa-_ef7vI | ICT Turtle Soup Strategy in Spanish | 19:03 | 1169 | ASR_REVIEWED | " + REVIEW_NAME + " |",
            self.inventory,
        )
        for doc in (self.coverage, self.methodology):
            self.assertIn("unresolved_body_vs_wick", doc)
        self.assertIn("IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026=False", self.methodology)
        self.assertIn("B-2026 backtest remains blocked", self.methodology)


if __name__ == "__main__":
    unittest.main()
