import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPORT = ROOT / "reports" / "fede_definitive_2026_model_framework_poi_review_2026-12-04.json"
DOC = ROOT / "FEDE_DEFINITIVE_2026_MODEL_FRAMEWORK_POI_REVIEW_2026-12-04.md"

class Fede2026ModelFrameworkPoiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(REPORT.read_text(encoding="utf-8"))
        cls.doc = DOC.read_text(encoding="utf-8")

    def test_primary_2026_source_identity(self):
        source = self.data["source"]
        self.assertEqual(source["video_id"], "IzV6U0RjU7k")
        self.assertEqual(source["published"], "2026-08-27")
        self.assertEqual(source["caption_cues"], 1426)

    def test_three_models_are_distinct_and_ordered(self):
        models = self.data["models"]
        self.assertEqual([x["id"] for x in models], ["M1","M2","M3"])
        self.assertIn("Opening manipulation", models[0]["name"])
        self.assertIn("continuation", models[1]["name"].lower())
        self.assertIn("fallback", models[2]["name"].lower())

    def test_model1_requires_open_manipulation_poi_and_ifvg(self):
        sequence = " ".join(self.data["models"][0]["sequence"])
        self.assertIn("manipulates/takes liquidity", sequence)
        self.assertIn("FVG", sequence)
        self.assertIn("IFVG", sequence)

    def test_model2_is_expansion_retracement_and_unique_fvg_path(self):
        model = self.data["models"][1]
        sequence = " ".join(model["sequence"])
        self.assertIn("expands in trend direction", sequence)
        self.assertIn("Wait for retracement", sequence)
        self.assertIn("One unique FVG", sequence)

    def test_model3_is_fallback_not_universal_countertrend_permission(self):
        model = self.data["models"][2]
        self.assertIn("Neither Model 1 nor Model 2", model["sequence"][0])
        self.assertIn("not a universal countertrend permission", model["context"])

    def test_fvg_is_explicit_poi_but_no_ranked_poi_hierarchy(self):
        poi = self.data["poi_priority"]
        self.assertIn("FVG", poi["explicit_poi"])
        self.assertEqual(poi["ranked_hierarchy"], "not_provided")
        self.assertIn("FVG vs Order Block", poi["missing_rankings"])
        self.assertIn("FVG vs Breaker", poi["missing_rankings"])

    def test_older_confluences_are_not_current_mandatory_rules(self):
        counts = self.data["caption_term_counts"]
        for term in ["Order Block","Breaker","CISD","SMT","BOS","CHoCH"]:
            self.assertEqual(counts[term], 0)
        self.assertIn("does not authorize making them required filters", self.doc.lower())

    def test_no_trades_and_six_event_gate_remains_open(self):
        self.assertEqual(self.data["trade_signals"], 0)
        self.assertEqual(self.data["backtest_trades"], 0)
        self.assertEqual(self.data["live_orders"], 0)
        self.assertIn("No six-event manual adjudication is complete", " ".join(self.data["limitations"]))

if __name__ == "__main__":
    unittest.main()
