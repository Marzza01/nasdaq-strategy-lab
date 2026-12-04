import unittest
from fabio_deep_effort_side_study import build_study, SIDE_CONFIGS, VSA_CONFIGS


class FabioDeepEffortSideStudyTests(unittest.TestCase):
    def fixture(self, n=30):
        rows = []
        for i in range(n):
            bid = 50
            ask = 50
            change = 0
            volume = bid + ask
            if i == 20:
                bid, ask, change = 100, 100, 8
                volume = bid + ask
            rows.append({
                "start_et": f"2026-11-09T09:{30+i:02d}:00-05:00",
                "last_print_et": f"2026-11-09T09:{30+i:02d}:01-05:00",
                "complete": True, "open": 100.0, "close": 100.0 + change * 0.25,
                "volume": volume, "bid": bid, "ask": ask, "delta": ask-bid,
            })
        return rows

    def test_reference_volume_uses_prior_twenty_bars_and_excludes_current(self):
        rows = self.fixture()
        rows[20]["volume"] = 400
        rows[20]["ask"] = 200
        rows[20]["bid"] = 200
        rows[20]["close"] = 100.0
        events, _, report = build_study(rows)
        self.assertEqual(events.iloc[19]["vsa_central_observation"], "warmup")
        self.assertEqual(events.iloc[20]["reference_volume_prior_20_median"], 100.0)
        self.assertEqual(events.iloc[20]["vsa_central_observation"], "high_effort_weak_result")
        self.assertEqual(report["summary"]["vsa_warmup_bars"], 20)

    def test_all_sensitivity_configurations_evaluate_same_completed_bars(self):
        events, sensitivity, report = build_study(self.fixture())
        vsa = sensitivity[sensitivity.family == "total_volume_vs_price_result"]
        side = sensitivity[sensitivity.family == "bid_ask_effort_vs_price_result"]
        self.assertEqual(vsa.configuration.nunique(), len(VSA_CONFIGS))
        self.assertEqual(side.configuration.nunique(), len(SIDE_CONFIGS))
        self.assertTrue((vsa.evaluated_bars == len(events)-20).all())
        self.assertTrue((side.evaluated_bars == len(events)).all())

    def test_side_result_asymmetry_is_observed_without_proving_absorption(self):
        rows = self.fixture()
        rows[20].update({"bid": 100, "ask": 100, "volume": 200, "close": 102.0})
        events, _, _ = build_study(rows)
        row = events.iloc[20]
        self.assertEqual(row.side_baseline_observation, "balanced_effort_result_asymmetry")
        self.assertEqual(row.side_baseline_rewarded_side, "buyers")
        self.assertEqual(row.side_baseline_unrewarded_side_candidate, "sellers")
        self.assertFalse(row.passive_absorption_proven)
        self.assertFalse(row.trade_signal)

    def test_incomplete_tail_is_excluded_and_report_never_creates_trades(self):
        rows = self.fixture()
        rows[-1]["complete"] = False
        events, _, report = build_study(rows)
        self.assertEqual(len(events), len(rows)-1)
        self.assertEqual(report["summary"]["incomplete_tail_bars_excluded"], 1)
        self.assertEqual(report["summary"]["trade_signals"], 0)
        self.assertEqual(report["summary"]["backtest_trades"], 0)
        self.assertEqual(report["summary"]["live_orders"], 0)
        self.assertEqual(report["source_video"]["published"], "2026-02-21")
        self.assertIn("auto-generated English captions", report["source_video"]["transcript_status"])

    def test_invalid_bid_ask_volume_conservation_is_rejected(self):
        rows = self.fixture()
        rows[0]["ask"] += 1
        with self.assertRaisesRegex(ValueError, "conserve total volume"):
            build_study(rows)

    def test_unordered_completed_bars_are_rejected(self):
        rows = self.fixture()
        rows[5], rows[6] = rows[6], rows[5]
        with self.assertRaisesRegex(ValueError, "chronological order"):
            build_study(rows)


if __name__ == "__main__":
    unittest.main()
