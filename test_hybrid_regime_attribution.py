import unittest
import pandas as pd
from hybrid_regime_attribution import _attach_trade_context,_htf_state,_range_bucket,build_daily_regimes,run_audit

class HybridRegimeAttributionTests(unittest.TestCase):
    def daily(self,n=24):
        return pd.DataFrame([{"trading_date":f"2026-01-{i+1:02d}","open":100+i,
            "high":110+i+(i%3),"low":90+i,"close":105+i} for i in range(n)])

    def test_previous_day_features_are_lagged(self):
        out=build_daily_regimes(self.daily())
        self.assertEqual(out.iloc[1]["prev_day_direction"],"up")
        self.assertEqual(out.iloc[1]["prev_day_close_location"],"upper_third")
        self.assertEqual(out.iloc[1]["prev_day_range"],20.0)

    def test_range_bucket_requires_twenty_prior_completed_ranges(self):
        out=build_daily_regimes(self.daily(22))
        self.assertEqual(out.iloc[20]["range_history_count"],19)
        self.assertEqual(out.iloc[20]["prev_day_range_bucket"],"insufficient_history")
        self.assertEqual(out.iloc[21]["range_history_count"],20)
        self.assertIn(out.iloc[21]["prev_day_range_bucket"],{"low","middle","high"})

    def test_future_daily_rows_do_not_change_prior_regime_features(self):
        frame=self.daily(24); full=build_daily_regimes(frame)
        prefix=build_daily_regimes(frame.iloc[:20])
        pd.testing.assert_frame_equal(full.iloc[:20].reset_index(drop=True),prefix)

    def test_range_bucket_rank_uses_only_supplied_history(self):
        bucket,rank=_range_bucket(15.0,[10.0]*20)
        self.assertEqual(bucket,"high"); self.assertEqual(rank,1.0)
        bucket2,rank2=_range_bucket(10.0,[10.0]*20)
        self.assertEqual(bucket2,"high"); self.assertEqual(rank2,1.0)

    def test_htf_candle_directions_are_descriptive(self):
        state,directions=_htf_state({"last_240m_open":100,"last_240m_close":101,
            "last_60m_open":100,"last_60m_close":101,"last_15m_open":101,"last_15m_close":100})
        self.assertEqual(state,"2_of_3_or_more_same_candle_direction")
        self.assertEqual(directions,{"240m":1,"60m":1,"15m":-1})

    def test_context_snapshot_after_signal_is_rejected(self):
        daily={"2026-06-01":{"prev_day_direction":"up","prev_day_close_location":"middle_third",
            "prev_day_close_position":0.5,"prev_day_range":20.0,"prev_day_range_rank":0.5,
            "prev_day_range_bucket":"middle","range_history_count":20,"range_reference_end_date":"2026-05-28"}}
        snap={"context_available_at":"2026-06-01T09:32:00-04:00","last_240m_open":100,"last_240m_close":101,
            "last_60m_open":100,"last_60m_close":101,"last_15m_open":100,"last_15m_close":101}
        with self.assertRaisesRegex(ValueError,"after trade signal"):
            _attach_trade_context({"signal":"2026-06-01T13:31:00+00:00"},"2026-06-01",daily,
                {("2026-06-01","ny_am_0930_1100"):snap})

    def test_context_before_signal_is_attached(self):
        daily={"2026-06-01":{"prev_day_direction":"up","prev_day_close_location":"upper_third",
            "prev_day_close_position":0.8,"prev_day_range":20.0,"prev_day_range_rank":0.5,
            "prev_day_range_bucket":"middle","range_history_count":20,"range_reference_end_date":"2026-05-28"}}
        snap={"context_available_at":"2026-06-01T09:30:00-04:00","last_240m_open":100,"last_240m_close":101,
            "last_60m_open":100,"last_60m_close":101,"last_15m_open":101,"last_15m_close":100}
        result=_attach_trade_context({"signal":"2026-06-01T13:31:00+00:00"},"2026-06-01",daily,
            {("2026-06-01","ny_am_0930_1100"):snap})
        self.assertEqual(result["prev_day_direction"],"up")
        self.assertEqual(result["htf_candle_direction_state"],"2_of_3_or_more_same_candle_direction")
        self.assertEqual(result["context_available_at"],"2026-06-01T09:30:00-04:00")

class HybridRegimeLedgerIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = run_audit()

    def test_all_frozen_ledger_rows_are_attributed_once(self):
        self.assertEqual(self.report["counts"]["ledger_trade_rows"], 2126)
        self.assertEqual(self.report["counts"]["distinct_trading_dates"], 132)
        self.assertEqual(self.report["counts"]["models"], 5)

    def test_no_trade_uses_future_context(self):
        self.assertEqual(self.report["causality"]["signal_context_future_violations"], 0)
        for trade in self.report["trade_context_rows"]:
            signal = pd.Timestamp(trade["signal"])
            context = pd.Timestamp(trade["context_available_at"])
            self.assertLessEqual(context, signal)

    def test_frozen_model_ledgers_reconcile_to_known_baselines(self):
        expected = {
            "A_migration_breakout": (827, -4526.00),
            "A_value_rejection": (699, -2929.00),
            "B_refined_baseline": (518, -5145.50),
            "C_migration_context": (61, -485.50),
            "C_rejection_context": (21, 18.00),
        }
        for model, (count, net) in expected.items():
            actual = self.report["by_model"][model]
            self.assertEqual(actual["trades"], count)
            self.assertAlmostEqual(actual["net_usd"], net, places=2)

    def test_every_range_reference_ends_before_its_trade_date(self):
        for trade in self.report["trade_context_rows"]:
            end = trade["range_reference_end_date"]
            if pd.notna(end):
                self.assertLess(str(end), trade["date"])

    def test_regime_attribution_does_not_promote_daily_bias(self):
        for trade in self.report["trade_context_rows"]:
            self.assertFalse(trade["htf_candle_directions_are_daily_bias"])
        self.assertEqual(self.report["status"], "descriptive_causal_regime_attribution_not_filter_or_oos_test")


if __name__=="__main__": unittest.main()
