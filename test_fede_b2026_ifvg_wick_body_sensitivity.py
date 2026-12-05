import unittest
import pandas as pd

from fede_b2026_ifvg_wick_body_sensitivity import analyze_variant


class IfvgWickBodySensitivityTests(unittest.TestCase):
    def row(self, direction):
        return {
            "event_id": "synthetic",
            "trading_date": "2026-01-02",
            "candidate_trade_direction": direction,
            "ifvg_timeframe_minutes": 1,
            "fvg_lower": 100.0,
            "fvg_upper": 101.0,
            "fvg_created_available_at_et": "2026-01-02T09:02:00-05:00",
            "penetration_available_at_et": "2026-01-02T09:02:00-05:00",
            "reclaim_available_at_et": "2026-01-02T09:05:00-05:00",
            "ifvg_available_at_et": "2026-01-02T09:04:00-05:00",
        }

    def bars(self, direction):
        if direction == "short":
            rows = [
                {"trading_date":"2026-01-02","bar_start":"2026-01-02T09:02:00-05:00","bar_end":"2026-01-02T09:03:00-05:00","open":101.0,"high":101.5,"low":99.5,"close":100.5},
                {"trading_date":"2026-01-02","bar_start":"2026-01-02T09:03:00-05:00","bar_end":"2026-01-02T09:04:00-05:00","open":100.5,"high":100.8,"low":98.5,"close":99.5},
            ]
        else:
            rows = [
                {"trading_date":"2026-01-02","bar_start":"2026-01-02T09:02:00-05:00","bar_end":"2026-01-02T09:03:00-05:00","open":100.5,"high":101.5,"low":100.2,"close":100.8},
                {"trading_date":"2026-01-02","bar_start":"2026-01-02T09:03:00-05:00","bar_end":"2026-01-02T09:04:00-05:00","open":100.8,"high":102.0,"low":100.6,"close":101.5},
            ]
        frame=pd.DataFrame(rows)
        frame["bar_start"]=pd.to_datetime(frame["bar_start"])
        frame["bar_end"]=pd.to_datetime(frame["bar_end"])
        return frame

    def test_short_wick_only_penetration_precedes_body_close(self):
        result=analyze_variant(self.row("short"),self.bars("short"))
        self.assertEqual(result["first_wick_cross_available_at_et"],"2026-01-02T09:03:00-05:00")
        self.assertEqual(result["first_body_close_available_at_et"],"2026-01-02T09:04:00-05:00")
        self.assertEqual(result["wick_only_bars_before_body_close"],1)
        self.assertEqual(result["wick_to_body_delay_minutes"],1.0)
        self.assertEqual(result["first_wick_cross_vs_penetration"],"after_penetration")
        self.assertEqual(result["first_wick_cross_vs_reclaim"],"before_reclaim")
        self.assertFalse(result["wick_and_body_same_bar"])

    def test_long_wick_only_penetration_precedes_body_close(self):
        result=analyze_variant(self.row("long"),self.bars("long"))
        self.assertEqual(result["first_wick_cross_available_at_et"],"2026-01-02T09:03:00-05:00")
        self.assertEqual(result["first_body_close_available_at_et"],"2026-01-02T09:04:00-05:00")
        self.assertEqual(result["wick_only_bars_before_body_close"],1)
        self.assertEqual(result["first_wick_cross_vs_penetration"],"after_penetration")
        self.assertEqual(result["first_wick_cross_vs_reclaim"],"before_reclaim")
        self.assertFalse(result["wick_and_body_same_bar"])

    def test_first_wick_cross_can_precede_penetration(self):
        row=self.row("short")
        row["penetration_available_at_et"]="2026-01-02T09:04:00-05:00"
        row["reclaim_available_at_et"]="2026-01-02T09:05:00-05:00"
        result=analyze_variant(row,self.bars("short"))
        self.assertEqual(result["first_wick_cross_vs_penetration"],"before_penetration")
        self.assertEqual(result["first_wick_cross_vs_reclaim"],"before_reclaim")

    def test_first_wick_cross_can_be_same_bar_as_penetration(self):
        row=self.row("short")
        row["penetration_available_at_et"]="2026-01-02T09:03:00-05:00"
        result=analyze_variant(row,self.bars("short"))
        self.assertEqual(result["first_wick_cross_vs_penetration"],"same_availability_as_penetration")
        self.assertEqual(result["first_wick_cross_vs_reclaim"],"before_reclaim")

    def test_fvg_boundary_touch_without_cross_is_not_wick_penetration(self):
        row=self.row("short")
        bars=self.bars("short")
        bars.loc[0,"low"]=100.0
        bars.loc[0,"close"]=100.5
        result=analyze_variant(row,bars)
        self.assertEqual(result["first_wick_cross_available_at_et"],"2026-01-02T09:04:00-05:00")
        self.assertTrue(result["wick_and_body_same_bar"])

    def test_missing_body_close_fails_closed(self):
        row=self.row("short")
        bars=self.bars("short").iloc[[0]].copy()
        with self.assertRaisesRegex(ValueError,"no body-close inversion"):
            analyze_variant(row,bars)

if __name__=="__main__":
    unittest.main()
