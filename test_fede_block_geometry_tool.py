import unittest
from copy import deepcopy
from fede_structure_liquidity_poi_tool import inventory,MIN
from fede_block_geometry_tool import block,overlap
from test_fede_structure_liquidity_poi_tool import ORIGIN,bars,run

def make(prices):
    return [dict(timestamp=ORIGIN+i*MIN,open=o,high=h,low=l,close=c) for i,(o,h,l,c) in enumerate(prices)]
def inv(b):return inventory(bars=b,cut=ORIGIN+len(b)*MIN,timeframes=(1,),widths=(1,))
class BlockTests(unittest.TestCase):
    def test_block_and_later_retest(self):
        b=make([(100,101,99,100),(101,105,100,104),(104,104,101,102),(102,104,100,101),(101,107,101,106),(106,107,99,99),(99,103,98,102)])
        out=inv(b);r=next(x for x in out["payload"]["liquidity"] if x["side"]==1 and x["bar_start"]==(ORIGIN+MIN).isoformat())
        result=block(output=out,bars=b,pivot_id=r["reference_id"])
        self.assertEqual(result["status"],"opposing_candle_geometry")
        self.assertEqual(len(result["zones"]),3)
        z=result["zones"][0]
        self.assertEqual((z["lower"],z["upper"]),(100,104))
        self.assertEqual(z["available_at"],(ORIGIN+5*MIN).isoformat())
        self.assertEqual(z["first_native_close_beyond_at"],(ORIGIN+6*MIN).isoformat())
        self.assertEqual(z["first_overlap_after_native_close_at"],(ORIGIN+7*MIN).isoformat())
        self.assertIsNone(result["source_breaker_selected"])
    def test_no_break(self):
        b=bars();out=run(b);r=next(x for x in out["payload"]["liquidity"] if x["first_native_close_breach_at"] is None)
        self.assertEqual(block(output=out,bars=b,pivot_id=r["reference_id"])["zones"],[])
    def test_pair_and_bounds(self):
        b=make([(100,101,99,100),(102,105,102,104),(105,107,104,106),(106,107,105,106),(102,103,100,101),(101,104,100,103)])
        out=inv(b);g=out["payload"]["poi"];a=next(x for x in g if x["side"]==1);z=next(x for x in g if x["side"]==-1 and x["lower"]==103)
        result=overlap(output=out,bars=b,first_id=a["reference_id"],second_id=z["reference_id"])
        self.assertEqual(result["geometry"]["overlap_lower"],103)
        self.assertEqual(result["geometry"]["overlap_upper"],104)
        self.assertEqual(result["lifecycle"]["first_overlap_at"],(ORIGIN+6*MIN).isoformat())
        self.assertIsNone(result["source_vpr_selected"])
        with self.assertRaises(ValueError):overlap(output=out,bars=b,first_id=z["reference_id"],second_id=a["reference_id"])
    def test_tampered_prefix(self):
        b=bars();out=run(b);r=out["payload"]["liquidity"][0];other=deepcopy(b);other[0]["close"]=100.5
        with self.assertRaisesRegex(ValueError,"mismatch"):block(output=out,bars=other,pivot_id=r["reference_id"])
    def test_no_future_retest(self):
        b=make([(100,101,99,100),(101,105,100,104),(104,104,101,102),(102,104,100,101),(101,107,101,106),(106,107,99,99)])
        out=inv(b);r=next(x for x in out["payload"]["liquidity"] if x["side"]==1 and x["bar_start"]==(ORIGIN+MIN).isoformat())
        z=block(output=out,bars=b,pivot_id=r["reference_id"])["zones"][0]
        self.assertIsNone(z["first_overlap_after_native_close_at"])

    def test_cli_block_export(self):
        import csv,json,subprocess,sys,tempfile
        from pathlib import Path
        b=make([(100,101,99,100),(101,105,100,104),(104,104,101,102),(102,104,100,101),(101,107,101,106),(106,107,99,99),(99,103,98,102)])
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp);source=path/"input.csv";output=path/"result.json"
            with source.open("w",newline="",encoding="utf-8") as f:
                w=csv.DictWriter(f,fieldnames=list(b[0]));w.writeheader();w.writerows(b)
            out=inventory(bars=b,cut=ORIGIN+len(b)*MIN)
            r=next(x for x in out["payload"]["liquidity"] if x["side"]==1 and x["width"]==1 and x["timeframe"]==1 and x["bar_start"]==(ORIGIN+MIN).isoformat())
            args=[sys.executable,"fede_structure_liquidity_poi_tool.py","--csv",str(source),"--start",ORIGIN.isoformat(),"--cut",(ORIGIN+len(b)*MIN).isoformat(),"--output",str(output),"--block-pivot-id",r["reference_id"]]
            subprocess.run(args,check=True,capture_output=True)
            self.assertEqual(json.loads(output.read_text(encoding="utf-8")),block(output=out,bars=b,pivot_id=r["reference_id"]))
            self.assertNotEqual(subprocess.run(args,capture_output=True).returncode,0)
    def test_native_close_distinct_from_minute(self):
        from fede_block_geometry_tool import lifecycle
        b=make([(100,101,98,98),(98,102,98,101),(101,102,98,98),(98,99,97,98),(98,102,98,101)])
        r=lifecycle(b,ORIGIN,0,2,1,100,103)
        self.assertEqual(r["first_minute_close_beyond_at"],(ORIGIN+MIN).isoformat())
        self.assertEqual(r["first_native_close_beyond_at"],(ORIGIN+4*MIN).isoformat())
        self.assertEqual(r["first_overlap_after_native_close_at"],(ORIGIN+5*MIN).isoformat())
