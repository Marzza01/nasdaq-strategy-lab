import json
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parent
DTR=ROOT/"reports"/"fabio_deep_trades_reversal_primary_caption_review_2026-12-04.json"
DFE=ROOT/"reports"/"fabio_deep_frame_engine_official_source_review_2026-12-03.json"
DTR_DOC=ROOT/"FABIO_DEEP_TRADES_REVERSAL_PRIMARY_REVIEW_2026-12-04.md"
DFE_DOC=ROOT/"FABIO_DEEP_FRAME_ENGINE_OFFICIAL_SOURCE_REVIEW_2026-12-03.md"

class TestFabioPrimaryResearchUpdates(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dtr=json.loads(DTR.read_text(encoding="utf-8"))
        cls.dfe=json.loads(DFE.read_text(encoding="utf-8"))

    def test_dtr_caption_track_provenance_and_timing_are_recorded(self):
        src=self.dtr["source"]
        self.assertEqual(src["duration_seconds"],2466.189)
        self.assertEqual(src["caption_cues"],2018)
        self.assertEqual(len(src["caption_sha256"]),64)
        self.assertIn("English (Original)",src["caption_track"])
        self.assertEqual(src["caption_sha256"],"787c0958846b91eaf11ff837cf76f0d73731af526a2f24c44ff91887aa9ce2e7")
        self.assertEqual(src["previous_spanish_translation"]["caption_cues"],2083)
        self.assertGreaterEqual(len(self.dtr["verified_findings"]),20)

    def test_dtr_three_layer_model_and_demo_settings_are_source_specific(self):
        self.assertEqual(len(self.dtr["method_sequence"]),4)
        self.assertEqual(self.dtr["live_demo_configuration"]["chart"],"80 Range")
        self.assertEqual(self.dtr["live_demo_configuration"]["linear_regression_length"],50)
        self.assertIn("universal R:R rules", " ".join(self.dtr["limitations"]))
        self.assertTrue(self.dtr["no_signals"] and self.dtr["no_backtest_trades"] and self.dtr["no_live_orders"])

    def test_dfe_official_post_is_separate_from_secondary_capture_values(self):
        self.assertEqual(self.dfe["status"],"official_vendor_post_primary_partial_secondary_capture_crosscheck")
        self.assertIn("more than five years", " ".join(x["claim"] for x in self.dfe["verified_vendor_claims"]))
        self.assertIn("3.3 sessions", " ".join(x["claim"] for x in self.dfe["verified_vendor_claims"]))
        self.assertIn("70-76%", " ".join(self.dfe["secondary_capture_crosscheck"]["reported_details"]))
        self.assertIn("not a trade win rate", " ".join(self.dfe["secondary_capture_crosscheck"]["limitations"]))

    def test_documents_keep_unknowns_and_no_signal_claims(self):
        self.assertIn("not manually checked against original audio or video frames",DTR_DOC.read_text(encoding="utf-8"))
        self.assertIn("historical probabilities, not predictions",DFE_DOC.read_text(encoding="utf-8"))

if __name__=="__main__":
    unittest.main()
