import json
import unittest
from pathlib import Path

REPORT = Path(__file__).resolve().parent / "reports" / "fabio_orb_ivb_source_reconciliation_2026-12-04.json"


class FabioORBIVBSourceReconciliationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = json.loads(REPORT.read_text(encoding="utf-8"))

    def test_transcript_is_auto_caption_not_manual_audio_verification(self):
        source = self.report["primary_video"]
        self.assertEqual(source["author"], "Fabervaale ENG")
        self.assertEqual(source["published"], "2026-02-17")
        self.assertEqual(source["transcript"]["status"], "YouTube auto-generated captions mirrored by a third party")
        self.assertFalse(source["transcript"]["original_audio_manually_verified"])

    def test_model_one_is_profile_location_and_val_invalidation_example(self):
        model = self.report["source_reconciliation"]["ivb_model_1"]
        self.assertIn("fixed volume profile", " ".join(model["confirmed_description"]))
        self.assertTrue(any("between value-area low and POC" in x for x in model["confirmed_description"]))
        self.assertTrue(any("acceptance below VAL" in x for x in model["confirmed_description"]))
        self.assertTrue(any("No tick tolerance" in x for x in model["engineering_translation_boundary"]))

    def test_model_two_is_post_breakout_orderflow_confirmation(self):
        model = self.report["source_reconciliation"]["ivb_model_2"]
        joined = " ".join(model["confirmed_description"]).lower()
        self.assertIn("aggressive sellers with zero price result", joined)
        self.assertIn("absorption", joined)
        self.assertIn("exhaustion alternative", joined)
        self.assertTrue(any("numeric aggression" in x for x in model["not_established"]))

    def test_mean_reversion_is_not_a_third_breakout_model(self):
        mode = self.report["source_reconciliation"]["mean_reversion"]
        self.assertIn("Separate in-range mean-reversion mode", mode["classification"])

    def test_protection_is_a_target_claim_not_the_val_invalidation(self):
        target = self.report["source_reconciliation"]["protection_and_projections"]
        self.assertIn("65-70%", target["author_claim"])
        self.assertIn("not independently calibrated", target["interpretation"])
        self.assertIn("not the entry invalidation stop", target["interpretation"])
        self.assertIn("Ext. Avg", " ".join(target["official_settings"]))
        self.assertIn("Ext. Std-1", " ".join(target["official_settings"]))

    def test_official_range_options_and_no_live_authorization(self):
        target = self.report["source_reconciliation"]["protection_and_projections"]
        settings = " ".join(target["official_settings"])
        self.assertIn("15/30/60", settings)
        self.assertIn("30 minutes recommended", settings)
        state = self.report["validation_state"]
        self.assertFalse(state["multi_session_validation"])
        self.assertFalse(state["proprietary_formula_reconstructed"])
        self.assertEqual(state["trade_signals"], 0)
        self.assertEqual(state["backtest_trades"], 0)
        self.assertEqual(state["live_orders"], 0)


if __name__ == "__main__":
    unittest.main()
