import json
import unittest
from datetime import datetime, timedelta, timezone
from fede_2026_asia_pm_smt_swings import build, PUBLIC, interval_events, scanner_bars
from fede_smt_pivot_audit import scan_aligned_segment

ORIGIN=datetime(2026,8,2,22,tzinfo=timezone.utc)
def event(minute,side="high"):
    return {"available_at_utc":(ORIGIN+timedelta(minutes=minute)).isoformat(),
        "pivot_side":side,"swept_market":"NQ",
        "nq_reference_pivot_utc":ORIGIN.isoformat(),
        "es_reference_pivot_utc":ORIGIN.isoformat(),
        "reference_pivot_time_gap_minutes":0}

class AsiaPMSwingSmtTests(unittest.TestCase):
    def test_real_inventory_reproducible(self):
        r,detail=build()
        self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual(r["dates"],132)
        self.assertEqual(r["association_sensitivity"],{"associations":1174,
            "any_prior":1028,"all_prior":0,"all_unavailable":58,"mixed_prior":1028,
            "same_only_any_no_prior":15,"none_observed_all":73})
        self.assertEqual([x.get("prior",0) for x in r["configuration_counts"].values()],
            [967,937,863,523,490,286,106,23,0])
        for x in r["configuration_counts"].values():
            self.assertEqual(x["complete_dates"],125)
            self.assertEqual(sum(x.get(k,0) for k in ("prior","same_only","not_observed","unavailable")),1174)
            self.assertLessEqual(x["exact_pivot_time_prior"],x["within_one_tf_prior"])
            self.assertLessEqual(x["within_one_tf_prior"],x.get("prior",0))
        for day in detail:
            for c in day["configurations"]:
                for row in c["records"]:
                    for x in row["pairs"]:
                        for e in x["matched"]:
                            self.assertLessEqual(row["penetration"],e["available_minute"])
                            self.assertLessEqual(e["available_minute"],x["decision"])
                            self.assertEqual(e["strictly_before_decision"],e["available_minute"]<x["decision"])
        for k in ("pivot_matching_adjudicated","direction_adjudicated","objective_expiry_adjudicated",
                  "definitive_2026_smt_confirmed","raw_prices_published"):
            self.assertFalse(r[k])
        self.assertEqual((r["signals"],r["backtest_trades"]),(0,0))

    def test_interval_filter_and_equal_timestamp(self):
        events=[event(119),event(120),event(124,"low"),event(125),event(126)]
        found=interval_events(events,ORIGIN,120,125,1)
        self.assertEqual([e["available_minute"] for e in found],[120,125])
        self.assertEqual([e["strictly_before_decision"] for e in found],[True,False])
        self.assertEqual(found,interval_events(events[:-1],ORIGIN,120,125,1))
        with self.assertRaises(ValueError):
            interval_events(events,ORIGIN,130,125,1)

    def test_scanner_prefix_invariance(self):
        def bars(highs):
            return [{"timestamp":ORIGIN+timedelta(minutes=i),"open":99,
                     "close":99,"high":h,"low":98} for i,h in enumerate(highs)]
        nq=bars([100,101,103,101,100,104,100,105,100,104,100])
        es=bars([100,101,103,101,100,102,100,105,100,104,100])
        a,b=scanner_bars(nq,1),scanner_bars(es,1)
        full=scan_aligned_segment(a,b,1,2,2,"fixture")["events"]
        self.assertTrue(full)
        for cut in range(5,len(a)+1):
            partial=scan_aligned_segment(a[:cut],b[:cut],1,2,2,"fixture")["events"]
            self.assertEqual(partial,[e for e in full if datetime.fromisoformat(e["available_at_utc"])<=ORIGIN+timedelta(minutes=cut)])
