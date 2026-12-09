import hashlib
import json
import unittest
from pathlib import Path
from fede_2026_ifvg import IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026, IFVG_RULE_STATUS_FOR_DEFINITIVE_2026

ROOT = Path(__file__).resolve().parent
EVIDENCE = ROOT / "reports/fede_definitive_2026_m1_ifvg_sequence_2026-12-08"

class M1IFVGSequenceReviewTests(unittest.TestCase):
    def setUp(self):
        self.m = json.loads((EVIDENCE / "manifest.json").read_text(encoding="utf-8"))
    def test_source_and_sample_integrity(self):
        primary = json.loads((ROOT / self.m["source_manifest"]).read_text(encoding="utf-8-sig"))
        self.assertEqual(self.m["source_video_id"], primary["source_video"]["video_id"])
        self.assertEqual(self.m["source_video_sha256"], primary["source_video"]["sha256"])
        self.assertEqual(self.m["reviewed_samples"], 26)
        self.assertEqual(len(self.m["files"]), 11)
        self.assertEqual([f["offset_seconds"] for f in self.m["files"] if f["kind"] == "grid"], [1137, 1149, 1161, 1173, 1185])
        self.assertEqual([f["offset_seconds"] for f in self.m["files"] if f["kind"] == "exact"], [1155, 1173, 1179, 1182, 1188, 1194])
        for f in self.m["files"]:
            raw = (EVIDENCE / f["file"]).read_bytes()
            self.assertEqual(len(raw), f["bytes"])
            self.assertEqual(hashlib.sha256(raw).hexdigest(), f["sha256"])
    def test_drawings_not_executions(self):
        self.assertFalse(self.m["actual_execution_verified"])
        self.assertEqual(self.m["chart_date"], "2026-08-17")
        for v in self.m["hypothetical_position_tool"]:
            self.assertAlmostEqual(v["target_points"] / v["stop_points"], v["rr_display"], places=2)
        self.assertTrue(self.m["entry_at_candle_close_narrated"])
        self.assertFalse(self.m["exact_gap_boundaries_verified"])
        self.assertFalse(self.m["first_eligible_candle_verified"])
    def test_gate_remains_closed(self):
        self.assertFalse(self.m["backtest_authorized"])
        self.assertFalse(self.m["rule_confirmed_for_definitive_2026"])
        self.assertFalse(IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026)
        self.assertEqual(self.m["invalidation_rule_status"], IFVG_RULE_STATUS_FOR_DEFINITIVE_2026)
