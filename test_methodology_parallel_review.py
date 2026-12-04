import json
import unittest
import pandas as pd
from fabio_opening_range_review import opening_review, OUT as OPENING
from fabio_framing_reference_review import framing_reference, OUT as FRAMING
from fede_structure_range_review import range_review, OUT as STRUCTURE


def ticks(start,n):
    t=pd.date_range(start,periods=n,freq="min",tz="UTC")
    return pd.DataFrame(dict(ts=t,price=[100.+i/4 for i in range(n)],
        volume=[2]*n,bid_sz=[0]*n,ask_sz=[2]*n,trade_count=[1]*n,symbol=["NQZ6"]*n))


class ParallelReviewTests(unittest.TestCase):
    def test_opening_excludes_future_and_end_boundary(self):
        r=ticks("2026-11-09 14:30",17)
        a=opening_review(r,"2026-11-09",15,"2026-11-09T14:45:00Z")
        b=opening_review(r,"2026-11-09",15,"2026-11-09T14:47:00Z")
        self.assertEqual((a["high"],a["volume"]),(103.5,30))
        self.assertIsNone(a["first_print_above_et"])
        self.assertEqual(b["first_print_above_et"],"2026-11-09T09:45:00-05:00")
        self.assertEqual(b["first_minute_close_above_et"],"2026-11-09T09:46:00-05:00")
        for k in ("high","low","mid","volume","delta","poc","val","vah"):
            self.assertEqual(a[k],b[k])
        self.assertIsNone(b["ivb_bias"])
        self.assertFalse(b["eligible_for_trade_signal"])

    def test_opening_rejects_incomplete_and_early(self):
        r=ticks("2026-11-09 14:30",17)
        with self.assertRaises(ValueError):
            opening_review(r,"2026-11-09",15,"2026-11-09T14:44:00Z")
        with self.assertRaises(ValueError):
            opening_review(r.drop(index=5),"2026-11-09",15,"2026-11-09T14:47:00Z")
        with self.assertRaises(ValueError):
            opening_review(r.iloc[:0],"2026-11-09",15,"2026-11-09T14:45:00Z")

    def test_structure_uses_confirmed_anchors_and_closed_bars(self):
        i=pd.date_range("2026-10-07 13:00",periods=5,freq="min",tz="UTC")
        b=pd.DataFrame(dict(high=[105,111,111,103,999],low=[101,105,108,99,999],close=[104,109,111,100,999]),index=i)
        lo=dict(price=100,pivot_et="2026-10-07T12:00:00Z",available_et="2026-10-07T13:00:00Z")
        hi=dict(price=110,pivot_et="2026-10-07T12:10:00Z",available_et="2026-10-07T13:00:00Z")
        a=range_review(b,lo,hi,"2026-10-07T13:02:00Z","2026-10-07T13:04:00Z")
        self.assertIsNotNone(a["pre"]["first_high_excursion_available"])
        self.assertIsNone(a["pre"]["first_close_above_available"])
        self.assertEqual(a["post"]["first_close_above_available"],"2026-10-07T13:03:00+00:00")
        self.assertEqual(a["post"]["last_close_location"],"inside_or_at")
        self.assertEqual(a,range_review(b.iloc[:4],lo,hi,"2026-10-07T13:02:00Z","2026-10-07T13:04:00Z"))
        with self.assertRaises(ValueError):
            range_review(b,lo,{**hi,"available_et":"2026-10-07T13:03:00Z"},"2026-10-07T13:02:00Z","2026-10-07T13:04:00Z")

    def test_framing_requires_explicit_prior_complete_sessions(self):
        a=ticks("2026-11-09 14:30",390)
        b=ticks("2026-11-10 14:30",390)
        raw=pd.concat([a,b],ignore_index=True)
        r=framing_reference(raw,"2026-11-10",["2026-11-09"])
        self.assertEqual(r,framing_reference(a,"2026-11-10",["2026-11-09"]))
        self.assertEqual(r["status"],"one_prior_profile_only")
        self.assertIsNone(r["composite"])
        with self.assertRaises(ValueError):
            framing_reference(a.iloc[:-1],"2026-11-10",["2026-11-09"])
        with self.assertRaises(ValueError):
            framing_reference(raw,"2026-11-10",["2026-11-10"])
        with self.assertRaises(ValueError):
            framing_reference(a,"2026-11-10",["2026-11-09"],True)
        r=framing_reference(raw,"2026-11-11",["2026-11-09","2026-11-10"],True)
        self.assertEqual(r["composite"]["contracts"],1560)
        self.assertEqual(len(r["comparisons"]),1)
        self.assertIsNone(r["bias_manual"])

    def test_real_archives(self):
        a=json.loads(OPENING.read_text())
        self.assertEqual([r["volume"] for r in a],[60202,104312,167733])
        self.assertTrue(all(r["ivb_bias"] is None and not r["eligible_for_trade_signal"] for r in a))
        s=json.loads(STRUCTURE.read_text())
        self.assertEqual(len(s["rows"]),134)
        self.assertEqual(s["invalid_bounds_excluded"],13)
        self.assertEqual(sum(bool(r["pre"]["first_close_above_available"] or r["pre"]["first_close_below_available"]) for r in s["rows"]),113)
        self.assertTrue(all(r["external_range"] is None and not r["eligible_for_trade_signal"] for r in s["rows"]))
        f=json.loads(FRAMING.read_text())
        self.assertEqual(f["profiles"][0]["contracts"],526348)
        self.assertEqual(f["comparisons"],[])
        self.assertFalse(f["eligible_for_trade_signal"])
