import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPORT = ROOT / "reports" / "fede_b2026_subminute_data_availability_audit_2026-12-04.json"
DOC = ROOT / "FEDE_B2026_SUBMINUTE_DATA_AVAILABILITY_AUDIT_2026-12-04.md"

class FedeB2026SubminuteAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(REPORT.read_text(encoding="utf-8"))
        cls.doc = DOC.read_text(encoding="utf-8")

    def test_six_unique_events_and_status_counts(self):
        events = self.data["six_unique_events"]
        self.assertEqual(len(events), 6)
        self.assertEqual(sum(x["status"] == "intrabar_order_ambiguous" for x in events), 3)
        self.assertEqual(sum(x["status"] == "exclude_from_candidate_window_sample" for x in events), 2)
        self.assertEqual(sum(x["status"] == "chronology_only_pass_candidate" for x in events), 1)

    def test_same_bar_events_are_not_given_intrabar_order(self):
        events = [x for x in self.data["six_unique_events"] if x["status"] == "intrabar_order_ambiguous"]
        self.assertEqual({x["date"] for x in events}, {"2026-06-03","2026-10-07","2026-10-14"})
        for event in events:
            self.assertEqual(event["penetration"], event["reclaim"])

    def test_tick_data_is_only_for_unrelated_date(self):
        inventory = self.data["local_data_inventory"]
        self.assertEqual(inventory["relevant_subminute_files_for_six_dates"], [])
        self.assertIn("2026-11-09", " ".join(inventory["unrelated_tick_data"]))
        self.assertIn("unrelated", inventory["finding"])

    def test_2026_09_25_timeframes_are_deduplicated(self):
        event = next(x for x in self.data["six_unique_events"] if x["date"] == "2026-09-25")
        self.assertTrue(event["deduplicated"])
        self.assertEqual(event["timeframe"], "5m/15m")

    def test_manual_adjudications_and_trades_remain_zero(self):
        summary = self.data["summary"]
        self.assertEqual(summary["manual_adjudications"], 0)
        self.assertEqual(summary["trade_signals"], 0)
        self.assertEqual(summary["backtest_trades"], 0)
        self.assertEqual(summary["live_orders"], 0)

    def test_policy_rejects_inferred_intrabar_order(self):
        decision = self.data["implementation_decision"]
        self.assertIn("Do not infer intrabar order", decision)
        self.assertIn("Do not guess the intrabar order", self.doc)

if __name__ == "__main__":
    unittest.main()
