import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPORT = ROOT / "reports" / "fede_protected_high_low_primary_review_2026-12-04.json"
DOC = ROOT / "FEDE_PROTECTED_HIGH_LOW_PRIMARY_REVIEW_2026-12-04.md"

class FedeProtectedHighLowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(REPORT.read_text(encoding="utf-8"))
        cls.doc = DOC.read_text(encoding="utf-8")

    def test_source_identity_and_caption_provenance(self):
        sources = {x["role"]: x for x in self.data["sources"]}
        self.assertEqual(sources["protected_high_example"]["video_id"], "l568b_-taTY")
        self.assertEqual(sources["protected_high_example"]["caption_cues"], 1152)
        self.assertEqual(sources["protected_low_example"]["video_id"], "1lyqcNHUeo8")
        self.assertEqual(sources["protected_low_example"]["caption_cue_timestamps"], 1414)

    def test_protected_high_requires_smt_structure_and_poi_alignment(self):
        condition = " ".join(self.data["protected_high"]["condition"])
        self.assertIn("SMT", condition)
        self.assertIn("Downside structure break", condition)
        self.assertIn("Reaction from FVG", condition)
        self.assertIn("stop above it", self.data["protected_high"]["result"])

    def test_protected_low_requires_sweep_fvg_and_ltf_ifvg(self):
        sequence = " ".join(self.data["protected_low"]["positive_example"]["sequence"])
        self.assertIn("low is swept", sequence)
        self.assertIn("5m-or-higher FVG", sequence)
        self.assertIn("Lower-timeframe IFVG", sequence)
        self.assertIn("becomes protected", sequence)

    def test_negative_example_rejects_low_without_liquidity_take(self):
        negative = self.data["protected_low"]["negative_example"]["finding"]
        self.assertIn("not protected", negative)
        self.assertIn("no prior liquidity take", negative)

    def test_smt_is_not_mandatory_in_simplified_2025_checklist(self):
        boundary = self.data["smt_boundary"]["2025_checklist"]
        self.assertIn("not one of the four mandatory steps", boundary)

    def test_failed_bos_method_is_not_attributed_to_fede(self):
        self.assertIn("Fede does not use that method", self.data["failed_bos_boundary"])

    def test_symmetry_and_lifecycle_remain_open(self):
        unresolved = " ".join(self.data["unresolved"])
        self.assertIn("Symmetric Protected High rule", unresolved)
        self.assertIn("Symmetric Protected Low rule", unresolved)
        self.assertIn("Exact invalidation condition", unresolved)
        self.assertIn("Expiry", unresolved)

    def test_detector_and_trade_generation_remain_disabled(self):
        self.assertIn("Keep protected-swing automation disabled", self.data["implementation_decision"])
        self.assertEqual(self.data["trade_signals"], 0)
        self.assertEqual(self.data["backtest_trades"], 0)
        self.assertEqual(self.data["live_orders"], 0)
        self.assertIn("not proven to be symmetric rules", self.doc)

if __name__ == "__main__":
    unittest.main()
