import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from fractions import Fraction
from fede_m3_halfminute434 import replay,STEP
from fede_m3_dossier420 import M3Store,checklist,backup,restore
from fede_2026_m3_destination_poi_review import inventory
from fede_local_journal_store import encode,digest
from test_fede_m3_halfminute434 import market_fixture
from fede_day17_19_execution_review import ticks

class HalfEconomicTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        q=market_fixture();side=q["side"];b=q["tape"]["bars"][-1]
        _,zs=inventory(bars=q["bars"],decision=q["cut"]-STEP,direction=side)
        z=next(z for z in zs if z["id"]==q["selection"]["destination_id"])
        near=z["lower"] if side==1 else z["upper"]
        extreme=b["low"] if side==1 else b["high"]
        # Retrospective hypothetical plan only. Keep destination ahead of entry.
        entry=near-side*1
        if side*(entry-extreme)<=0:
            # Use a completed historical half with a sufficiently adverse extreme.
            b=next(b for b in q["tape"]["bars"] if side*(entry-(b["low"] if side==1 else b["high"]))>0)
        cls.p=dict(instrument="MNQ",feed_id=q["tape"]["feed_id"],review_version=2,review=encode(q))
        cls.p["economic_plan"]=dict(known_at=q["cut"].isoformat(),evidence_ref="hypothetical fixture",
          destination_id=z["id"],trigger="close",entry_reference=str(entry),take_profit=str(near),
          stop_bar=b["timestamp"].isoformat(),stop_cadence_seconds=30,stop_buffer_ticks=1,equity_usd="50000",
          risk_percent="0.5",contracts=2,entry_fee_per_contract="0.5",exit_fee_per_contract="0.5",
          entry_slippage_ticks=1,exit_slippage_ticks=1)
    def test_economics(self):
        r=replay(self.p);e=r["economic"];q=self.p["review"];p=self.p["economic_plan"]
        self.assertEqual(e["format"],"fede_august_m3_economic/v2")
        side=q["side"];b=next(b for b in q["tape"]["bars"] if b["timestamp"]==p["stop_bar"])
        stop=ticks(b["low" if side==1 else "high"])-side
        unit=Fraction(side*(ticks(p["entry_reference"])-stop),2)+2
        self.assertEqual(e["initial_stop_ticks"],stop)
        self.assertEqual(e["risk"]["per_contract_usd_exact"],str(unit))
        self.assertEqual(e["risk"]["total_usd_exact"],str(2*unit))
        self.assertEqual(e["risk"]["maximum_whole_contracts"],250//unit)
        self.assertEqual(e["break_even"]["offset_ticks"],4)
        self.assertEqual(e["trigger_prefix_sha256"],r["sequence"]["trigger"]["prefix_sha256"])
        self.assertIn("destination_not_unreached_ahead",e["blockers"])
        self.assertFalse(e["execution_authorized"])
        self.assertEqual(e["economic_sha256"],digest({k:v for k,v in e.items() if k!="economic_sha256"}))
        print("ECON",q["cut"],"stop cadence",e["stop_reference"]["cadence_seconds"],"unit",unit,"total",2*unit,"blockers",e["blockers"],flush=True)
    def test_reject_future_and_wrong_cadence(self):
        for key,val in (("stop_bar",self.p["review"]["cut"]),("stop_cadence_seconds",15),("known_at","2026-11-09T15:11:00+00:00"),("destination_id","foreign")):
            q=deepcopy(self.p);q["economic_plan"][key]=val
            with self.assertRaises(ValueError):replay(q)
        q=deepcopy(self.p);q["economic_plan"]["stop_cadence_seconds"]=60
        q["economic_plan"]["stop_bar"]=q["review"]["tape"]["bars"][-1]["timestamp"]
        with self.assertRaisesRegex(ValueError,"Stop reference unavailable"):replay(q)
    def test_persistence(self):
        q=deepcopy(self.p);old={k:v for k,v in q.items() if k!="economic_plan"}
        with TemporaryDirectory() as d:
            p=Path(d)
            with M3Store(p/"m3.db",create=True) as s:
                a=s.save(dict(dossier_id="half",expected_head=None,request=old))
                b=s.save(dict(dossier_id="half",expected_head=a["row_hash"],request=q))
                self.assertEqual(a["result"]["sequence"],b["result"]["sequence"])
                self.assertEqual(checklist(s,b["row_hash"])["economic_review_sha256"],b["result"]["economic"]["economic_sha256"])
                with self.assertRaisesRegex(ValueError,"Economic plan"):s.save(dict(dossier_id="half",expected_head=b["row_hash"],request=old))
            backup(p/"m3.db",p/"archive.json");restore(p/"archive.json",p/"copy.db")
            with M3Store(p/"copy.db") as s:self.assertEqual(s.history(),[a,b])
