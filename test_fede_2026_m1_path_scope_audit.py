import unittest,json
from datetime import datetime,timedelta,timezone
from fede_2026_m1_path_scope_audit import build,review,PUBLIC

class M1PathScopeTests(unittest.TestCase):
    def test_source_case_scope_sensitivity(self):
        r=build()
        self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        for s in ("NQ","MNQ"):
            x=r["symbols"][s];q=x["scopes"]
            self.assertEqual(q["prefix"]["counts"]["triplet_start"]["close_now"],2)
            self.assertEqual(q["first_high_breach"]["counts"]["triplet_start"]["close_now"],1)
            self.assertEqual(q["first_high_breach"]["counts"]["formation_bar"]["close_now"],2)
            self.assertEqual(q["local_leg_comparator"]["counts"]["triplet_start"]["close_now"],1)
            self.assertEqual(q["opening"]["counts"]["triplet_start"]["close_now"],0)
            self.assertEqual(q["opening"]["counts"]["formation_bar"]["close_now"],1)
            self.assertIsNone(x["source_path_clear"])
        self.assertEqual(r["symbols"]["NQ"]["scopes"]["prefix"]["counts"]["triplet_start"]["wick_now"],2)
        self.assertEqual(r["symbols"]["MNQ"]["scopes"]["prefix"]["counts"]["triplet_start"]["wick_now"],1)
        self.assertEqual(r["source_assertions_added"],0)
        self.assertFalse(r["execution_authorized"])
    def test_causal_prefix_and_anchor_checks(self):
        start=datetime(2026,8,17,13,30,tzinfo=timezone.utc)
        bars=[dict(timestamp=start+timedelta(minutes=i),open=o,high=h,low=l,close=c)
              for i,(o,h,l,c) in enumerate([(100,101,99,100),(102,104,102,103),(105,106,104,105),(104,105,100,100)])]
        cut=start+timedelta(minutes=4)
        self.assertEqual(review(bars,cut,-1,{"a":start})["scopes"]["a"]["counts"]["triplet_start"]["close_now"],1)
        for bad in (cut,start-timedelta(minutes=1),start+timedelta(seconds=30)):
            with self.assertRaises(ValueError):review(bars,cut,-1,{"a":bad})
        with self.assertRaises(ValueError):review(bars,cut-timedelta(minutes=1),-1,{"a":start})
        with self.assertRaises(ValueError):review(bars[:1]+bars[2:],cut,-1,{"a":start})
