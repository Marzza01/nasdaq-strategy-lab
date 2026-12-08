import json
import tempfile
import unittest
from pathlib import Path

from fede_f01_bootcamp_caption_availability import ARCHIVE, INDEX, OUT, ROOT, TARGETS, build


class F01CaptionAvailabilityTests(unittest.TestCase):
    def test_verified_local_archive_reproduces_report(self):
        actual = build()
        self.assertEqual(actual, json.loads((ROOT / OUT).read_bytes()))
        self.assertEqual({row["day"]: row["video_id"] for row in actual["lessons"]}, TARGETS)
        self.assertTrue(all(row["cache_matches_archive"] for row in actual["lessons"]))
        self.assertIn("no human audio verification", actual["scope"])

    def test_archive_must_match_documented_digest(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder) / "checkout"
            (root / INDEX).parent.mkdir(parents=True)
            (root / INDEX).write_text("{}", encoding="utf-8")
            (root / ARCHIVE).write_bytes(b"different archive")
            with self.assertRaisesRegex(ValueError, "digest"):
                build(root)
