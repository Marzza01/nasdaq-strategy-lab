import json
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parent
REPORT=ROOT/"reports"/"methodology_completion_gate_2026-12-03.json"
DOC=ROOT/"METHODOLOGY_COMPLETION_GATE_2026-12-03.md"


class TestMethodologyCompletionGate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=json.loads(REPORT.read_text(encoding="utf-8"))
        cls.doc=DOC.read_text(encoding="utf-8")

    def test_integration_remains_blocked_until_both_tracks_pass(self):
        self.assertFalse(self.data["integration_gate"]["passed"])
        self.assertTrue(self.data["no_signals"])
        self.assertTrue(self.data["no_backtest_trades"])
        self.assertTrue(self.data["no_live_orders"])

    def test_fede_breaker_is_not_falsely_closed(self):
        topics={x["topic"]:x for x in self.data["fede"]["areas"]}
        breaker=topics["Breaker Blocks"]
        self.assertEqual(breaker["status"],"primary_mentions_only_lifecycle_open")
        self.assertIn("primary sources",breaker["open"])
        self.assertIn("Days 31 and 38",breaker["confirmed"])
        lead=json.loads((ROOT/"reports"/"fede_secondary_breaker_lead_2026-12-03.json").read_text(encoding="utf-8"))
        self.assertEqual(lead["status"],"secondary_unverified_historical_course_text")
        self.assertEqual(lead["trade_signals"],0)
        self.assertEqual(self.data["fede"]["source_inventory"]["primary_caption_videos"],50)
        self.assertEqual(self.data["fede"]["source_inventory"]["bootcamp_caption_coverage"],1.0)
        self.assertEqual(self.data["fede"]["source_inventory"]["bootcamp_caption_cues"],65814)
        self.assertEqual(self.data["fede"]["tool_inventory_count"],14)
        self.assertEqual(self.data["fede"]["source_inventory"]["bootcamp_official_lessons"],50)

    def test_fede_event_selection_and_daily_history_are_open(self):
        topics={x["topic"]:x for x in self.data["fede"]["areas"]}
        self.assertEqual(topics["Six historical event adjudications"]["status"],"not_closed")
        self.assertIn("2026-05-26",topics["Six historical event adjudications"]["open"])
        self.assertIn("News Data High / Data Low",topics)
        self.assertIn("Quarter Theory",topics)
        self.assertIn("Trend recognition / HH-HL / LL-LH (Day 8)",topics)
        self.assertIn("Simplified Daily Bias process (Day 35)",topics)
        self.assertIn("BOS / CHoCH / MSS",topics)

    def test_fabio_methods_are_separated_and_mbo_gap_is_explicit(self):
        topics={x["topic"]:x for x in self.data["fabio"]["areas"]}
        self.assertEqual(topics["Deep Trades / MBO"]["status"],"vendor_spec_confirmed_data_blocked")
        self.assertIn("No MBO sample",topics["Deep Trades / MBO"]["open"])
        self.assertEqual(topics["Deep Frame Engine"]["status"],"official_vendor_post_primary_partial_secondary_capture_crosscheck")
        self.assertEqual(topics["Five structural edges"]["status"],"high_level_primary_overview")

    def test_completion_document_states_exact_gate(self):
        self.assertIn("Integration gate has not passed",self.doc)
        self.assertIn("Verify the secondary 2024 Breaker definition",self.doc)
        self.assertIn("MBO-capable historical sample",self.doc)


if __name__=="__main__":
    unittest.main()
