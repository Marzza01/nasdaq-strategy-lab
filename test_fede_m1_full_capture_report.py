import json
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parent/"reports"

class FullCaptureReportTests(unittest.TestCase):
    def test_integrated_report(self):
        r=json.loads((ROOT/"fede_ninjatrader_full_bridge_section308_2026-12-11.json").read_text(encoding="utf-8"))
        prior=json.loads((ROOT/"fede_ninjatrader_full_bridge_section304_2026-12-11.json").read_text(encoding="utf-8"))
        for k in ("head_sha256","m1_review_sha256","legacy_projection_sha256","ordinary_capture_reviews_sha256","recovery_hashes"):
            self.assertEqual(r[k],prior[k])
        self.assertEqual(r["accepted_bars"],420)
        self.assertEqual(r["ordinary_capture_m1_reviews"],27)
        self.assertEqual(r["recovery_diagnostic_m1_reviews"],1)
        self.assertEqual(r["m1_review_abstentions"],28)
        p=r["capture_processing"]
        self.assertEqual(p["ordinary_steps"]["samples"],174)
        self.assertEqual(p["candidate_steps"]["samples"],21)
        self.assertEqual(p["exported_files"],21)
        self.assertGreater(p["exported_bytes"],0)
        self.assertTrue(p["all_export_digests_verified"])
        self.assertFalse(p["full_realtime_throughput_certified"])
        self.assertFalse(r["execution_authorized"])
        self.assertFalse(r["live_feed_connected"])
        self.assertFalse(r["demo_connected"])
