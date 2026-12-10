import unittest,json
from dataclasses import replace
from datetime import date,timedelta
import pandas as pd
from fede_historical_tapes import prepare,prefix,build,PUBLIC,KIND
from fede_validation_coverage import utc_window
from fede_b2026_bracket_replay import Bar
from fede_2026_frozen_synthetic_cohort import prepare as synthetic_prepare

def fixture():
    day=date(2026,10,1);w="ny_am_0930_1100";p,s,e=utc_window(day,w)
    def frame(sec,volume):
        idx=pd.date_range(p,e,freq=f"{sec}s",inclusive="left")
        return pd.DataFrame(dict(open=100,high=101,low=99,close=100,volume=volume),index=idx)
    h,m=frame(30,10),frame(60,20)
    return day,w,h,m,m.copy()

class TapeTests(unittest.TestCase):
    def test_prefix_and_future_mutation(self):
        t=prepare(*fixture());cut=t.start+timedelta(seconds=30)
        a=prefix(t,cut,30);b=t.half[-1];t2=replace(t,half=t.half[:-1]+(Bar(b.start,200,201,199,200),))
        self.assertEqual(a,prefix(t2,cut,30));self.assertEqual(len(a["bars"]),241)
        self.assertTrue(all(b.start+timedelta(seconds=30)<=cut for b in a["bars"]))
        self.assertNotEqual(prefix(t,t.end,30)["prefix_sha256"],prefix(t2,t.end,30)["prefix_sha256"])
        with self.assertRaises(ValueError):prefix(t,cut,60)
    def test_reject_mismatch_and_missing(self):
        day,w,h,m,b=fixture();b.iloc[-1,b.columns.get_loc("volume")]=21
        with self.assertRaisesRegex(ValueError,"OHLCV mismatch"):prepare(day,w,h,m,b)
        day,w,h,m,b=fixture()
        with self.assertRaisesRegex(ValueError,"Incomplete"):prepare(day,w,h.iloc[1:],m,b)
    def test_historical_not_synthetic(self):
        t=prepare(*fixture())
        from fede_2026_synthetic_pipeline import path_digest
        tape=dict(day=t.day,session=t.session,feed_id="observed",instrument="MNQ",seconds=30,kind=KIND,
            bars=t.half[240:],path_sha256=path_digest(t.half[240:]),evidence_ref="test")
        with self.assertRaisesRegex(ValueError,"synthetic"):synthetic_prepare(tapes=[tape],cases=[{}])
    def test_real_manifest(self):
        r,p=build();self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual(len(p),86);self.assertEqual(r["prefix_snapshots_checked"],688)
        self.assertEqual(r["30s_bars"],36120);self.assertEqual(r["60s_bars"],18060)
        self.assertFalse(r["historical_execution_route_enabled"]);self.assertFalse(r["untouched_holdout"])
