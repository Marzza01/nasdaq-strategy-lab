import unittest,json
from datetime import datetime,timedelta,timezone
from fede_b2026_bracket_replay import Bar
from fede_model_sequence import inventory,structure,features,build,PUBLIC
class SequenceTests(unittest.TestCase):
    def test_preopen_levels_distinct_and_penetrated_after_open(self):
        t=datetime(2026,10,1,13,30,tzinfo=timezone.utc)
        b=[Bar(t+timedelta(minutes=i),100,101,99,100) for i in range(10)]
        r=dict(side=-1,price=99,confirmed=1,penetration=3,reclaim=4)
        x=dict(liquidity_refs=[r,{**r,"width":2}],poi_refs=[],prior_reclaim=True)
        self.assertFalse(features(b,60,3,5,1,x,[],[])["m1_two_preopen_levels_5m"])
        x["liquidity_refs"].append({**r,"price":98})
        self.assertTrue(features(b,60,3,5,1,x,[],[])["m1_two_preopen_levels_5m"])
        self.assertFalse(features(b,60,3,4,1,x,[],[])["m1_two_preopen_levels_5m"])
    def test_destination_reach_and_future_redaction(self):
        t=datetime(2026,10,1,13,30,tzinfo=timezone.utc)
        b=[Bar(t+timedelta(seconds=30*i),100,101,99,100) for i in range(10)]
        x=dict(liquidity_refs=[],poi_refs=[],prior_reclaim=False)
        g=dict(tf=3,side=-1,formed=2,lower=105,upper=107,reach=8)
        self.assertTrue(features(b,30,3,5,1,x,[],[g])["m3_unreached_destination_tf3"])
        self.assertFalse(features(b,30,3,8,1,x,[],[g])["m3_unreached_destination_tf3"])
    def test_structure_requires_confirmation_and_order(self):
        p=[dict(tf=5,width=1,side=s,price=x,pivot=i,confirmed=i+1) for i,(s,x) in enumerate([(1,105),(-1,100),(1,110),(-1,103)])]
        self.assertEqual(structure(p,5,1,3),(None,None))
        self.assertEqual(structure(p,5,1,4),(1,(1,2,4)))
    def test_report(self):
        r=build();self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual(r["counts_by_cadence"]["30"]["records"],4281)
        self.assertEqual(r["counts_by_cadence"]["60"]["records"],2070)
        self.assertEqual(r["prefix_checks"],344);self.assertIsNone(r["source_filter_selected"])
        self.assertFalse(r["execution_authorized"])
