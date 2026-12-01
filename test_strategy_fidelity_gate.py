import unittest
from strategy_fidelity_gate import build_gate
class FidelityGateTests(unittest.TestCase):
    def fixture(self):
        return ({"ready_specs":0,"scenarios_executed":0,"input_rows":423},
                {"results":[{"symbol":"NQZ6","tf":1},{"symbol":"NQZ6","tf":5}]},
                {"valid_filename_dates":["2026-11-09"]})
    def test_current_models_blocked(self):
        f,b,i=self.fixture(); r=build_gate(f,b,i)
        self.assertFalse(r["fede_pnl_backtest_eligible"])
        self.assertFalse(r["fabio_pnl_backtest_eligible"])
        self.assertFalse(r["mixed_pnl_backtest_eligible"])
        self.assertEqual(r["fabio"]["tick_sessions"],1)
    def test_132_ohlcv_does_not_inflate_tick_sessions(self):
        f,b,i=self.fixture(); i["ohlcv_sessions"]=132
        self.assertEqual(build_gate(f,b,i)["fabio"]["tick_sessions"],1)
    def test_alignment_descriptors_are_not_trade_counts(self):
        f,b,i=self.fixture()
        a={"summaries":[{"timeframe_minutes":1,"three_way_alignment":206,
                         "value_candle_conflicts":70,"complete_bars":390}]}
        r=build_gate(f,b,i,a)
        self.assertEqual(r["fabio"]["one_day_alignment_descriptors_not_trades"]["1"]["three_way_aligned_bars"],206)
        self.assertFalse(r["fabio"]["models"]["aggressive_scalping"]["eligible_for_pnl_backtest"])
    def test_never_authorizes_live(self):
        f,b,i=self.fixture(); r=build_gate(f,b,i)
        self.assertFalse(r["live_authorized"]); self.assertTrue(r["real_money_disabled"])

    def test_profile_framing_measurements_do_not_authorize_bias(self):
        f,b,i=self.fixture()
        pf={"observed_sessions":1,"next_session_context":{
            "status":"insufficient_prior_sessions_for_migration",
            "composite_profile":{"session_count":1}}}
        r=build_gate(f,b,i,profile_framing=pf)
        framing=r["fabio"]["profile_framing"]
        self.assertTrue(framing["measurement_module_available"])
        self.assertEqual(framing["observed_profile_sessions"],1)
        self.assertFalse(framing["multi_session_migration_available"])
        self.assertFalse(framing["automated_bias"])
        self.assertFalse(framing["trade_signal_generated"])
        self.assertFalse(r["fabio"]["models"]["profile_framing_ivb"]["eligible_for_pnl_backtest"])

    def test_invalid_report_types(self):
        with self.assertRaises(TypeError): build_gate([],{}, {})
if __name__=="__main__":unittest.main()

