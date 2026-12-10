import unittest,json
from datetime import datetime,timedelta,timezone
from fede_b2026_bracket_replay import Bar
from fede_historical_context import liquidity,zones,snapshot,build,PUBLIC
from fede_historical_geometry import events

class ContextTests(unittest.TestCase):
    def test_reclaim_redacted_and_same_bar(self):
        t=datetime(2026,10,1,13,30,tzinfo=timezone.utc)
        vals=[(100,101,99,100),(101,105,100,103),(103,104,101,102),(102,106,101,106),(106,107,102,104)]
        b=[Bar(t+timedelta(minutes=i),*v) for i,v in enumerate(vals)]
        r=liquidity(b,events(b,60))
        self.assertFalse(snapshot(b,2,-1,r,[])["prior_reclaim"])
        self.assertFalse(snapshot(b,3,-1,r,[])["same_bar_reclaim"])
        self.assertTrue(snapshot(b,4,-1,r,[])["same_bar_reclaim"])
        self.assertEqual(snapshot(b,3,-1,r,[]),snapshot(b[:4],3,-1,liquidity(b[:4],events(b[:4],60)),[]))
    def test_poi_future_redacted(self):
        t=datetime(2026,10,1,13,30,tzinfo=timezone.utc)
        b=[Bar(t+timedelta(minutes=i),100,101,99,100) for i in range(8)]
        p=[dict(tf=5,formed=2,side=1,lower=98,upper=100,overlap=4,strict_beyond=6)]
        self.assertFalse(snapshot(b,3,1,[],p)["prior_poi_contact"])
        self.assertTrue(snapshot(b,4,1,[],p)["same_bar_poi_contact"])
        self.assertTrue(snapshot(b,5,1,[],p)["prior_poi_contact"])
        self.assertFalse(snapshot(b,6,1,[],p)["prior_poi_contact"])
    def test_no_incomplete_htf(self):
        t=datetime(2026,10,1,13,30,tzinfo=timezone.utc)
        b=[Bar(t+timedelta(minutes=i),100+i,101+i,99+i,100+i) for i in range(15)]
        self.assertFalse(zones(b[:14],60));self.assertEqual(len(zones(b,60)),1)
    def test_report(self):
        r,p=build();self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual(r["counts"]["records"],6351);self.assertEqual(r["counts"]["both_comparators"],2044)
        self.assertEqual(len(p),172);self.assertFalse(r["execution_authorized"])
        self.assertTrue(all(q["source_model"] is None and not q["execution_authorized"] for w in p for q in w["packets"]))
