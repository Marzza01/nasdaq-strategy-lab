import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parent
REPORT = ROOT / "reports" / "fede_2025_four_step_checklist_primary_review_2026-12-04.json"
DOC = ROOT / "FEDE_2025_FOUR_STEP_CHECKLIST_PRIMARY_REVIEW_2026-12-04.md"


class Fede2025FourStepChecklistTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(REPORT.read_text(encoding="utf-8"))
        cls.doc = DOC.read_text(encoding="utf-8")

    def test_source_identity_and_caption_provenance(self):
        source = self.data["source"]
        self.assertEqual(source["video_id"], "1lyqcNHUeo8")
        self.assertEqual(source["caption_track"], "es-orig")
        self.assertEqual(source["caption_cues"], 1414)

    def test_exactly_four_checklist_steps(self):
        steps = self.data["four_step_checklist"]
        self.assertEqual([x["name"] for x in steps], [
            "Daily Bias",
            "Liquidity Sweep",
            "Higher-timeframe FVG reaction",
            "Lower-timeframe IFVG",
        ])

    def test_daily_bias_uses_previous_day_close_and_four_hour_structure(self):
        rules = " ".join(self.data["four_step_checklist"][0]["rules"])
        self.assertIn("previous day's high", rules)
        self.assertIn("4H structure", rules)

    def test_protected_low_requires_sweep_and_fvg_ifvg_sequence(self):
        protected = self.data["protected_low"]
        self.assertIn("low becomes protected", protected["finding"])
        self.assertIn("not protected", protected["negative_example"])
        self.assertIn("No symmetric Protected High rule", protected["scope"])

    def test_smt_and_cisd_are_not_mandatory_steps(self):
        items = " ".join(self.data["not_mandatory_in_simplified_checklist"])
        self.assertIn("SMT", items)
        self.assertIn("not one of the four", items)
        self.assertIn("CISD", items)

    def test_performance_claims_are_not_implemented_as_rules(self):
        claim = self.data["performance_and_sizing_claims"]
        self.assertIn("not independently verified", claim["classification"])
        self.assertIn("personal sizing", claim["classification"])

    def test_no_trade_generation_and_version_boundary(self):
        self.assertEqual(self.data["trade_signals"], 0)
        self.assertEqual(self.data["backtest_trades"], 0)
        self.assertEqual(self.data["live_orders"], 0)
        self.assertIn("do not implement a full Protected High/Low detector", self.data["implementation_decision"])
        self.assertIn("definitive 2026 model", self.doc)


if __name__ == "__main__":
    unittest.main()
