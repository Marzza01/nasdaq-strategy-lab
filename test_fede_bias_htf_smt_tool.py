import unittest
from copy import deepcopy
from datetime import timedelta
from fede_structure_liquidity_poi_tool import inventory,MIN
from fede_bias_htf_smt_tool import review
from test_fede_structure_liquidity_poi_tool import ORIGIN

def make(n=20):
    return [dict(timestamp=ORIGIN+i*MIN,open=100,high=101+(i%5),low=99-(i%3),close=100) for i in range(n)]
def base(b):return inventory(bars=b,cut=ORIGIN+len(b)*MIN)
def pair():
    return dict(previous=dict(session_date="2026-08-13",close_at="2026-08-13T21:00:00+00:00",known_at="2026-08-13T21:00:00+00:00",complete=True,high=110,low=90,close=100),
        current=dict(session_date="2026-08-14",close_at="2026-08-14T21:00:00+00:00",known_at="2026-08-14T21:00:00+00:00",complete=True,high=120,low=100,close=115),evidence_ref="fixture")
class BiasToolTests(unittest.TestCase):
    def test_version_separation(self):
        b=make();r=review(output=base(b),bars=b,direction="bullish",daily=pair())["payload"]
        self.assertEqual(r["daily"]["historical_pdcc"]["pdcc_component_bias"],"bullish")
        self.assertFalse(r["daily"]["historical_pdcc"]["applicable_to_definitive_2026_model"])
        self.assertIsNone(r["source_bias"]);self.assertIsNone(r["daily"]["source_2026_formula"])
        self.assertEqual(r["smt"]["status"],"paired_market_data_unavailable")
        self.assertEqual(len(r["htf"]),2)
        self.assertFalse(r["htf"][0]["comparison"]["gates"]["unanimous_three"])
    def test_daily_unavailable_and_future(self):
        b=make();o=base(b);d=pair();d["current"]["complete"]=False
        self.assertEqual(review(output=o,bars=b,direction="bearish",daily=d)["payload"]["daily"]["historical_pdcc"]["daily_bias"],"unavailable")
        d["current"]["known_at"]="2026-08-18T21:00:00+00:00"
        with self.assertRaisesRegex(ValueError,"cutoff"):review(output=o,bars=b,direction="bearish",daily=d)
    def test_paired_and_missing_minute(self):
        b=make();o=base(b);e=deepcopy(b)
        r=review(output=o,bars=b,direction="bullish",nq=b,es=e)["payload"]["smt"]
        self.assertEqual(len(r["configurations"]),9)
        self.assertTrue(all(not x["events"] for x in r["configurations"]))
        e.pop(3)
        with self.assertRaises(ValueError):review(output=o,bars=b,direction="bullish",nq=b,es=e)
    def test_one_sided_event(self):
        b=make(12);e=deepcopy(b)
        for rows in (b,e):
            for x in rows:x.update(open=100,high=101,low=99,close=100)
            rows[3]["high"]=105
        b[7]["high"]=106
        r=review(output=base(b),bars=b,direction="bullish",nq=b,es=e)["payload"]["smt"]
        a=next(x for x in r["configurations"] if x["timeframe"]==1 and x["width"]==2)
        self.assertTrue(any(x["swept_market"]=="NQ" for x in a["events"]))
        self.assertFalse(r["source_smt_confirmed"])
    def test_integrity(self):
        b=make();o=base(b);b[0]["close"]=100.5
        with self.assertRaisesRegex(ValueError,"mismatch"):review(output=o,bars=b,direction="bullish")


    def test_bound_multisession(self):
        from test_fede_2026_m1_session_opening_context import ExpandedOpeningTests
        from fede_bias_htf_smt_tool import from_observer
        ExpandedOpeningTests.setUpClass()
        c=ExpandedOpeningTests
        r=from_observer(output=c.output,prefix_rows=c.rows,record_id=c.rid,htf_history=c.history)["payload"]
        self.assertEqual(r["record_id"],c.rid)
        self.assertEqual(len(r["htf_expanded"]),8)
        self.assertEqual(r["htf_history"]["prior_complete_sessions"],5)
        self.assertIsNone(r["source_hierarchy"])
        bad=deepcopy(c.history);bad["payload"]["minutes"].pop()
        with self.assertRaises(ValueError):from_observer(output=c.output,prefix_rows=c.rows,record_id=c.rid,htf_history=bad)
    def test_cli(self):
        import csv,json,subprocess,sys,tempfile
        from pathlib import Path
        b=make()
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp);source=path/"bars.csv";output=path/"out.json"
            with source.open("w",newline="",encoding="utf-8") as f:
                w=csv.DictWriter(f,fieldnames=list(b[0]));w.writeheader();w.writerows(b)
            args=[sys.executable,"fede_bias_htf_smt_tool.py","--csv",str(source),"--start",ORIGIN.isoformat(),"--cut",(ORIGIN+len(b)*MIN).isoformat(),"--direction","bullish","--output",str(output)]
            subprocess.run(args,check=True,capture_output=True)
            self.assertEqual(json.loads(output.read_text(encoding="utf-8")),review(output=base(b),bars=b,direction="bullish"))
            self.assertNotEqual(subprocess.run(args,capture_output=True).returncode,0)
