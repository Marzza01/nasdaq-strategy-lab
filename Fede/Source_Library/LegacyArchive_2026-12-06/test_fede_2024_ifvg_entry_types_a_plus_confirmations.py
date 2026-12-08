import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPORT = ROOT / "reports" / "fede_2024_ifvg_entry_types_a_plus_confirmations_2026-12-04.json"
DOC = ROOT / "FEDE_2024_IFVG_ENTRY_TYPES_AND_A_PLUS_CONFIRMATIONS_PRIMARY_REVIEW_2026-12-04.md"

class Fede2024EntryTypesAndAPlusTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(REPORT.read_text(encoding="utf-8"))
        cls.doc = DOC.read_text(encoding="utf-8")

    def test_source_identity_and_caption_hashes(self):
        sources = {x["role"]: x for x in self.data["sources"]}
        self.assertEqual(sources["three_ifvg_entry_types"]["video_id"], "g_2-xiQZVOs")
        self.assertEqual(sources["three_ifvg_entry_types"]["caption_cue_timestamps"], 559)
        self.assertEqual(sources["four_a_plus_confirmations"]["video_id"], "bCt1oslhvY4")
        self.assertEqual(sources["four_a_plus_confirmations"]["caption_cue_timestamps"], 391)
        self.assertEqual(sources["four_a_plus_confirmations"]["caption_track"], "es-orig")

    def test_exactly_three_descriptive_entry_models(self):
        models = self.data["three_entry_models"]
        self.assertEqual(len(models), 3)
        self.assertEqual([x["id"] for x in models], ["M1", "M2", "M3"])
        self.assertIn("not universal requirements", models[1]["nuance"])

    def test_model_1_preserves_structure_discount_poi_sequence(self):
        sequence = " ".join(self.data["three_entry_models"][0]["sequence"])
        self.assertIn("15m structure break", sequence)
        self.assertIn("Retracement to discount", sequence)
        self.assertIn("Lower-timeframe IFVG", sequence)

    def test_model_2_keeps_session_example_scoped(self):
        model = self.data["three_entry_models"][1]
        self.assertIn("London forms a higher high", model["sequence"])
        self.assertTrue(any("New York takes the last London swing low" in x for x in model["sequence"]))
        self.assertIn("One unique FVG", " ".join(model["sequence"]))

    def test_model_3_keeps_preferred_context_and_bearish_variant(self):
        model = self.data["three_entry_models"][2]
        self.assertIn("15m CHoCH", model["sequence"][0])
        self.assertIn("bearish example", model["example_management"])

    def test_four_confirmations_and_order_flexibility(self):
        confirmations = self.data["four_a_plus_confirmations"]
        self.assertEqual([x["step"] for x in confirmations], [1, 2, 3, 4])
        bos = confirmations[2]
        self.assertIn("either order", " ".join(bos["details"]))
        self.assertIn("not fully specified", " ".join(confirmations[3]["details"]))

    def test_ifvg_is_execution_not_fifth_confirmation(self):
        self.assertIn("not a fifth", self.data["execution_trigger"])

    def test_version_boundary_and_no_trade_generation(self):
        self.assertIn("automatically the definitive 2026 method", self.data["version_comparison"]["2026_boundary"])
        self.assertEqual(self.data["trade_signals"], 0)
        self.assertEqual(self.data["backtest_trades"], 0)
        self.assertEqual(self.data["live_orders"], 0)
        self.assertIn("original chart/audio adjudication", self.data["implementation_decision"])
        self.assertIn("2025 simplified", self.doc)

if __name__ == "__main__":
    unittest.main()
