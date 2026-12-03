import unittest
import json
from pathlib import Path
import pandas as pd
from fabio_fixed_value_review import fixed_review, OUT as FABIO
from fede_daily_bias_chart_pair import select, OUT as FEDE


class FixedReferenceTests(unittest.TestCase):
    def test_reference_and_transition(self):
        # At 10:00 a known reference closes above its own value, then returns.
        ts=pd.date_range("2026-11-09 14:30",periods=15,freq="min",tz="UTC")
        raw=pd.DataFrame(dict(ts=ts,price=[100.]*4+[101.]+[100.]*5+[101.]*5,
            volume=[10]*4+[1]+[3]*10,bid_sz=[0]*15,ask_sz=[10]*4+[1]+[3]*10,
            trade_count=[1]*15,symbol=["NQZ6"]*15))
        args=("2026-11-09T14:30:00Z","2026-11-09T14:35:00Z")
        r=fixed_review(raw,*args,"2026-11-09T14:45:00Z")
        self.assertEqual(r.transition.tolist(),["above_to_inside_or_at","inside_or_at_to_above"])
        pd.testing.assert_frame_equal(r.iloc[:1].reset_index(drop=True),fixed_review(raw,*args,"2026-11-09T14:40:00Z"))
        self.assertEqual(r.reference_poc.tolist(),[100.,100.])
        self.assertFalse(r.eligible_for_trade_signal.any())

    def test_real_reference_conservation(self):
        r=pd.read_csv(FABIO,keep_default_na=False)
        self.assertEqual(len(r),72)
        self.assertEqual(r.reference_vah.unique().tolist(),[27763.])
        self.assertEqual(r.transition.iloc[0],"above_to_inside_or_at")
        self.assertEqual(r.close_location.value_counts().to_dict(),{"above":70,"inside_or_at":2})
        for f in ("volume","delta"):
            self.assertTrue((r[[s+"_"+f for s in ("above","inside_or_at","below")]].sum(axis=1)==r[f]).all())
        self.assertFalse(r.eligible_for_trade_signal.any())

    def test_select_excludes_future_and_short_bar(self):
        f=pd.DataFrame(dict(timestamp=["2026-10-07T02:00:00-04:00","2026-10-07T06:00:00-04:00","2026-10-07T10:00:00-04:00"],
            bucket_end=["2026-10-07T06:00:00-04:00","2026-10-07T09:00:00-04:00","2026-10-07T14:00:00-04:00"],
            actual_last_timestamp=["2026-10-07T05:59:00-04:00","2026-10-07T08:59:00-04:00","2026-10-07T13:59:00-04:00"],
            complete=[True]*3,open=[100.]*3,high=[101.]*3,low=[99.]*3,close=[100.]*3))
        self.assertEqual(len(select(f,"2026-10-07T10:28:00-04:00",240,30)),1)

    def test_chart_archive(self):
        r=json.loads((FEDE/"evidence.json").read_text())
        self.assertEqual(len(r),12)
        self.assertEqual(len({x["event_id"] for x in r}),6)
        for x in r:
            self.assertEqual(set(x["panels"]),{"weekly","daily","240m","60m","15m"})
            self.assertIsNone(x["manual_bias"])
            html=(FEDE/x["chart"]).read_text()
            self.assertEqual(html.count("<svg "),5)
            if x["stage"]=="prewindow":
                self.assertNotIn("_decision.html",html)
            for panel in x["panels"].values():
                self.assertTrue(all(pd.Timestamp(b["end"])<=pd.Timestamp(x["cutoff"]) for b in panel))
