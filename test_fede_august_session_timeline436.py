import unittest
from copy import deepcopy
from datetime import datetime,timedelta,date
from tempfile import TemporaryDirectory
from pathlib import Path
from fede_august_session_timeline436 import review_timeline
from fede_2026_opportunity_ledger_review import bounds
from fede_m3_dossier420 import M3Store
from fede_local_journal_store import encode,digest
import test_fede_m3_half_economic435 as fixtures

# Import the fixture module instead of a TestCase symbol to prevent accidental discovery.
def ledger_fixture(cut):
    start,end=bounds(date(2026,11,9),"NY_AM")
    times=[start+timedelta(minutes=10),start+timedelta(minutes=20),cut,cut+timedelta(seconds=30)]
    def iso(t):return t.isoformat()
    events=[]
    for model,oid,t,final in (("M1","first",times[0],"rejected"),("M2","second",times[1],"rejected"),("M3","third",cut,"available")):
        events.extend(dict(model=model,opportunity_id=oid,state=state,event_at=iso(when),known_at=iso(when),evidence_ref="synthetic session review")
             for state,when in (("observed",t-timedelta(seconds=30)),(final,t)))
    events.append(dict(model="M3",opportunity_id="third",state="taken",event_at=iso(times[3]),known_at=iso(times[3]),evidence_ref="synthetic execution assertion; not actual trade"))
    coverage=[dict(scope=m,start=iso(start),end=iso(t),known_at=iso(t),evidence_ref="synthetic coverage")
      for t in times for m in ("M1","M2","M3","execution")]
    claim=lambda value:dict(value=value,known_at=iso(start),evidence_ref="synthetic declaration")
    return dict(day="2026-11-09",session="NY_AM",events=events,coverage=coverage,day_suitability=claim(True),
       budget_plan=claim("one_each_session"),execution_reports=[dict(trade_id="synthetic-fill",opportunity_id="third",event_at=iso(times[3]),known_at=iso(times[3]),evidence_ref="synthetic report")]),times
class TimelineTests(unittest.TestCase):
    def test_real_m3_and_three_model_ledger(self):
        fixtures.HalfEconomicTests.setUpClass()
        q=deepcopy(fixtures.HalfEconomicTests.p);cut=datetime.fromisoformat(q["review"]["cut"])
        ledger,times=ledger_fixture(cut)
        with TemporaryDirectory() as d:
            root=Path(d)
            with M3Store(root/"m3.db",create=True) as s:
                a=s.save(dict(dossier_id="third",expected_head=None,request=q))
            snapshots=[dict(cut=t.isoformat(),dossiers=dict(M1=None,M2=None,M3=None if t!=cut else dict(database="m3.db",row_hash=a["row_hash"]))) for t in times]
            req=dict(ledger=ledger,snapshots=snapshots)
            r=review_timeline(req,base_dir=root);frames=r["snapshots"]
            self.assertEqual(len(frames),4)
            self.assertEqual(frames[0]["model_states"],dict(M1="no_entry",M2="no_entry",M3="no_entry"))
            self.assertEqual(frames[2]["available_models"],["M3"])
            self.assertEqual(frames[2]["applicable_budget_status"],"not_consumed_reported")
            self.assertIn("M3:economic_blockers:planned_quantity_exceeds_budget",frames[2]["blockers"])
            self.assertIn("M3:economic_blockers:declared_tp_threshold_previously_reached",frames[2]["blockers"])
            self.assertEqual(frames[3]["applicable_budget_status"],"consumed_reported")
            self.assertIn("applicable_budget_consumed_reported",frames[3]["blockers"])
            self.assertFalse(r["backtest_trade"]);self.assertIsNone(r["selected_model"])
            short=review_timeline(dict(ledger=ledger,snapshots=snapshots[:3]),base_dir=root)
            self.assertEqual(short["snapshots"],frames[:3])
            # Remove future-known report/event and future coverage entirely: same prefix.
            z=deepcopy(req);z["snapshots"]=snapshots[:3];z["ledger"]["execution_reports"]=[]
            for k in ("events","coverage"):
                z["ledger"][k]=[v for v in ledger[k] if datetime.fromisoformat(v["known_at"])<=cut]
            self.assertEqual(review_timeline(z,base_dir=root),short)
            with M3Store(root/"m3.db") as s:self.assertEqual(s.history(),[a])
            print("TIMELINE",[(f["cut"],f["model_states"],f["applicable_budget_status"],len(f["blockers"])) for f in frames],flush=True)
    def test_missing_coverage_and_clock(self):
        cut=datetime.fromisoformat("2026-11-09T15:10:30+00:00");ledger,times=ledger_fixture(cut)
        ledger["coverage"]=[c for c in ledger["coverage"] if c["scope"]!="M1"]
        s=dict(cut=times[0].isoformat(),dossiers=dict(M1=None,M2=None,M3=None))
        q=dict(ledger=ledger,snapshots=[s]);r=review_timeline(q)
        self.assertEqual(r["snapshots"][0]["model_states"]["M1"],"unresolved")
        for snaps in ([s,s],[dict(s,cut=times[1].isoformat()),s]):
            with self.assertRaisesRegex(ValueError,"chronological"):review_timeline(dict(q,snapshots=snaps))
