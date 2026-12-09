import json
import unittest
from datetime import datetime, timedelta
from fede_2026_asia_pm_coverage import (
    build, build_inventory, index_minutes, coverage, OUTPUT, SYMBOLS, NY,
)

class AsiaPMCoverageTests(unittest.TestCase):
    def test_real_sample_reproducible(self):
        r=build()
        self.assertEqual(r,json.loads(OUTPUT.read_text(encoding="utf-8")))
        self.assertEqual((r["summary"]["dates"],r["summary"]["all_three_complete"]),(132,132))
        self.assertEqual(r["events"][0]["research_trading_date"],"2026-05-26")
        self.assertEqual(r["events"][-1]["research_trading_date"],"2026-11-25")
        for s,v in r["summary"]["by_symbol"].items():
            self.assertEqual(v["preparation_complete"],132)
            self.assertEqual(v["operating_complete"],132)
            self.assertEqual(v["open_15m_complete"],132)
            self.assertEqual(v["open_1h_complete"],125 if s=="ES" else 132)
            self.assertEqual(v["open_current_session_4h_complete"],0)
            self.assertEqual(v["previous_observed_4h_candidate_complete"],128)
        for e in r["events"]:
            self.assertIsNone(e["manual_htf_direction"])
            self.assertFalse(e["execution_authorized"])
            for v in e["symbols"].values():
                for context,cutoff in (("context_at_preparation",e["preparation_et"]),("context_at_open",e["open_et"])):
                    for cell in v[context].values():
                        bar=cell["last_completed_current_session_bucket"]
                        if bar:
                            self.assertLessEqual(datetime.fromisoformat(bar["end_et"]),datetime.fromisoformat(cutoff))
                prior=v["previous_observed_session_10_14_4h_candidate"]
                if prior:
                    self.assertLess(datetime.fromisoformat(prior["end_et"]),datetime.fromisoformat(e["preparation_et"]))
        for k in ("raw_prices_published","htf_trend_adjudicated","calendar_validated","pipeline_migrated"):
            self.assertFalse(r[k])
        self.assertEqual((r["signals"],r["backtest_trades"]),(0,0))

    def test_missing_minute_cannot_be_filled_by_next_session(self):
        a=datetime(2026,8,2,19,45,tzinfo=NY)
        values=[(a+timedelta(minutes=i)).isoformat() for i in range(106) if i!=20]
        idx=index_minutes(values)
        r=build_inventory({s:idx for s in SYMBOLS})[0]
        self.assertEqual(r["research_trading_date"],"2026-08-03")
        self.assertEqual(r["ny_evening_date"],"2026-08-02")
        self.assertFalse(r["complete_all_three"])
        self.assertEqual(r["symbols"]["MNQ"]["operating"]["observed_minutes"],89)
        self.assertEqual(r["symbols"]["MNQ"]["preparation"]["observed_minutes"],15)
        self.assertIsNone(r["symbols"]["MNQ"]["context_at_open"]["240"]["last_completed_current_session_bucket"])

    def test_dst_utc_date_and_half_open_boundary(self):
        for local in (datetime(2026,8,2,20,tzinfo=NY),datetime(2026,12,6,20,tzinfo=NY)):
            idx=index_minutes((local+timedelta(minutes=i)).isoformat() for i in range(91))
            self.assertEqual(coverage(idx,local,90)["observed_minutes"],90)
            self.assertTrue(coverage(idx,local,90)["complete"])

    def test_reject_duplicate_naive_and_off_minute(self):
        for bad in (["2026-08-03T00:00:00+00:00","2026-08-02T20:00:00-04:00"],
                    ["2026-08-03T00:00:00"],["2026-08-03T00:00:01+00:00"]):
            with self.assertRaises(ValueError):
                index_minutes(bad)
