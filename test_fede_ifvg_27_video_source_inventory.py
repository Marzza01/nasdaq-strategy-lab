from pathlib import Path
import csv
import hashlib
import json
import unittest

ROOT = Path(__file__).resolve().parent
IFVG_DIR = ROOT / "Fede" / "Source_Library" / "IFVG_Playlist_2024"
LEGACY_DIR = ROOT / "Fede" / "Source_Library" / "LegacyArchive_2026-12-06"
DOCS = ROOT / "Fede" / "Research_Package_v14" / "Docs Modelo de Fede"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


class FedeIFVG27VideoSourceInventoryTests(unittest.TestCase):
    def test_ifvg_playlist_has_27_complete_caption_sources(self):
        manifest = json.loads((IFVG_DIR / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["playlist"]["entry_count"], 27)
        self.assertEqual(manifest["caption_recovery"]["captioned_videos"], 27)
        self.assertEqual(manifest["caption_recovery"]["missing_caption_videos"], 0)
        self.assertEqual({video["caption_track"] for video in manifest["videos"]}, {"es-orig"})

        vtt_files = list(IFVG_DIR.glob("*.vtt"))
        self.assertEqual(len(vtt_files), 27)

        for video in manifest["videos"]:
            matches = list(IFVG_DIR.glob(f'{video["video_id"]}.*.vtt'))
            self.assertEqual(len(matches), 1, video["video_id"])
            payload = matches[0].read_bytes()
            self.assertEqual(len(payload), video["bytes"], video["video_id"])
            self.assertEqual(sha256(payload), video["sha256"], video["video_id"])

    def test_ifvg_playlist_csv_covers_all_manifest_video_ids(self):
        manifest = json.loads((IFVG_DIR / "manifest.json").read_text(encoding="utf-8"))
        with (IFVG_DIR / "IFVG_PLAYLIST_SOURCE_MANIFEST.csv").open(
            encoding="utf-8-sig", newline=""
        ) as stream:
            rows = list(csv.DictReader(stream))

        self.assertEqual(len(rows), 27)
        self.assertEqual(
            {row["video_id"] for row in rows},
            {video["video_id"] for video in manifest["videos"]},
        )

    def test_legacy_archive_unique_recovery_manifest_is_intact(self):
        with (LEGACY_DIR / "RECOVERY_MANIFEST.csv").open(
            encoding="utf-8-sig", newline=""
        ) as stream:
            rows = list(csv.DictReader(stream))

        self.assertEqual(len(rows), 60)
        for row in rows:
            target = ROOT / row["destination"]
            self.assertTrue(target.is_file(), row["destination"])
            payload = target.read_bytes()
            self.assertEqual(len(payload), int(row["bytes"]), row["destination"])
            self.assertEqual(sha256(payload), row["sha256"], row["destination"])

    def test_historical_source_recovery_does_not_open_2026_ifvg_gate(self):
        matrix = (
            DOCS / "Fede_Methodology_Status_Matrix_v29_2026-12-08.md"
        ).read_text(encoding="utf-8")
        self.assertIn("IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026=False", matrix)
        self.assertIn("unresolved_body_vs_wick", matrix)
        self.assertIn("B-2026 backtest remains blocked", matrix)


if __name__ == "__main__":
    unittest.main()
