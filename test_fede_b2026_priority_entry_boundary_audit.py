import unittest
from datetime import datetime, timedelta

import pandas as pd

from fede_b2026_scenario_replay import build_market_index
from fede_b2026_priority_entry_boundary_audit import audit_priority_candidates


class PriorityEntryBoundaryAuditTests(unittest.TestCase):
    def setUp(self):
        start = datetime.fromisoformat("2026-11-09T09:29:00-05:00")
        rows = []
        for i in range(91):
            ts = start + timedelta(minutes=i)
            rows.append({
                "timestamp_local": ts, "open": 100.0, "high": 100.5,
                "low": 99.5, "close": 100.0, "volume": 100,
            })
        self.frame = pd.DataFrame(rows)
        self.bar_index, self.session_index, _ = build_market_index(self.frame)
        self.base_row = {
            "event_id": "2026-11-09|ny_am_0930_1100|prev_week_high|1m|954",
            "ifvg_available_at_et": "2026-11-09T09:58:00-05:00",
            "ifvg_window": "ny_am",
            "ifvg_timeframe_minutes": "1",
            "ifvg_inversion_close": "100.00",
            "candidate_adjudication": "manual_review_required",
        }

    def test_prior_close_matches_ifvg_inversion_close(self):
        report = audit_priority_candidates(
            [self.base_row], self.bar_index, self.session_index
        )
        self.assertEqual(report["status"], "PASS")
        self.assertEqual(report["boundary_alignment_pass"], 1)
        result = report["results"][0]
        self.assertEqual(result["prior_1m_close"], 100.0)
        self.assertTrue(result["inversion_close_matches_prior_1m_close"])
        self.assertEqual(result["bars_from_candidate_to_window_end"], 62)
        self.assertFalse(report["historical_replay_executed"])

    def test_inversion_close_mismatch_blocks_case(self):
        row = dict(self.base_row, ifvg_inversion_close="100.25")
        report = audit_priority_candidates([row], self.bar_index, self.session_index)
        self.assertEqual(report["status"], "BLOCKED")
        self.assertEqual(report["boundary_alignment_blocked"], 1)
        self.assertEqual(report["results"][0]["status"], "BLOCKED_CLOSE_PRICE_MISMATCH")

    def test_missing_prior_bar_blocks_boundary_verification(self):
        damaged = self.frame[
            self.frame.timestamp_local != datetime.fromisoformat("2026-11-09T09:57:00-05:00")
        ]
        bar_index, session_index, _ = build_market_index(damaged)
        report = audit_priority_candidates([self.base_row], bar_index, session_index)
        self.assertEqual(report["status"], "BLOCKED")
        self.assertIn("prior 1m bar missing", report["results"][0]["errors"][0])

    def test_same_window_siblings_are_reported_not_selected(self):
        later = dict(
            self.base_row,
            event_id="2026-11-09|ny_am_0930_1100|prev_day_high|5m|960",
            ifvg_available_at_et="2026-11-09T10:05:00-05:00",
        )
        report = audit_priority_candidates(
            [self.base_row, later], self.bar_index, self.session_index
        )
        self.assertEqual(report["status"], "PASS")
        self.assertEqual(report["unique_date_window_groups"], 1)
        self.assertEqual(
            report["same_window_multi_candidate_groups"][0]["candidate_count"], 2
        )
        self.assertEqual(report["boundary_alignment_pass"], 2)

    def test_duplicate_event_ids_rejected(self):
        with self.assertRaisesRegex(ValueError, "duplicate event IDs"):
            audit_priority_candidates(
                [self.base_row, dict(self.base_row)],
                self.bar_index,
                self.session_index,
            )


if __name__ == "__main__":
    unittest.main()
