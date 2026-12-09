import hashlib
import json
import unittest
from pathlib import Path
from fede_2026_ifvg import IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026, IFVG_RULE_STATUS_FOR_DEFINITIVE_2026

ROOT = Path(__file__).resolve().parent
EVIDENCE = ROOT / "reports/fede_definitive_2026_m2_ifvg_sequence_2026-12-08"

class M2IFVGSequenceReviewTests(unittest.TestCase):
    def setUp(self):
        self.m = json.loads((EVIDENCE / "manifest.json").read_text(encoding="utf-8"))
    def test_source_and_sample_integrity(self):
        primary = json.loads((ROOT / self.m["source_manifest"]).read_text(encoding="utf-8-sig"))
        self.assertEqual(self.m["source_video_id"], primary["source_video"]["video_id"])
        self.assertEqual(self.m["source_video_sha256"], primary["source_video"]["sha256"])
        self.assertEqual(self.m["reviewed_samples"], 27)
        self.assertEqual(len(self.m["files"]), 12)
        self.assertEqual([f["offset_seconds"] for f in self.m["files"] if f["kind"] == "grid"], [1038, 1050, 1062, 1074, 1086])
        self.assertEqual([f["offset_seconds"] for f in self.m["files"] if f["kind"] == "exact"], [1058, 1074, 1081, 1089, 1095, 1100, 1105])
        for f in self.m["files"]:
            raw = (EVIDENCE / f["file"]).read_bytes()
            self.assertEqual(len(raw), f["bytes"])
            self.assertEqual(hashlib.sha256(raw).hexdigest(), f["sha256"])
    def test_hypothetical_and_break_even_not_executable(self):
        self.assertFalse(self.m["actual_execution_verified"])
        self.assertEqual(self.m["chart_date"], "2026-08-19")
        p = self.m["hypothetical_position_tool"]
        self.assertEqual(p[1]["stop_points"], 37.0)
        self.assertEqual(p[2]["stop_points"], 0.25)
        self.assertEqual(p[2]["rr_display"], 377.0)
        for v in p:
            self.assertAlmostEqual(v["target_points"] / v["stop_points"], v["rr_display"], places=2)
        self.assertTrue(self.m["break_even"]["near_entry_stop_demonstrated"])
        self.assertFalse(self.m["break_even"]["exact_universal_buffer_confirmed"])
        self.assertFalse(self.m["break_even"]["dynamic_order_execution_verified"])
    def test_gate_remains_closed(self):
        self.assertFalse(self.m["backtest_authorized"])
        self.assertFalse(self.m["rule_confirmed_for_definitive_2026"])
        self.assertFalse(IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026)
        self.assertEqual(self.m["invalidation_rule_status"], IFVG_RULE_STATUS_FOR_DEFINITIVE_2026)
