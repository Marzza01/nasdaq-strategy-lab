import json
import unittest
from pathlib import Path

from fede_b2026_ten_second_chronology_audit import build_audit

ROOT = Path(__file__).resolve().parent
REPORT = ROOT / "reports" / "fede_b2026_ten_second_chronology_audit_2026-12-05.json"
CSV = ROOT / "reports" / "fede_b2026_ten_second_event_bars_2026-12-05.csv"
DOC = ROOT / "FEDE_B2026_TEN_SECOND_CHRONOLOGY_RECHECK_2026-12-05.md"


class FedeB2026TenSecondChronologyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data, cls.rows = build_audit()
        cls.events = {x["date"]: x for x in cls.data["audited_events"]}

    def test_both_event_minutes_have_six_contiguous_ten_second_bars(self):
        for event in self.data["audited_events"]:
            self.assertEqual(event["ten_second_bar_count"], 6)
            self.assertTrue(event["ten_second_timestamps_contiguous"])
            self.assertTrue(event["ten_second_ohlcv_matches_one_minute"])
            self.assertTrue(event["logged_event_available_timestamp_matches_minute_close"])

    def test_october_7_has_distinct_ten_second_sweep_and_reclaim_bars(self):
        event = self.events["2026-10-07"]
        self.assertEqual(event["sequence_status"], "distinct_10s_bar_sequence_observed")
        self.assertEqual(event["first_sweep_bar"]["bar_start_et"], "2026-10-07T10:25:20-04:00")
        self.assertEqual(event["first_sweep_bar"]["bar_end_et"], "2026-10-07T10:25:30-04:00")
        self.assertEqual(event["first_reclaim_close_bar"]["bar_start_et"], "2026-10-07T10:25:30-04:00")
        self.assertEqual(event["first_reclaim_close_bar"]["bar_end_et"], "2026-10-07T10:25:40-04:00")
        self.assertFalse(event["sweep_and_reclaim_same_ten_second_bar"])

    def test_october_14_remains_ambiguous_inside_one_ten_second_bar(self):
        event = self.events["2026-10-14"]
        self.assertEqual(event["sequence_status"], "same_10s_bar_ambiguous")
        self.assertEqual(event["first_sweep_bar"]["bar_start_et"], "2026-10-14T08:35:40-04:00")
        self.assertEqual(event["first_reclaim_close_bar"]["bar_start_et"], "2026-10-14T08:35:40-04:00")
        self.assertTrue(event["sweep_and_reclaim_same_ten_second_bar"])

    def test_same_bar_june_3_has_no_monthly_10s_file(self):
        coverage = {x["date"]: x for x in self.data["six_event_monthly_coverage"]}
        self.assertFalse(coverage["2026-06-03"]["monthly_ten_second_file_present"])
        self.assertTrue(coverage["2026-10-07"]["monthly_ten_second_file_present"])
        self.assertTrue(coverage["2026-10-14"]["monthly_ten_second_file_present"])

    def test_source_provenance_and_tick_order_are_not_overclaimed(self):
        source = self.data["source_provenance"]
        self.assertFalse(source["provider_verified"])
        self.assertFalse(source["contract_or_roll_definition_verified"])
        self.assertFalse(source["parquet_embedded_key_value_metadata_present"])
        for event in self.data["audited_events"]:
            self.assertFalse(event["exact_trade_order_within_ten_second_bar_known"])
            self.assertFalse(event["tick_tape_available"])

    def test_no_manual_adjudication_or_trade_authorization(self):
        summary = self.data["summary"]
        self.assertEqual(summary["manual_model_adjudications"], 0)
        self.assertEqual(summary["trade_signals"], 0)
        self.assertEqual(summary["backtest_trades"], 0)
        self.assertEqual(summary["live_orders"], 0)

    def test_exports_include_all_fourteen_context_and_event_bars(self):
        self.assertEqual(len(self.rows), 14)
        self.assertTrue(REPORT.exists())
        self.assertTrue(CSV.exists())
        self.assertTrue(DOC.exists())
        exported = json.loads(REPORT.read_text(encoding="utf-8"))
        self.assertEqual(exported["summary"]["distinct_ten_second_bar_sequences_observed"], 1)
        self.assertEqual(exported["summary"]["same_ten_second_bar_ambiguities_remaining"], 1)
        self.assertEqual(len(CSV.read_text(encoding="utf-8").splitlines()), 15)

    def test_report_explains_resolution_and_limitations(self):
        doc = DOC.read_text(encoding="utf-8")
        self.assertIn("distinct_10s_bar_sequence_observed", doc)
        self.assertIn("same_10s_bar_ambiguous", doc)
        self.assertIn("No se pudo verificar proveedor", doc)
        self.assertIn("No se completa ningun campo manual", doc)


if __name__ == "__main__":
    unittest.main()
