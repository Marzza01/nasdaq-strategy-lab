import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPORT = ROOT / "reports" / "fede_b2026_event_197_chronology_review_2026-12-04.json"
DOC = ROOT / "FEDE_B2026_EVENT_197_CHRONOLOGY_REVIEW_2026-12-04.md"

class FedeB2026Event197Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(REPORT.read_text(encoding="utf-8"))
        cls.doc = DOC.read_text(encoding="utf-8")

    def test_event_identity_and_level(self):
        self.assertEqual(self.data["event_id"], "2026-07-31|ny_am_0930_1100|prev_week_low|5m|197")
        self.assertEqual(self.data["level_price"], 28212.5)
        self.assertEqual(self.data["direction_from_sweep_geometry"], "long")

    def test_penetration_and_reclaim_are_distinct_bars(self):
        chronology = self.data["chronology"]
        self.assertEqual(chronology["penetration_at_et"], "2026-07-31T10:07:00-04:00")
        self.assertEqual(chronology["reclaim_at_et"], "2026-07-31T10:21:00-04:00")
        self.assertEqual(chronology["penetration_to_reclaim_minutes"], 14)
        self.assertFalse(chronology["same_bar_penetration_reclaim"])

    def test_ifvg_timeframe_and_inversion_close_are_recorded(self):
        chronology = self.data["chronology"]
        self.assertEqual(chronology["ifvg_available_at_et"], "2026-07-31T10:30:00-04:00")
        self.assertEqual(chronology["ifvg_timeframe_minutes"], 5)
        self.assertEqual(chronology["inversion_close"], 28250.75)

    def test_chart_provenance_hashes_are_present(self):
        charts = {x["role"]: x for x in self.data["charts"]}
        expected_svgs = {
            "5m_decision_chart": "b6a6420beab7fc59818673faaca6e342ddf6e6f5c0df35f895ec293b8ddf4af4",
            "1m_context_chart": "1cbf478b6b3a1995b8a8cd3af2b7884d5bfe18fd429f9969b4e5239de2171a92",
        }
        for role, expected_hash in expected_svgs.items():
            chart = charts[role]
            self.assertEqual(chart["sha256"], expected_hash)
            self.assertEqual(chart["visual_review_status"], "visually_reviewed")
            chart_path = ROOT / chart["file"]
            self.assertTrue(chart_path.is_file(), str(chart_path))
            self.assertEqual(hashlib.sha256(chart_path.read_bytes()).hexdigest(), expected_hash)

        context = charts["1m_context_chart"]
        self.assertEqual(context["bar_count"], 35)
        self.assertIn("visually inspected", context["visual_review_note"])
        self.assertEqual(
            context["rendered_png_sha256"],
            "755e82a92aaf720da1d35a5f548b2024029601af0d75d5dc59e7d44677b2c223".upper(),
        )
        png_path = ROOT / context["rendered_png"]
        self.assertTrue(png_path.is_file(), str(png_path))
        self.assertEqual(
            hashlib.sha256(png_path.read_bytes()).hexdigest(),
            context["rendered_png_sha256"].lower(),
        )

    def test_target_is_only_proxy_and_stop_is_missing(self):
        target = self.data["target_proxy"]
        self.assertEqual(target["name"], "prev_day_high")
        self.assertEqual(target["price"], 28410)
        self.assertIn("not_confirmed_fede_target", target["status"])
        self.assertIn("Actual entry price, stop placement", " ".join(self.data["missing_evidence"]))

    def test_model_assignment_stays_pending(self):
        assignment = self.data["model_assignment"]
        self.assertEqual(assignment["status"], "pending")
        self.assertIn("M1 opening manipulation", assignment["possible_models"])
        self.assertIn("M3 retracement fallback", assignment["possible_models"])
        self.assertEqual(self.data["source_rule_adjudication"], "pending")
        self.assertEqual(self.data["manual_adjudication_increment"], 0)

    def test_no_trade_is_generated(self):
        self.assertEqual(self.data["trade_signals"], 0)
        self.assertEqual(self.data["backtest_trades"], 0)
        self.assertEqual(self.data["live_orders"], 0)
        self.assertIn("not a manual model adjudication", self.doc)

if __name__ == "__main__":
    unittest.main()
