import unittest
from datetime import datetime,timedelta,timezone
from copy import deepcopy
from fede_structure_liquidity_poi_tool import inventory,compare,MIN

ORIGIN=datetime(2026,8,17,13,30,tzinfo=timezone.utc)
def bars():
    data=[]
    for i,(o,h,l,c) in enumerate([(100,101,99,100),(100,105,100,104),(104,104,102,103),(103,106,101,102),(102,103,98,99),(99,102,98,101),(101,104,100,103),(103,105,102,104),(104,105,103,104),(104,106,103,105)]):
        data.append(dict(timestamp=ORIGIN+i*MIN,open=o,high=h,low=l,close=c))
    return data
def run(b,tf=(1,),widths=(1,)):
    return inventory(bars=b,cut=ORIGIN+len(b)*MIN,timeframes=tf,widths=widths)
class ToolTests(unittest.TestCase):
    def test_confirmation_and_reclaim(self):
        b=bars();p=run(b)["payload"]
        r=next(x for x in p["liquidity"] if x["bar_start"]==(ORIGIN+MIN).isoformat() and x["side"]==1)
        self.assertEqual(r["available_at"],(ORIGIN+3*MIN).isoformat())
        self.assertEqual(r["penetration_at"],(ORIGIN+4*MIN).isoformat())
        self.assertEqual(r["reclaim_at"],r["penetration_at"]);self.assertTrue(r["same_bar_reclaim"])
        self.assertIsNone(r["first_minute_close_breach_at"])
    def test_poi_and_binding(self):
        p=run(bars());z=next(x for x in p["payload"]["poi"] if x["side"]==1)
        l=next(x for x in p["payload"]["liquidity"] if x["side"]==1)
        r=compare(output=p,liquidity_id=l["reference_id"],poi_id=z["reference_id"])
        self.assertFalse(r["source_selection_confirmed"])
        self.assertEqual(z["first_overlap_at"],(ORIGIN+4*MIN).isoformat())
        p["payload"]["cut"]="changed"
        with self.assertRaisesRegex(ValueError,"integrity"):compare(output=p,liquidity_id=l["reference_id"],poi_id=z["reference_id"])
    def test_prefix_and_native_buckets(self):
        b=bars()
        for n in range(1,len(b)+1):
            r=run(b[:n],(1,5),(1,2))["payload"]
            for x in r["liquidity"]+r["poi"]:
                for k,v in x.items():
                    if k.endswith("_at") and v is not None:self.assertLessEqual(datetime.fromisoformat(v),ORIGIN+n*MIN)
            self.assertEqual(next(x for x in r["configurations"] if x["timeframe"]==5)["complete_bars"],n//5)
        a=run(b[:4]);c=run(b)
        ids={x["reference_id"] for x in c["payload"]["liquidity"]};self.assertTrue(all(x["reference_id"] in ids for x in a["payload"]["liquidity"]))
    def test_invalid_prefix(self):
        b=bars()
        with self.assertRaises(ValueError):inventory(bars=b,cut=ORIGIN+9*MIN)
        b[1]["timestamp"]+=MIN
        with self.assertRaises(ValueError):run(b)
        b=bars();b[0]["high"]=float("nan")
        with self.assertRaises(ValueError):run(b)
    def test_missing_reference(self):
        p=run(bars())
        with self.assertRaises(ValueError):compare(output=p,liquidity_id="unknown",poi_id="unknown")
    def test_no_future_and_no_source_promotion(self):
        p=run(bars())["payload"];self.assertIsNone(p["source_poi_selected"]);self.assertFalse(p["execution_authorized"])
        self.assertFalse(p["intrabar_order_resolved"])


    def test_observer_binding(self):
        from fede_live_observer import Observer
        from fede_2026_asia_pm_candidates import DATA,load,contiguous
        from fede_structure_liquidity_poi_tool import from_observer
        from datetime import date
        o=Observer(day=date(2026,8,17),session="NY_AM",feed_id="fixture",contract="MNQU2026",input_kind="offline_replay")
        raw=contiguous(load(DATA),o.prefix_start,123)
        for b in raw:
            t=b["timestamp"];op,hi,lo,cl=[round(b[k]*4) for k in ("open","high","low","close")]
            for j,prices in enumerate(((op,hi,lo,cl),(cl,cl,cl,cl))):
                start=t+timedelta(seconds=30*j)
                out=o.ingest(dict(start=start,received_at=start+timedelta(seconds=30),**dict(zip(("open_ticks","high_ticks","low_ticks","close_ticks"),prices)),volume=1,feed_id="fixture",contract="MNQU2026"))
        rid=next(c["record_id"] for ob in out["payload"]["observations"] if ob["cadence"]==60 for c in ob["candidate_geometry"] if c["identity"]["gap_index"]==116 and c["identity"]["side"]==-1)
        r=from_observer(output=out,prefix_rows=o.rows,record_id=rid)
        self.assertEqual(r["payload"]["record_id"],rid)
        self.assertEqual(r["payload"]["minute_count"],123)
        self.assertFalse(r["payload"]["execution_authorized"])
        self.assertEqual(r["payload"]["liquidity"],inventory(bars=raw,cut=raw[-1]["timestamp"]+MIN)["payload"]["liquidity"])
        with self.assertRaises(ValueError):from_observer(output=out,prefix_rows=o.rows[:-1],record_id=rid)
        with self.assertRaises(ValueError):from_observer(output=out,prefix_rows=o.rows,record_id="bad")
