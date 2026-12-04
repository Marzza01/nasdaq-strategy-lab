import unittest
import pandas as pd

from fabio_es_auction_profile_observation import summarize


class FabioEsAuctionProfileObservationTests(unittest.TestCase):
    def fixture(self):
        return pd.DataFrame({
            "ts": pd.date_range("2026-11-09 14:30", periods=16, freq="min", tz="UTC"),
            "price": [100 + i * 0.25 for i in range(16)],
            "volume": [3] * 16,
            "bid_sz": [1] * 16,
            "ask_sz": [2] * 16,
            "trade_count": [1] * 16,
            "symbol": ["ESZ6"] * 16,
        })

    def test_es_observation_is_descriptive_and_causal(self):
        report, profile, auction = summarize(self.fixture(), "2026-11-09T14:45:00Z")
        self.assertEqual(report["status"], "es_profile_observation_only_not_strategy_validation")
        self.assertEqual(report["instrument"], "ESZ6")
        self.assertEqual(report["developing_profile"]["rows"], 3)
        self.assertEqual(report["auction_vs_prior_developing_value"]["rows"], 2)
        self.assertTrue(report["auction_vs_prior_developing_value"]["volume_partition_reconciles"])
        self.assertTrue(report["auction_vs_prior_developing_value"]["delta_partition_reconciles"])
        self.assertTrue(report["auction_vs_prior_developing_value"]["reference_is_strictly_prior"])
        self.assertTrue(report["scope_controls"]["general_profile_measurement_for_es"])
        self.assertFalse(report["scope_controls"]["fabio_nasdaq_drift_model_applied_to_es"])
        self.assertFalse(report["scope_controls"]["es_results_validate_nq_strategy"])
        self.assertEqual(report["scope_controls"]["trade_signals"], 0)
        self.assertTrue(profile.manual_bias.eq("").all())
        self.assertTrue(auction.acceptance_manual.eq("").all())

    def test_mixed_contract_input_is_rejected(self):
        raw = self.fixture()
        raw.loc[raw.index[3], "symbol"] = "NQZ6"
        with self.assertRaisesRegex(ValueError, "single NQ or ES index contract"):
            summarize(raw, "2026-11-09T14:45:00Z")

    def test_es_results_do_not_claim_numeric_acceptance_threshold(self):
        report, _, _ = summarize(self.fixture(), "2026-11-09T14:45:00Z")
        self.assertFalse(report["scope_controls"]["acceptance_threshold_inferred"])
        self.assertTrue(any("no numeric duration/volume threshold" in x for x in report["limitations"]))


if __name__ == "__main__":
    unittest.main()

