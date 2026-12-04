import json
import unittest
import pandas as pd
from fabio_range40_effort_review import build, OUT as RANGE
from fede_smt_event_context_review import context, OUT as SMT
from fabio_candle_profile_context_review import review, OUT as CANDLE


class ReviewTests(unittest.TestCase):
    def test_range_conservation_and_truncation(self):
        t=pd.date_range("2026-11-09 14:30",periods=6,freq="s",tz="UTC")
        x=pd.DataFrame(dict(ts=t,price=[100.,105.,111.,112.,102.,120.],volume=[2,3,4,1,2,8],
            bid_sz=[2,0,4,0,2,0],ask_sz=[0,3,0,1,0,8],trade_count=[1]*6,symbol=["NQZ6"]*6))
        start=t[0];cut=t[-1]
        r=build(x,start,cut)
        self.assertEqual(len(r),2)
        self.assertEqual(r[0]["span_ticks"],44)
        self.assertEqual(r[0]["overshoot_ticks"],4)
        self.assertEqual(r[0]["volume"],9)
        self.assertEqual(r[1]["volume"],3)
        self.assertEqual(sum(a["volume"] for a in r),12)
        self.assertEqual(r,build(x.iloc[:5],start,cut))
        early=build(x,start,t[2])
        self.assertFalse(early[-1]["complete"])
        self.assertIsNone(early[-1]["available_et"])
        self.assertFalse(any(a["eligible_for_trade_signal"] for a in r))

    def test_range_rejects_invalid_sizes(self):
        x=pd.DataFrame(dict(ts=pd.date_range("2026-11-09",periods=1,tz="UTC"),price=[100.],volume=[1.5],bid_sz=[1.5],ask_sz=[0],trade_count=[1],symbol=["NQZ6"]))
        with self.assertRaises(ValueError):
            build(x,"2026-11-09T00:00Z","2026-11-09T00:01Z")

    def test_smt_uses_closed_common_bars(self):
        t=pd.date_range("2026-10-07 13:00",periods=6,freq="min",tz="UTC")
        x=pd.DataFrame(dict(timestamp_utc=t,trading_date=["2026-10-07"]*6,
            nq_open=[100.]*6,nq_high=[101.,103.,101.,104.,102.,999.],nq_low=[99.]*6,nq_close=[100.]*6,
            es_open=[100.]*6,es_high=[101.,103.,101.,102.,102.,999.],es_low=[99.]*6,es_close=[100.]*6))
        e=dict(event_id="test",trading_date="2026-10-07",penetration_available_at_et=t[3].isoformat(),ifvg_available_at_et=t[5].isoformat())
        r=context(x,e,1,1)
        self.assertEqual(r["common_closed_bars"],5)
        self.assertEqual(r,context(x.iloc[:5],e,1,1))
        self.assertEqual(len(r["events_between_penetration_and_decision"]),1)
        self.assertEqual(r["events_between_penetration_and_decision"][0]["swept_market"],"NQ")
        self.assertIsNone(r["manual_smt_direction"])

    def test_candle_separate_poc_and_no_cross_gap(self):
        t=pd.to_datetime(["2026-11-09T14:30Z","2026-11-09T14:31Z","2026-11-09T14:33Z"],utc=True)
        x=pd.DataFrame(dict(bucket=t,available_at=t+pd.Timedelta(minutes=1),date=["2026-11-09"]*3,
          open=[100,101,102],high=[104,105,106],low=[99,100,101],close=[101,104,105],
          val=[100,101,102],vah=[104,105,106],poc=[104,102,103],delta=[1,2,3],complete_minute_coverage=[True]*3))
        r=review(x,1)
        self.assertEqual(len(r),1)
        self.assertTrue(r[0]["area_poc_opposite"])
        self.assertTrue(r[0]["area_candle_delta_agree"])
        self.assertFalse(r[0]["strict_all_agree"])
        self.assertEqual(r,review(x.iloc[:2],1))
        x["complete_minute_coverage"]="False"
        with self.assertRaises(ValueError):review(x,1)

    def test_real_archives(self):
        r=json.loads(RANGE.read_text())
        self.assertEqual(r["summary"]["completed"],1710)
        self.assertEqual(sum(x["volume"] for x in r["rows"]),526348)
        self.assertEqual(sum(x["delta"] for x in r["rows"]),-1302)
        self.assertTrue(all(x["nasdaq_effort"] is None for x in r["rows"]))
        s=json.loads(SMT.read_text())
        self.assertEqual(s["summary"]["rows"],63)
        self.assertEqual(s["summary"]["rows_with_interval_event"],29)
        for a in s["rows"]:
            for e in a["events_between_penetration_and_decision"]:
                self.assertLessEqual(pd.Timestamp(a["penetration"]),pd.Timestamp(e["available_at_utc"]))
                self.assertLessEqual(pd.Timestamp(e["available_at_utc"]),pd.Timestamp(a["decision"]))
        c=json.loads(CANDLE.read_text())
        self.assertEqual([a["summary"]["comparable_pairs"] for a in c],[389,77])
        self.assertEqual([a["summary"]["area_poc_opposite"] for a in c],[9,1])
