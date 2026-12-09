import json
import unittest
from datetime import datetime, timezone, timedelta
from fede_2026_asia_pm_candidates import (
    build, PUBLIC, PRIVATE, aggregate, first_reclaim, inspect_day, contiguous,
    OPEN, END,
)

def bar(i,o=99,h=100,l=98,c=99):
    return {"timestamp":datetime(2026,8,2,22,tzinfo=timezone.utc)+timedelta(minutes=i),
            "open":o,"high":h,"low":l,"close":c}

class AsiaPMCandidatesTests(unittest.TestCase):
    def test_report_reproducible(self):
        r,details=build()
        self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual(r["observed_dates"],132)
        self.assertEqual(r["counts"]["complete_prefix_dates"],132)
        self.assertEqual(r["counts"]["prior_full_session_available_dates"],128)
        self.assertEqual(r["counts"]["level_references"],520)
        self.assertEqual(r["counts"]["window_reclaims"],152)
        self.assertEqual(r["counts"]["pairs"],1174)
        self.assertEqual(r["counts"]["same_availability_pairs"],35)
        self.assertEqual(r["counts"]["distinct_paired_inversions"],1065)
        self.assertEqual(r["counts"]["distinct_directional_penetration_reclaim_clocks"],151)
        self.assertEqual(r["pairs_by_timeframe"],{"1":949,"5":181,"15":44})
        self.assertEqual((r["signals"],r["backtest_trades"]),(0,0))
        self.assertFalse(r["source_rules_adjudicated"])
        for e in details:
            self.assertFalse(e["execution_authorized"])
            for l in e["levels"]:
                self.assertFalse(l["source_confirmed"])
                if l["penetration"] is not None:
                    self.assertGreaterEqual(l["penetration"],l["available_minute"])
                for pair in l["pairs"]:
                    self.assertLess(pair["created_available_minute"],pair["inverted_available_minute"])
                    self.assertLess(pair["inverted_available_minute"],END)
                    self.assertGreaterEqual(pair["inverted_available_minute"],l["reclaim"]+1)

    def test_no_retroactive_level_or_gap_open(self):
        bars=[bar(0,99,102,98,99),bar(1,102,103,101,102),bar(2,102,103,99,99)]
        self.assertEqual(first_reclaim(bars,100,1,0)["reclaim"],0)
        self.assertIsNone(first_reclaim(bars,100,1,1)["penetration"])

    def test_strict_reclaim_after_outside_close(self):
        bars=[bar(0,99,102,98,101),bar(1,101,102,100,100),bar(2,100,101,98,99)]
        r=first_reclaim(bars,100,1,0)
        self.assertEqual((r["penetration"],r["reclaim"]),(0,2))
        self.assertTrue(r["outside_close_before_reclaim"])
        self.assertFalse(r["same_bar"])

    def test_last_bar_close_is_outside(self):
        bars=[bar(i) for i in range(END)]
        bars[-1]=bar(END-1,99,102,98,99)
        result=inspect_day(bars,None)
        high=result[0]
        self.assertEqual(high["reclaim"],END-1)
        self.assertFalse(high["reclaim_in_source_window"])
        self.assertEqual(high["pairs"],[])

    def test_missing_minute_and_future_prior_rejected(self):
        with self.assertRaisesRegex(ValueError,"Noncontiguous"):
            aggregate([bar(0),bar(2)],1)
        self.assertIsNone(contiguous({bar(0)["timestamp"]:bar(0)},bar(0)["timestamp"],2))
        with self.assertRaisesRegex(ValueError,"Future"):
            inspect_day([bar(i) for i in range(END)],[bar(i) for i in range(1380)])

    def test_prior_reclaim_not_reused(self):
        bars=[bar(i) for i in range(END)]
        bars[3]=bar(3,99,102,98,99)
        bars[130]=bar(130,99,102,98,99)
        r=first_reclaim(bars,100,1,0)
        self.assertEqual(r["reclaim"],3)
