import unittest
from copy import deepcopy
from datetime import datetime,timedelta,timezone
from tempfile import TemporaryDirectory
from pathlib import Path
from fede_m3_halfminute434 import review,replay,STEP
from fede_m3_dossier420 import M3Store,checklist,backup,restore
from fede_m3_sequence419 import case
from fede_2026_m3_destination_poi_review import inventory
from fede_2026_ifvg import detect_fvgs
from fede_local_journal_store import encode
from fede_october_native_data414 import TICKS,SAMPLE_SHA,TICK_COLUMNS,buckets,coverage,file_hash
from fede_2026_bound_context_review import digest

def market_fixture():
    import pandas as pd
    a=pd.Timestamp("2026-11-09T14:00:00Z");b=pd.Timestamp("2026-11-09T15:15:00Z")
    if file_hash(TICKS)!=SAMPLE_SHA:raise ValueError("Sample identity mismatch")
    x=pd.read_parquet(TICKS,columns=list(TICK_COLUMNS),filters=[("ts",">=",a),("ts","<",b)])
    f=buckets(x,30,a,b)
    if not coverage(f,a,b,30)["complete"]:raise ValueError("Missing sample coverage")
    rows=[dict(timestamp=t.to_pydatetime(),**{k:float(v[k]) for k in ("open","high","low","close")}) for t,v in f.iterrows()]
    # Test fixture selection only: choose first observed half-minute strict close with explicit preexisting opposite zones.
    for n in range(15,len(rows)+1,2):
        part=rows[:n];cut=part[-1]["timestamp"]+STEP;base=cut-STEP
        minute=[dict(timestamp=x["timestamp"],open=x["open"],high=max(x["high"],y["high"]),low=min(x["low"],y["low"]),close=y["close"]) for x,y in zip(part[:-1:2],part[1:-1:2])]
        for g in detect_fvgs(part):
            side=-g.direction;edge=g.upper if side==1 else g.lower
            if side*(part[-1]["close"]-edge)<=0 or any(side*(r["close"]-edge)>0 for r in part[g.created_index+1:-1]) or g.created_index==n-1:continue
            _,zs=inventory(bars=minute,decision=base,direction=side)
            react=next((z for z in zs if z["direction"]==side),None);dest=next((z for z in zs if z["direction"]==-side),None)
            if not react or not dest:continue
            c=case("MNQ")["context"]
            return dict(bars=minute,cut=cut,side=side,selection=dict(liquidity_bar=minute[0]["timestamp"],width=1,
                reaction_id=react["id"],destination_id=dest["id"],trigger_formation=part[g.created_index]["timestamp"]),
                context=c,tape=dict(feed_id="HFD_MNQZ6_Nov9",provenance="declared_observed_30s",bars=part))
    raise ValueError("No test fixture in complete sample")
class HalfMinuteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.q=market_fixture()
    def test_real_half_minute_and_store(self):
        q=self.q;r=review(**q)
        self.assertEqual(r["trigger"]["close"],q["cut"].isoformat());self.assertEqual(q["cut"].second,30)
        self.assertEqual(r["completed_minute_cut"],(q["cut"]-STEP).isoformat())
        self.assertFalse(r["trigger"]["trailing_half_independently_reconciled"])
        self.assertFalse(r["execution_authorized"]);self.assertFalse(r["source_model_certified"])
        p=dict(instrument="MNQ",feed_id=q["tape"]["feed_id"],review_version=2,review=encode(q))
        with TemporaryDirectory() as d:
            root=Path(d)
            with M3Store(root/"m3.db",create=True) as s:
                a=s.save(dict(dossier_id="half",expected_head=None,request=p))
                self.assertEqual(a["result"]["sequence"],r)
                c=checklist(s,a["row_hash"]);self.assertTrue(c["data"]["trigger_present"])
                self.assertEqual(c["data"]["reconciled_complete_minutes"],len(q["bars"]))
                self.assertFalse(c["data"]["trailing_half_independently_reconciled"])
            backup(root/"m3.db",root/"archive.json");restore(root/"archive.json",root/"copy.db")
            with M3Store(root/"copy.db") as s:self.assertEqual(s.history(),[a])
        print("SAMPLE",r["cut"],len(q["bars"]),len(q["tape"]["bars"]),r["geometry_review"]["blockers"],flush=True)
    def test_no_future_or_partial_minute(self):
        q=deepcopy(self.q);q["tape"]["bars"].pop()
        with self.assertRaises(ValueError):review(**q)
        q=deepcopy(self.q);q["bars"].append(q["bars"][-1])
        with self.assertRaises(ValueError):review(**q)
        q=deepcopy(self.q);q["tape"]["bars"][0]["high"]+=100
        with self.assertRaisesRegex(ValueError,"reconcile"):review(**q)
        q=deepcopy(self.q);q["tape"]["bars"][-1]["timestamp"]+=STEP
        with self.assertRaises(ValueError):review(**q)
