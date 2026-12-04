import unittest

import pandas as pd

from fede_b2026_daily_fvg_inventory import (
    build_daily_fvg_inventory,
    detect_daily_fvgs,
)


class DailyFVGInventoryTests(unittest.TestCase):
    def _bars(self, highs, lows):
        rows=[]
        for i,(high,low) in enumerate(zip(highs,lows)):
            rows.append({
                "trading_date":f"2026-01-0{i+1}",
                "timestamp":f"2026-01-0{i+1}T18:00:00-05:00",
                "bucket_end":f"2026-01-0{i+1}T17:00:00-05:00",
                "open":(high+low)/2,
                "high":high,
                "low":low,
                "close":(high+low)/2,
                "complete":True,
                "timeframe_minutes":1380,
                "bar_count":1380,
            })
        return pd.DataFrame(rows)

    def test_three_candle_bullish_and_bearish_fvg_geometry(self):
        bullish=detect_daily_fvgs(self._bars([100,108,112],[90,95,105]),"MNQ","fixture.parquet")
        self.assertEqual(len(bullish),1)
        self.assertEqual(bullish.iloc[0].direction,"bullish")
        self.assertEqual(bullish.iloc[0].lower,100)
        self.assertEqual(bullish.iloc[0].upper,105)
        bearish=detect_daily_fvgs(self._bars([110,105,95],[100,96,90]),"MNQ","fixture.parquet")
        self.assertEqual(len(bearish),1)
        self.assertEqual(bearish.iloc[0].direction,"bearish")
        self.assertEqual(bearish.iloc[0].lower,95)
        self.assertEqual(bearish.iloc[0].upper,100)

    def test_overlapping_three_candle_bars_do_not_create_fvg(self):
        result=detect_daily_fvgs(self._bars([100,108,105],[90,95,92]),"MNQ","fixture.parquet")
        self.assertTrue(result.empty)

    def test_full_daily_inventory_has_expected_symbol_and_direction_counts(self):
        inventory,context,event_summary,summary=build_daily_fvg_inventory()
        self.assertEqual(len(inventory),88)
        self.assertEqual(inventory.symbol.value_counts().to_dict(),{"MNQ":32,"NQ":31,"ES":25})
        self.assertEqual(summary["source_symbols"]["MNQ"],{"candidate_count":32,"bullish_count":15,"bearish_count":17})
        self.assertEqual(summary["source_symbols"]["NQ"],{"candidate_count":31,"bullish_count":15,"bearish_count":16})
        self.assertEqual(summary["source_symbols"]["ES"],{"candidate_count":25,"bullish_count":13,"bearish_count":12})
        self.assertEqual(summary["source_session_coverage"]["MNQ"],{"daily_rows":132,"complete_sessions":132,"incomplete_sessions":0})
        self.assertEqual(summary["source_session_coverage"]["NQ"],{"daily_rows":132,"complete_sessions":131,"incomplete_sessions":1})
        self.assertEqual(summary["source_session_coverage"]["ES"],{"daily_rows":132,"complete_sessions":125,"incomplete_sessions":7})
        self.assertEqual(len(event_summary),6)
        self.assertEqual(len(context),242)

    def test_event_context_is_causal_and_manual_fields_stay_blank(self):
        inventory,context,event_summary,summary=build_daily_fvg_inventory()
        formed=pd.to_datetime(context.formed_at_et,utc=True)
        decisions=pd.to_datetime(context.decision_et,utc=True)
        self.assertTrue((formed<=decisions).all())
        self.assertTrue(context.formed_before_event_decision.all())
        for field in ("manual_selected_for_event","source_frame_reference","source_audio_timestamp","reviewer_rationale"):
            self.assertTrue(context[field].eq("").all(),field)
        self.assertTrue(context.review_status.eq("pending_original_chart_review").all())
        self.assertEqual(summary["manual_relevance_selections"],0)
        self.assertEqual(summary["manual_source_chart_adjudications"],0)
        self.assertEqual(summary["trade_signals"],0)
        self.assertEqual(summary["backtest_trades"],0)

    def test_june_third_zero_mnq_candidates_is_explicitly_sample_truncated(self):
        _,_,event_summary,summary=build_daily_fvg_inventory()
        row=event_summary.loc[event_summary.trading_date.eq("2026-06-03")].iloc[0]
        self.assertEqual(row.candidate_daily_fvg_count_mnq,0)
        self.assertEqual(row.candidate_daily_fvg_count_nq,0)
        self.assertEqual(row.candidate_daily_fvg_count_es,1)
        self.assertTrue(bool(row.sample_history_truncated_before_start))
        self.assertEqual(summary["sample_history_start"],"2026-05-26")
        self.assertFalse(summary["sample_history_complete"])

    def test_incomplete_session_breaks_three_bar_sequence_without_bridging(self):
        bars=self._bars([100,108,112],[90,95,105])
        bars.loc[2,"complete"]=False
        bars["expected_bar_count"]=1380
        bars["bar_count"]=1380
        with self.assertRaisesRegex(ValueError,"complete flag disagrees"):
            detect_daily_fvgs(bars,"MNQ","fixture.parquet")
        bars.loc[2,"bar_count"]=1379
        bars.loc[2,"expected_bar_count"]=1380
        result=detect_daily_fvgs(bars,"MNQ","fixture.parquet")
        self.assertTrue(result.empty)

    def test_complete_early_close_session_is_allowed(self):
        bars=self._bars([100,108,112],[90,95,105])
        bars["expected_bar_count"]=[1380,1380,1140]
        bars["bar_count"]=[1380,1380,1140]
        result=detect_daily_fvgs(bars,"MNQ","fixture.parquet")
        self.assertEqual(len(result),1)

    def test_wrong_daily_timeframe_fails_closed(self):
        bars=self._bars([100,108,112],[90,95,105])
        bars.loc[2,"timeframe_minutes"]=1440
        with self.assertRaisesRegex(ValueError,"1380-minute"):
            detect_daily_fvgs(bars,"MNQ","fixture.parquet")


if __name__ == "__main__":
    unittest.main()
