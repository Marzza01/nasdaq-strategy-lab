import unittest,json
from datetime import datetime,timedelta,timezone
from fede_b2026_bracket_replay import Bar
from fede_liquidity_relevance import levels,features,build,PUBLIC

class RelevanceTests(unittest.TestCase):
    def test_recent_and_distinct_price_and_no_future(self):
        t=datetime(2026,10,1,13,30,tzinfo=timezone.utc)
        b=[Bar(t+timedelta(minutes=i),100,101,99,100) for i in range(20)]
        r=dict(side=-1,price=99,ref=1,width=1,confirmed=2,penetration=4,reclaim=5)
        s={**r,"width":2}
        x=dict(liquidity_refs=[r,s],prior_poi_contact=True)
        f=features(b,60,3,10,1,3,x,[])
        self.assertTrue(f["prior_reclaim_5m"]);self.assertFalse(f["two_distinct_prices_5m"])
        self.assertTrue(f["gap_known_before_penetration_5m"])
        self.assertFalse(features(b,60,3,11,1,3,x,[])["prior_reclaim_5m"])
        self.assertEqual(f,features(b[:11],60,3,10,1,3,x,[]))
    def test_target_equal_touch_disqualifies(self):
        t=datetime(2026,10,1,13,30,tzinfo=timezone.utc)
        b=[Bar(t+timedelta(minutes=i),100,101,99,100) for i in range(5)]
        r=dict(side=1,price=101,ref=0,width=1,confirmed=1,penetration=None,reclaim=None)
        x=dict(liquidity_refs=[r],prior_poi_contact=False)
        self.assertFalse(features(b,60,2,4,1,2,x,[])["strict_unreached_target"])
    def test_opening_reference_no_future(self):
        t=datetime(2026,10,1,13,30,tzinfo=timezone.utc)
        vals=[(100,101,99,100),(100,101,99,100),(100,102,99,102),(102,103,99,100)]
        b=[Bar(t+timedelta(minutes=i),*v) for i,v in enumerate(vals)]
        r=next(x for x in levels(b,60,2) if x["tf"]==0 and x["side"]==1)
        self.assertEqual((r["confirmed"],r["penetration"],r["reclaim"]),(1,2,3))
    def test_opening_cut(self):
        t=datetime(2026,10,1,13,30,tzinfo=timezone.utc)
        b=[Bar(t+timedelta(minutes=i),100,101,99,100) for i in range(4)]
        x=dict(liquidity_refs=[],prior_poi_contact=False)
        self.assertFalse(features(b,60,3,2,1,0,x,levels(b,60,3))["prior_reclaim_tf0_session"])
        with self.assertRaises(ValueError):features(b,60,3,1,1,0,x,[])
    def test_report(self):
        r=build();self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual(r["counts"]["records"],6351);self.assertIsNone(r["source_filter_selected"])
        self.assertFalse(r["execution_authorized"])
        self.assertLessEqual(r["counts"]["prior_reclaim_5m"],r["counts"]["prior_reclaim_15m"])
