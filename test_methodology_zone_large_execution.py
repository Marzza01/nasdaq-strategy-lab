import json
import unittest
import pandas as pd
from fede_zone_anchor_review import review as zone_review, OUT as ZONES
from fabio_large_execution_review import review as large_review, OUT as LARGE


def zone_fixture():
    i=pd.date_range("2026-10-07 13:00",periods=5,freq="min",tz="UTC")
    return pd.DataFrame(dict(open=[110.,107.,104.,99.,999.],
        high=[111.,108.,108.,105.,1000.],low=[105.,103.,98.,98.,998.],
        close=[106.,104.,99.,104.,999.]),index=i)


class ZoneLargeTests(unittest.TestCase):
    def test_zone_freeze_and_later_retest(self):
        b=zone_fixture()
        r=zone_review(b,1,1,"2026-10-07T13:02:00Z","2026-10-07T13:04:00Z")
        self.assertEqual(r["series_candles"],2)
        self.assertEqual(r["candidate_available"],"2026-10-07T13:02:00+00:00")
        self.assertEqual(r["anchor_checks"]["first_opposite_open"]["level"],110)
        self.assertIsNone(r["anchor_checks"]["last_opposite_close"]["first_close_beyond_available"])
        z=r["zones"]["last_full"]
        self.assertEqual(z["first_strict_opposite_close_available"],"2026-10-07T13:03:00+00:00")
        self.assertEqual(z["first_later_overlap_available"],"2026-10-07T13:04:00+00:00")
        self.assertEqual(r,zone_review(b.iloc[:4],1,1,"2026-10-07T13:02:00Z","2026-10-07T13:04:00Z"))
        earlier=zone_review(b,1,1,"2026-10-07T13:02:00Z","2026-10-07T13:03:00Z")
        self.assertIsNone(earlier["zones"]["last_full"]["first_later_overlap_available"])
        self.assertFalse(r["eligible_for_trade_signal"])

    def test_zone_no_cross_gap_series(self):
        b=zone_fixture().drop(index=zone_fixture().index[0])
        r=zone_review(b,1,1,"2026-10-07T13:02:00Z","2026-10-07T13:04:00Z")
        self.assertEqual(r["series_candles"],1)
        self.assertIsNone(zone_review(b,1,1,"2026-10-07T13:01:00Z","2026-10-07T13:04:00Z"))
        with self.assertRaises(ValueError):
            zone_review(b,1,1,"2026-10-07T13:05:00Z","2026-10-07T13:04:00Z")

    def test_large_half_open_and_inclusive_threshold(self):
        ts=pd.date_range("2026-11-09 14:30",periods=4,freq="min",tz="UTC")
        x=pd.DataFrame(dict(ts=ts,price=[100.,101.,102.,103.],volume=[19,20,30,100],
            bid_sz=[19,0,30,0],ask_sz=[0,20,0,100],trade_count=[1]*4,symbol=["NQZ6"]*4))
        args=("2026-11-09T14:30:00Z","2026-11-09T14:33:00Z")
        r=large_review(x,*args,20)
        self.assertEqual(r["selected"],dict(records=2,volume=50,bid=30,ask=20,delta=-10))
        self.assertEqual(r,large_review(x.iloc[:3],*args,20))
        self.assertEqual(large_review(x,*args,30)["selected"]["records"],1)
        self.assertIsNone(r["proprietary_big_trades"])
        self.assertFalse(r["eligible_for_trade_signal"])

    def test_large_rejects_ambiguous_prints(self):
        ts=pd.date_range("2026-11-09 14:30",periods=2,freq="min",tz="UTC")
        x=pd.DataFrame(dict(ts=ts,price=[100.,101.],volume=[20,30],
            bid_sz=[20,0],ask_sz=[0,30],trade_count=[1,2],symbol=["NQZ6"]*2))
        with self.assertRaises(ValueError):
            large_review(x,"2026-11-09T14:30:00Z","2026-11-09T14:32:00Z",20)
        x["trade_count"]=1
        x["volume"]=[20.5,30.]
        x["bid_sz"]=[20.5,0.]
        with self.assertRaises(ValueError):
            large_review(x,"2026-11-09T14:30:00Z","2026-11-09T14:32:00Z",20)

    def test_real_archives(self):
        r=json.loads(ZONES.read_text())
        self.assertEqual(len(r),14)
        self.assertEqual(sum(len(x["zones"]) for x in r),42)
        self.assertEqual(sum(len({v["first_postfreeze_close_beyond_available"] for v in x["anchor_checks"].values() if v is not None})>1 for x in r),8)
        self.assertEqual(sum(bool(v["first_later_overlap_available"]) for x in r for v in x["zones"].values()),30)
        self.assertTrue(all(x["manual_ob"] is None and x["manual_breaker"] is None and x["manual_cisd"] is None for x in r))
        a=json.loads(LARGE.read_text())
        self.assertEqual([x["selected"]["records"] for x in a],[142,55])
        self.assertEqual([x["selected"]["volume"] for x in a],[4864,2825])
        self.assertTrue(all(x["total"]["volume"]==526348 and x["proprietary_big_trades"] is None for x in a))
