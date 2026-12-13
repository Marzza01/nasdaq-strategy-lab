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

class SelectedSMTTests(unittest.TestCase):
    def test_bound_lifecycle_and_guards(self):
        from fede_day26_smt_lifecycle_review import review as historical
        from test_fede_day26_smt_lifecycle_review import fixture
        from fede_local_journal_store import encode
        for side in (1,-1):
            q=fixture(tf=1,side=side)
            n,e=q["bars"]["MNQ"],q["bars"]["MES"]
            q["bars"]={"NQ":n,"ES":e};q["markets"]=("NQ","ES")
            q["references"]={"NQ":q["references"]["MNQ"],"ES":q["references"]["MES"]}
            expected=historical(**q)
            selection=encode({k:v for k,v in q.items() if k not in ("bars","decision","markets")})
            inv=inventory(bars=n,cut=q["decision"])
            r=review(output=inv,bars=n,direction="bearish" if side==1 else "bullish",
                nq=n,es=e,selected_smt=selection)["payload"]
            self.assertEqual(r["selected_smt"]["historical_lifecycle"],expected)
            self.assertEqual(r["smt"]["nq_sha256"],r["selected_smt"]["nq_sha256"])
            self.assertEqual(r["smt"]["es_sha256"],r["selected_smt"]["es_sha256"])
            self.assertIsNone(r["source_bias"])
            self.assertIsNone(r["selected_smt"]["source_expiry"])
            self.assertFalse(r["selected_smt"]["execution_authorized"])
            self.assertNotIn("selected_smt",review(output=inv,bars=n,direction="bullish",nq=n,es=e)["payload"])
            with self.assertRaises(ValueError):review(output=inv,bars=n,direction="bullish",selected_smt=selection)
            bad=deepcopy(selection);bad["tf"]=3
            with self.assertRaisesRegex(ValueError,"completed native cutoff"):review(output=inv,bars=n,direction="bullish",nq=n,es=e,selected_smt=bad)
            bad=deepcopy(selection);bad["references"]["NQ"]["price"]+=1
            with self.assertRaisesRegex(ValueError,"extreme"):review(output=inv,bars=n,direction="bullish",nq=n,es=e,selected_smt=bad)
    def test_selected_cli(self):
        import csv,json,subprocess,sys,tempfile
        from pathlib import Path
        from test_fede_day26_smt_lifecycle_review import fixture
        from fede_local_journal_store import encode
        q=fixture(tf=1)
        n,e=q["bars"]["MNQ"],q["bars"]["MES"]
        q["references"]={"NQ":q["references"]["MNQ"],"ES":q["references"]["MES"]}
        selection=encode({k:v for k,v in q.items() if k not in ("bars","decision","markets")})
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);np=p/"nq.csv";ep=p/"es.csv";sp=p/"pair.json";out=p/"review.json"
            for path,rows in ((np,n),(ep,e)):
                with path.open("w",encoding="utf-8",newline="") as f:
                    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
            sp.write_text(json.dumps(selection),encoding="utf-8")
            cmd=[sys.executable,"fede_bias_htf_smt_tool.py","--csv",str(np),"--nq-csv",str(np),"--es-csv",str(ep),
                "--start",n[0]["timestamp"].isoformat(),"--cut",q["decision"].isoformat(),"--direction","bearish",
                "--selected-smt-json",str(sp),"--output",str(out)]
            subprocess.run(cmd,check=True,capture_output=True)
            expected=review(output=inventory(bars=n,cut=q["decision"]),bars=n,direction="bearish",nq=n,es=e,selected_smt=selection)
            self.assertEqual(json.loads(out.read_text(encoding="utf-8")),expected)
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
    def test_validation_does_not_build_inventory(self):
        from unittest.mock import patch
        from fede_bias_htf_smt_tool import paired_smt
        n=make()
        with patch("fede_bias_htf_smt_tool.inventory",side_effect=AssertionError("unnecessary scan")):
            r=paired_smt(n,n,ORIGIN,ORIGIN+len(n)*MIN)
        self.assertEqual(len(r["configurations"]),9)
