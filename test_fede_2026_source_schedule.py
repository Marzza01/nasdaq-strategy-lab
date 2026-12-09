import json
import unittest
from datetime import datetime
from fede_2026_source_schedule import review_source_schedule
from fede_2026_session_migration_audit import build, OUTPUT
from fede_2026_rules import authorized_strategy_window

class SourceScheduleTests(unittest.TestCase):
    def check(self, ts, window, phase):
        r=review_source_schedule(datetime.fromisoformat(ts))
        self.assertEqual((r["source_window"],r["phase"]),(window,phase))
        for key in ("execution_authorized","backtest_authorized","trading_date_adjudicated"):
            self.assertFalse(r[key])
    def test_evening_and_morning_boundaries(self):
        for clock,window,phase in [
            ("19:44:59",None,"outside"),("19:45:00","asia_pm_2000_2130","preparation"),
            ("20:00:00","asia_pm_2000_2130","operating_window"),("21:29:59","asia_pm_2000_2130","operating_window"),
            ("21:30:00",None,"outside"),("09:15:00","ny_am_0930_1100","preparation"),
            ("09:30:00","ny_am_0930_1100","operating_window"),("11:00:00",None,"outside"),
            ("08:00:00",None,"outside")]:
            self.check("2026-12-08T"+clock+"-05:00",window,phase)
    def test_dst_and_date_rollover(self):
        self.check("2026-08-20T00:00:00+00:00","asia_pm_2000_2130","operating_window")
        r=review_source_schedule(datetime.fromisoformat("2026-12-09T01:00:00+00:00"))
        self.assertEqual(r["ny_calendar_date"],"2026-12-08")
        self.assertEqual(r["source_window"],"asia_pm_2000_2130")
    def test_no_naive_time(self):
        with self.assertRaises(ValueError):
            review_source_schedule(datetime(2026,12,8,20))
    def test_legacy_gate_unchanged(self):
        for ts in ("2026-12-08T08:30:00-05:00","2026-12-08T20:30:00-05:00"):
            self.assertIsNone(authorized_strategy_window(datetime.fromisoformat(ts)))
    def test_impact_reproducible(self):
        r=build()
        self.assertEqual(r,json.loads(OUTPUT.read_text(encoding="utf-8")))
        self.assertEqual([(x["rows"],x["legacy_am_asia_rows"]) for x in r["tables"]],[(423,167),(7,1),(264,132)])
        self.assertFalse(r["legacy_rows_relabelled"])
        self.assertFalse(r["evening_pipeline_migrated"])
        self.assertFalse(r["historical_daily_bias_promoted_to_2026"])
