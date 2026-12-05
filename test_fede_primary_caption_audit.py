import tempfile
import unittest
from pathlib import Path

from fede_primary_caption_audit import SOURCE_SPECS, build_manifest, parse_vtt


VTT_TWO_CUES = """WEBVTT

00:00:00.000 --> 00:00:01.000
<v Speaker>Daily Bias</v>

00:00:01.000 --> 00:00:02.500
Previous day candle close
"""


class PrimaryCaptionAuditTests(unittest.TestCase):
    def test_parse_vtt_counts_cues_and_records_duration_without_text(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "sample.es.vtt"
            path.write_text(VTT_TWO_CUES, encoding="utf-8")
            result = parse_vtt(path)
        self.assertEqual(result["cue_count"], 2)
        self.assertEqual(result["first_cue_start"], "00:00:00.000")
        self.assertEqual(result["last_cue_end"], "00:00:02.500")
        self.assertEqual(result["duration_seconds"], 2.5)
        self.assertEqual(result["language"], "es")
        self.assertEqual(result["caption_type"], "YouTube auto-caption VTT")
        self.assertNotIn("transcript_text", result)
        self.assertEqual(len(result["sha256"]), 64)

    def test_parse_vtt_rejects_missing_timestamped_cues(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "empty.es.vtt"
            path.write_text("WEBVTT\n\nno cue timestamps\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "no timestamped caption cues"):
                parse_vtt(path)

    def test_parse_vtt_rejects_nonchronological_cues(self):
        text = """WEBVTT

00:00:02.000 --> 00:00:03.000
later

00:00:01.000 --> 00:00:02.000
earlier
"""
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "unordered.es.vtt"
            path.write_text(text, encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "not chronological"):
                parse_vtt(path)

    def test_manifest_requires_all_ten_expected_source_files(self):
        with tempfile.TemporaryDirectory() as temp:
            source_dir = Path(temp)
            for spec in SOURCE_SPECS:
                (source_dir / f"{spec['video_id']}.es.vtt").write_text(
                    VTT_TWO_CUES, encoding="utf-8"
                )
            manifest = build_manifest(source_dir)
        self.assertEqual(manifest["source_count"], 10)
        self.assertTrue(manifest["all_expected_sources_available"])
        self.assertEqual(
            [source["source_key"] for source in manifest["sources"]],
            [
                "day18_order_blocks",
                "day22_daily_bias",
                "day26_smt_protected_swings",
                "day28_ifvg",
                "day32_internal_external_structure",
                "day34_cisd",
                "day37_no_trade",
                "day38_strategy_setup",
                "day47_top_down",
                "definitive_2026_strategy",
            ],
        )
        self.assertTrue(all(not source["raw_caption_text_committed"] for source in manifest["sources"]))
        self.assertTrue(all("findings" in source for source in manifest["sources"]))

    def test_day22_and_day32_keep_external_internal_scope_timeframed(self):
        day22 = next(x for x in SOURCE_SPECS if x["source_key"] == "day22_daily_bias")
        day32 = next(x for x in SOURCE_SPECS if x["source_key"] == "day32_internal_external_structure")
        d22 = " ".join(day22["findings"])
        d22_limits = " ".join(day22["limitations"])
        d32 = " ".join(day32["findings"])
        d32_limits = " ".join(day32["limitations"])
        self.assertIn("relevant 4H low external liquidity", d22)
        self.assertIn("relevant 1H/4H or 15m structure break", d22)
        self.assertIn("4H external/internal description is tied to that chart example", d22_limits)
        self.assertIn("explicit Daily-timeframe framing", d32)
        self.assertIn("three-candle FVG", d32)
        self.assertIn("relevant daily swing high or swing low", d32)
        self.assertIn("does not promote every lower-timeframe pivot", d32)
        self.assertIn("deterministic rule", d32_limits)

    def test_definitive_model_three_evidence_is_specific_but_qualified(self):
        source = next(x for x in SOURCE_SPECS if x["source_key"] == "definitive_2026_strategy")
        findings = " ".join(source["findings"])
        limitations = " ".join(source["limitations"])
        self.assertIn("neither the opening-manipulation scenario nor the expansion/continuation scenario", findings)
        self.assertIn("prior low but fails to close below it", findings)
        self.assertIn("failed displacement/liquidity sweep", findings)
        self.assertIn("three-candle gap", findings)
        self.assertIn("The earlier 1080p interpretation as a long is withdrawn.", findings)
        self.assertIn("does not establish a universal countertrend rule", limitations)

    def test_definitive_video_visual_review_confirms_plan_and_flags_rr_conflict(self):
        source = next(x for x in SOURCE_SPECS if x["source_key"] == "definitive_2026_strategy")
        review = source["visual_review"]
        self.assertEqual(review["status"],"partial_primary_video_frame_review_4k")
        self.assertIn("0.5%-0.7%", " ".join(x["observation"] for x in review["frames"]))
        self.assertIn("2.55", " ".join(x["observation"] for x in review["frames"]))
        self.assertEqual(review["six_event_gallery_status"],"still_pending")
        self.assertIn("one trade per day", " ".join(source["findings"]))

    def test_manifest_fails_closed_if_one_source_is_missing(self):
        with tempfile.TemporaryDirectory() as temp:
            source_dir = Path(temp)
            for spec in SOURCE_SPECS[:-1]:
                (source_dir / f"{spec['video_id']}.es.vtt").write_text(
                    VTT_TWO_CUES, encoding="utf-8"
                )
            with self.assertRaisesRegex(FileNotFoundError, "missing caption source"):
                build_manifest(source_dir)


if __name__ == "__main__":
    unittest.main()
