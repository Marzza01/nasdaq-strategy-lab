from pathlib import Path
import hashlib
import json
import unittest

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "Fede" / "Source_Library" / "IFVG_Playlist_2024"
DOCS = ROOT / "Fede" / "Research_Package_v14" / "Docs Modelo de Fede"
VIDEO_ID = "Fn3ag4ZCtv8"
REVIEW_NAME = "FEDE_2022_ICT_MODEL_MODIFICATION_REJECT_BLOCK_PRIMARY_REVIEW_2026-12-08.md"
TERM_JSON = ROOT / "reports" / "fede_vpr_bpr_terminology_review_2026-12-04.json"


class Fede2022ICTRejectBlockReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads((SRC / "manifest.json").read_text(encoding="utf-8"))
        cls.video = next(v for v in cls.manifest["videos"] if v["video_id"] == VIDEO_ID)
        cls.vtt_path = next(SRC.glob(VIDEO_ID + ".*.vtt"))
        cls.vtt_bytes = cls.vtt_path.read_bytes()
        cls.review = (DOCS / REVIEW_NAME).read_text(encoding="utf-8")
        cls.inventory = (DOCS / "Fede_IFVG_27_Video_Playlist_Source_Inventory_v1_2026-12-08.md").read_text(encoding="utf-8")
        cls.coverage = (DOCS / "Fede_Source_Coverage_Matrix_v36_2026-12-08.md").read_text(encoding="utf-8")
        cls.methodology = (DOCS / "Fede_Methodology_Status_Matrix_v40_2026-12-08.md").read_text(encoding="utf-8")
        cls.term_json = json.loads(TERM_JSON.read_text(encoding="utf-8"))

    def test_primary_caption_track_hash_and_cue_count(self):
        self.assertEqual(self.video["caption_track"], "es-orig")
        self.assertEqual(len(self.vtt_bytes), self.video["bytes"])
        self.assertEqual(hashlib.sha256(self.vtt_bytes).hexdigest(), self.video["sha256"])
        cues = sum(1 for line in self.vtt_bytes.decode("utf-8-sig").splitlines() if "-->" in line)
        self.assertEqual(cues, 1361)
        self.assertEqual(self.video["cue_count"], cues)

    def test_review_captures_ict_baseline_and_ifvg_modification(self):
        for phrase in [
            "liquidity sweep",
            "Market Structure Shift",
            "IFVG close confirmation",
            "one clear FVG",
            "candle close beyond the relevant FVG",
        ]:
            self.assertIn(phrase, self.review)

    def test_reject_block_is_order_block_wick_descriptor_not_breaker_vpr_bpr(self):
        self.assertIn("Reject Block is a wick/rejection-oriented description of an Order Block", self.review)
        self.assertIn("Do not map Reject Block to Breaker Block, VPR or BPR", self.review)
        self.assertEqual(self.term_json["related_reject_block"]["review_status"], "ASR_CONTENT_REVIEWED")
        self.assertIn("not interchangeable with Breaker, VPR or BPR", self.term_json["related_reject_block"]["boundary"])

    def test_inventory_and_2026_gate_are_current(self):
        self.assertIn("| ASR content review | 25 |", self.inventory)
        self.assertIn("| Cross-source terminology only | 2 |", self.inventory)
        self.assertIn("| Partial visual/ASR review | 0 |", self.inventory)
        self.assertIn("| Captions available; content review pending | 0 |", self.inventory)
        self.assertIn(
            "| 4 | Fn3ag4ZCtv8 | This is WHY the 2022 ICT model always fails you! (How to Do It Better) | 25:47 | 1361 | ASR_REVIEWED | " + REVIEW_NAME + " |",
            self.inventory,
        )
        for doc in (self.coverage, self.methodology):
            self.assertIn("unresolved_body_vs_wick", doc)
        self.assertIn("IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026=False", self.methodology)
        self.assertIn("B-2026 backtest remains blocked", self.methodology)


if __name__ == "__main__":
    unittest.main()
