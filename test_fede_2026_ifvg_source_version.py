import unittest

from fede_2026_ifvg import (
    IFVG_RULE_SOURCE_VERSION,
    IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026,
    IFVG_RULE_STATUS_FOR_DEFINITIVE_2026,
    IFVG_DEFINITIVE_2026_SOURCE_ID,
    IFVG_DEFINITIVE_2026_SOURCE_MEDIA_FILE,
    IFVG_DEFINITIVE_2026_SOURCE_MEDIA_TYPE,
    IFVG_DEFINITIVE_2026_SOURCE_DURATION_SECONDS,
    IFVG_DEFINITIVE_2026_REVIEWED_TIMECODES,
    IFVG_DEFINITIVE_2026_VISUAL_EVIDENCE_AVAILABLE,
    IFVG_DEFINITIVE_2026_VISUAL_EVIDENCE_MANIFEST,
    IFVG_DEFINITIVE_2026_VISUAL_RULE_ADJUDICATED,
    IFVG_HISTORICAL_DAY28_RULE_TYPE,
    IFVG_HISTORICAL_DAY28_RULE_TIMECODES,
    IFVG_HISTORICAL_DAY28_RULE_HUMAN_VERIFIED,
    IFVG_HISTORICAL_DAY28_ASR_AMBIGUITY_TIMECODE,
)


class IfvgSourceVersionTests(unittest.TestCase):
    def test_body_close_rule_is_versioned_to_historical_day28(self):
        self.assertEqual(IFVG_RULE_SOURCE_VERSION, "Fede Bootcamp Day 28 / historical 2025")

    def test_definitive_2026_body_vs_wick_rule_remains_unresolved(self):
        self.assertFalse(IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026)
        self.assertEqual(IFVG_RULE_STATUS_FOR_DEFINITIVE_2026, "unresolved_body_vs_wick")

    def test_historical_day28_body_close_rule_has_asr_timecodes_not_human_verification(self):
        self.assertEqual(IFVG_HISTORICAL_DAY28_RULE_TYPE, "body_close_beyond_fvg")
        self.assertIn("02:44.640-02:49.229", IFVG_HISTORICAL_DAY28_RULE_TIMECODES)
        self.assertIn("12:03.639-12:10.230", IFVG_HISTORICAL_DAY28_RULE_TIMECODES)
        self.assertFalse(IFVG_HISTORICAL_DAY28_RULE_HUMAN_VERIFIED)
        self.assertEqual(IFVG_HISTORICAL_DAY28_ASR_AMBIGUITY_TIMECODE, "13:19.839-13:24.360")

    def test_primary_source_review_records_audio_only_and_timecodes(self):
        self.assertEqual(IFVG_DEFINITIVE_2026_SOURCE_ID, "definitive_2026_strategy")
        self.assertEqual(IFVG_DEFINITIVE_2026_SOURCE_MEDIA_FILE, "definitive_2026_strategy.f140.m4a")
        self.assertEqual(IFVG_DEFINITIVE_2026_SOURCE_MEDIA_TYPE, "audio")
        self.assertAlmostEqual(IFVG_DEFINITIVE_2026_SOURCE_DURATION_SECONDS, 1345.944671)
        self.assertIn("14:32-15:00", IFVG_DEFINITIVE_2026_REVIEWED_TIMECODES)
        self.assertIn("19:40-19:50", IFVG_DEFINITIVE_2026_REVIEWED_TIMECODES)
        self.assertTrue(IFVG_DEFINITIVE_2026_VISUAL_EVIDENCE_AVAILABLE)
        self.assertFalse(IFVG_DEFINITIVE_2026_VISUAL_RULE_ADJUDICATED)
        from pathlib import Path
        import hashlib
        import json
        path = Path(__file__).resolve().parent / IFVG_DEFINITIVE_2026_VISUAL_EVIDENCE_MANIFEST
        manifest = json.loads(path.read_text(encoding="utf-8-sig"))
        self.assertEqual(manifest["source_video"]["video_id"], "IzV6U0RjU7k")
        frames = manifest["frame_extraction"]["frames"]
        self.assertEqual(len(frames), 32)
        for frame in frames:
            raw = (path.parent / frame["file"]).read_bytes()
            self.assertEqual(len(raw), frame["bytes"])
            self.assertEqual(hashlib.sha256(raw).hexdigest(), frame["sha256"])


if __name__ == "__main__":
    unittest.main()
