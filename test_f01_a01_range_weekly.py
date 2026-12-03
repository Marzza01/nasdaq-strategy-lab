import unittest
import json
import pandas as pd
from fabio_range_value_boundary_review import review, OUT as FABIO, ZONES
from fede_daily_bias_chart_pair import weekly_observed, OUT as FEDE


class RangeWeeklyTests(unittest.TestCase):
    def test_reference_range_distinct_from_value(self):
        ts=pd.date_range("2026-11-09 14:30",periods=15,freq="min",tz="UTC")
        raw=pd.DataFrame(dict(ts=ts,price=[100.]*4+[101.]+[100.]*5+[101.]*4+[102.],
            volume=[10]*4+[1]+[3]*10,bid_sz=[0]*15,ask_sz=[10]*4+[1]+[3]*10,
            trade_count=[1]*15,symbol=["NQZ6"]*15))
        args=("2026-11-09T14:30:00Z","2026-11-09T14:35:00Z")
        r=review(raw,*args,"2026-11-09T14:45:00Z")
        self.assertEqual(r.range_high.tolist(),[101.,101.])
        self.assertEqual(r.vah.tolist(),[100.,100.])
        self.assertEqual(r.upper_range_outside_value_volume.tolist(),[0,12])
        self.assertEqual(r.above_range_volume.tolist(),[0,3])
        self.assertEqual(r.range_transition.tolist(),["unchanged","inside_or_at_range_to_above_range"])
        pd.testing.assert_frame_equal(r.iloc[:1].reset_index(drop=True),review(raw,*args,"2026-11-09T14:40:00Z"))

    def test_archive_conservation(self):
        r=pd.read_csv(FABIO,keep_default_na=False)
        self.assertEqual(len(r),72)
        self.assertEqual(r.range_high.unique().tolist(),[27797.5])
        self.assertEqual(r.above_range_volume.sum(),391416)
        self.assertEqual(r.upper_range_outside_value_volume.sum(),9586)
        self.assertEqual(r.inside_value_volume.sum(),21034)
        for field in ("volume","delta"):
            self.assertTrue((r[[k+"_"+field for k in ZONES]].sum(axis=1)==r[field]).all())
        self.assertEqual(r.range_transition.iloc[:3].tolist(),["unchanged","unchanged","inside_or_at_range_to_above_range"])
        self.assertTrue((r.manual_balance=="").all())
        self.assertFalse(r.eligible_for_trade_signal.any())

    def test_weekly_excludes_current_and_future(self):
        f=pd.DataFrame(dict(week_key=["2026-W40","2026-W40","2026-W41"],
          trading_date=["2026-10-01","2026-10-02","2026-10-05"],
          timestamp=["2026-09-30T18:00:00-04:00","2026-10-01T18:00:00-04:00","2026-10-04T18:00:00-04:00"],
          bucket_end=["2026-10-01T17:00:00-04:00","2026-10-02T17:00:00-04:00","2026-10-05T17:00:00-04:00"],
          actual_last_timestamp=["2026-10-01T16:59:00-04:00","2026-10-02T16:59:00-04:00","2026-10-05T16:59:00-04:00"],
          complete=[True]*3,open=[100.,101.,999.],high=[102.,104.,999.],low=[98.,100.,999.],close=[101.,103.,999.]))
        r=weekly_observed(f,"2026-10-05T09:30:00-04:00","2026-10-05")
        self.assertEqual(len(r),1)
        self.assertEqual([r[0][k] for k in ("open","high","low","close","observed_sessions")],[100.,104.,98.,103.,2])
        self.assertEqual(r,weekly_observed(f.iloc[:2],"2026-10-05T09:30:00-04:00","2026-10-05"))
        f.loc[0,"complete"]=False
        with self.assertRaises(ValueError):
            weekly_observed(f,"2026-10-05T09:30:00-04:00","2026-10-05")

    def test_weekly_archive(self):
        r=json.loads((FEDE/"evidence.json").read_text())
        self.assertEqual(len(r),12)
        by_event={}
        for item in r:
            weekly=item["panels"]["weekly"]
            self.assertTrue(all(pd.Timestamp(b["end"])<=pd.Timestamp(item["cutoff"]) for b in weekly))
            self.assertTrue(all(b["observed_sessions"]>0 for b in weekly))
            if item["event_id"] in by_event:
                self.assertEqual(weekly,by_event[item["event_id"]])
            by_event[item["event_id"]]=weekly
