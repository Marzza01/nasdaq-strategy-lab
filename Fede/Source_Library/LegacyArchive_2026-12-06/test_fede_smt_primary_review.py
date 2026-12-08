import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parent
REPORT = ROOT / "reports" / "fede_smt_primary_review_2026-12-04.json"
DOC = ROOT / "FEDE_SMT_PRIMARY_REVIEW_2026-12-04.md"


class FedeSmtPrimaryReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(REPORT.read_text(encoding="utf-8"))
        cls.doc = DOC.read_text(encoding="utf-8")

    def test_primary_source_identity(self):
        sources = {item["video_id"]: item for item in self.data["sources"]}
        self.assertEqual(sources["4_45yosNbh0"]["caption_cues"], 333)
        self.assertEqual(sources["o--7Hb4dloA"]["upload_date"], "2024-06-09")
        self.assertEqual(sources["auWJG31y8dg"]["caption_cues"], 1467)

    def test_smt_is_one_sweeps_other_does_not(self):
        rule = self.data["confirmed_rule"]
        self.assertIn("one takes", rule["definition"])
        self.assertIn("fails to take", rule["definition"])
        self.assertIn("Both instruments do not need to sweep", rule["example"])

    def test_smt_is_confluence_not_standalone_entry(self):
        self.assertIn("not a standalone entry trigger", self.data["confirmed_rule"]["role"])

    def test_early_exit_is_discretionary_not_quantified(self):
        observation = self.data["historical_management_observation"]
        self.assertIn("strong SMT", observation["finding"])
        self.assertIn("not a quantified exit rule", observation["classification"])

    def test_quantitative_and_matching_gaps_remain_open(self):
        unresolved = " ".join(self.data["unresolved"])
        for term in ("swing-high/low selection", "timeframe matching", "Numeric SMT strength threshold"):
            self.assertIn(term.lower(), unresolved.lower())

    def test_no_trade_generation(self):
        self.assertEqual(self.data["trade_signals"], 0)
        self.assertEqual(self.data["backtest_trades"], 0)
        self.assertEqual(self.data["live_orders"], 0)
        self.assertIn("do not require both instruments to sweep", self.data["implementation_decision"])

    def test_report_preserves_historical_version_limit(self):
        self.assertEqual(self.data["status"], "primary_historical_definition_recovered_thresholds_open")
        self.assertIn("Exact swing matching and quantitative thresholds remain open", self.doc)


if __name__ == "__main__":
    unittest.main()
