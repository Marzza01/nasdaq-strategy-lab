from pathlib import Path
import hashlib
import json
import unittest

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "Fede" / "Source_Library" / "IFVG_Playlist_2024"
DOCS = ROOT / "Fede" / "Research_Package_v14" / "Docs Modelo de Fede"
VIDEO_ID = "b3J2WrpJVa8"
REVIEW_NAME = "FEDE_2025_TWO_ENTRY_METHODS_AND_REBALANCE_PRIMARY_REVIEW_2026-12-08.md"
VISUAL_MANIFEST = ROOT / "reports" / "fede_2025_entry_methods_june_visual_evidence_2026-12-05" / "manifest.json"


class Fede2025TwoEntryMethodsReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads((SRC / "manifest.json").read_text(encoding="utf-8"))
        cls.video = next(v for v in cls.manifest["videos"] if v["video_id"] == VIDEO_ID)
        cls.vtt_path = next(SRC.glob(VIDEO_ID + ".*.vtt"))
        cls.vtt_bytes = cls.vtt_path.read_bytes()
        cls.visual = json.loads(VISUAL_MANIFEST.read_text(encoding="utf-8"))
        cls.review = (DOCS / REVIEW_NAME).read_text(encoding="utf-8")
        cls.inventory = (DOCS / "Fede_IFVG_27_Video_Playlist_Source_Inventory_v1_2026-12-08.md").read_text(encoding="utf-8")
        cls.coverage = (DOCS / "Fede_Source_Coverage_Matrix_v35_2026-12-08.md").read_text(encoding="utf-8")
        cls.methodology = (DOCS / "Fede_Methodology_Status_Matrix_v39_2026-12-08.md").read_text(encoding="utf-8")

    def test_full_caption_track_matches_manifest_hash_and_cue_count(self):
        self.assertEqual(self.video["caption_track"], "es-orig")
        self.assertEqual(len(self.vtt_bytes), self.video["bytes"])
        self.assertEqual(hashlib.sha256(self.vtt_bytes).hexdigest(), self.video["sha256"])
        cues = sum(1 for line in self.vtt_bytes.decode("utf-8-sig").splitlines() if "-->" in line)
        self.assertEqual(cues, 2053)
        self.assertEqual(self.video["cue_count"], cues)

    def test_original_video_audio_and_visual_evidence_integrity(self):
        self.assertEqual(self.visual["source_video"]["video_id"], VIDEO_ID)
        self.assertEqual(self.visual["source_video"]["width"], 3840)
        self.assertEqual(self.visual["source_video"]["height"], 2160)
        self.assertEqual(self.visual["source_video"]["sha256"], "489a759f650f4d85a4e2356c8f1e21ed6f60bc62788c5c9d780f91fd61d74b6e")
        self.assertEqual(self.visual["source_audio"]["sha256"], "90a5d710f2a721f85b593675550da057f8cf6dc566e8db24ec945639fa1e9935")
        self.assertEqual(len(self.visual["frame_extraction"]["frames"]), 10)
        for frame in self.visual["frame_extraction"]["frames"]:
            data = (VISUAL_MANIFEST.parent / frame["file"]).read_bytes()
            self.assertEqual(len(data), frame["bytes"])
            self.assertEqual(hashlib.sha256(data).hexdigest(), frame["sha256"])

    def test_review_separates_continuation_and_rebalance_models(self):
        for phrase in [
            "Method 1 - continuation IFVG",
            "Method 2 - Rebalance",
            "If neither method is present, do not trade",
            "potentially countertrend",
            "clear relevant liquidity sweep",
        ]:
            self.assertIn(phrase, self.review)

    def test_final_nine_minutes_are_reviewed_with_visual_limit_disclosed(self):
        self.assertIn("00:26:18-00:29:00", self.review)
        self.assertIn("00:34:45-00:35:18", self.review)
        self.assertIn("final 26:18-35:18 segment was caption-reviewed", self.review)
        self.assertIn("not separately adjudicated", self.review)
        self.assertIn("not human-transcribed", self.review)

    def test_inventory_and_2026_gate_are_current(self):
        self.assertIn("| ASR content review | 25 |", self.inventory)
        self.assertIn("| Cross-source terminology only | 2 |", self.inventory)
        self.assertIn("| Partial visual/ASR review | 0 |", self.inventory)
        self.assertIn("| Captions available; content review pending | 0 |", self.inventory)
        self.assertIn(
            "| 23 | b3J2WrpJVa8 | The 2 Most Effective Entry Methods to Start Trading (2025) | 35:19 | 2053 | ASR_REVIEWED | " + REVIEW_NAME + " |",
            self.inventory,
        )
        for doc in (self.coverage, self.methodology):
            self.assertIn("unresolved_body_vs_wick", doc)
        self.assertIn("IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026=False", self.methodology)
        self.assertIn("B-2026 backtest remains blocked", self.methodology)


if __name__ == "__main__":
    unittest.main()
