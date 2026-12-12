import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from datetime import datetime,timedelta
from copy import deepcopy
from fede_august_session_review422 import review
from fede_m3_dossier420 import M3Store
from test_fede_m3_economic421 import packet
from test_fede_2026_session_budget_review import fixture,report,AM
from fede_2026_opportunity_ledger_review import bounds

def empty(q):
    return review(ledger_inputs=q,stores=dict.fromkeys(("M1","M2","M3")),selection=dict.fromkeys(("M1","M2","M3")))
def context(q):
    z=fixture(model="M3");cut=datetime.fromisoformat(q["review"]["cut"]);z["as_of"]=cut
    for c in z["coverage"]:c["end"]=c["known_at"]=cut
    return z
class SessionTests(unittest.TestCase):
    def test_missing_dossier_not_absence(self):
        q=fixture(model="M1");r=empty(q)
        self.assertEqual(r["available_models"],["M1"]);self.assertIn("M1:available_without_dossier",r["blockers"])
        self.assertIsNone(r["selected_model"])
        q["coverage"]=[c for c in q["coverage"] if c["scope"]!="M1"]
        self.assertEqual(empty(q)["budget_review"]["ledger"]["model_states"]["M1"],"unresolved")
    def test_daily_vs_session(self):
        q=fixture("ASIA_PM","one_daily");q["execution_reports"]=[report(AM+timedelta(minutes=5))]
        self.assertIn("applicable_budget_consumed_reported",empty(q)["blockers"])
        q["budget_plan"]["value"]="one_each_session"
        self.assertNotIn("applicable_budget_consumed_reported",empty(q)["blockers"])
    def test_m3_saved_blockers_and_stale_revision(self):
        with TemporaryDirectory() as d:
            q=packet();z=context(q)
            with M3Store(Path(d)/"m3.db",create=True) as s:
                a=s.save(dict(dossier_id="a",expected_head=None,request=q))
                stores=dict(M1=None,M2=None,M3=s);sel=dict(M1=None,M2=None,M3=a["row_hash"])
                r=review(ledger_inputs=z,stores=stores,selection=sel)
                self.assertIn("M3:geometry_blockers:native_30s_prefix_unavailable",r["blockers"])
                self.assertIn("M3:opportunity_declarations_conflict_with_session",r["blockers"])
                self.assertFalse(r["comparison_ready"]);self.assertEqual(s.history(),[a])
                q["review"]["context"]["opportunities"]["M1"]=dict(value="no_entry",available_at=q["review"]["cut"],evidence_ref="fixture")
                b=s.save(dict(dossier_id="a",expected_head=a["row_hash"],request=q))
                with self.assertRaisesRegex(ValueError,"Superseded"):review(ledger_inputs=z,stores=stores,selection=sel)
                sel["M3"]=b["row_hash"];z["as_of"]+=timedelta(minutes=1)
                with self.assertRaisesRegex(ValueError,"cutoff"):review(ledger_inputs=z,stores=stores,selection=sel)
    def test_missed_prior_never_promoted(self):
        q=fixture(model="M1");start=bounds(q["day"],q["session"])[0]
        def event(oid,m,state,n):
            t=start+timedelta(minutes=n);return dict(opportunity_id=oid,model=m,state=state,event_at=t,known_at=t,evidence_ref="fixture")
        q["events"] += [event("a","M1","missed",3),event("b","M2","observed",4),event("b","M2","available",5)]
        r=empty(q);self.assertIn("prior_opportunity_not_resolved_as_no_entry",r["blockers"]);self.assertIsNone(r["selected_model"])

    def test_m2_real_store_and_identity(self):
        from fede_m2_dossier417 import M2Store
        from test_fede_m2_dossier417 import request
        with TemporaryDirectory() as d:
            q=request();cut=datetime.fromisoformat(q["review"]["cut"]);z=fixture(model="M2")
            from fede_2026_source_schedule import NY
            z["day"]=cut.astimezone(NY).date();z["as_of"]=cut;start=bounds(z["day"],z["session"])[0]
            for n,e in enumerate(z["events"],1):e["event_at"]=e["known_at"]=start+timedelta(minutes=n)
            for c in z["coverage"]:c.update(start=start,end=cut,known_at=cut)
            for k in ("budget_plan","day_suitability"):z[k]["known_at"]=start
            with M2Store(Path(d)/"m2.db",create=True) as s:
                a=s.save(dict(dossier_id="different",expected_head=None,request=q))
                r=review(ledger_inputs=z,stores=dict(M1=None,M2=s,M3=None),selection=dict(M1=None,M2=a["row_hash"],M3=None))
                self.assertIn("M2:dossier_opportunity_identity_mismatch",r["blockers"])
                self.assertIn("M2:economic_blockers:economic_declaration_missing",r["blockers"])
    def test_m1_real_store(self):
        import test_fede_m1_evidence_store as fixtures
        from fede_live_observer_store import ObserverStore
        from fede_m1_evidence_store import M1EvidenceStore
        from fede_m1_review_workflow import save_review
        from test_fede_live_observer_store import CFG
        f=fixtures.EvidenceTests();f.setUp();self.addCleanup(f.doCleanups)
        with ObserverStore(f.parent,**CFG) as o,M1EvidenceStore(f.path,o) as e:
            a=save_review(e,dict(**f.anchor,expected_head=None,review_inputs=dict(record_id=f.risk["record_id"],context_packet=f.risk["context_packet"])))
            z=deepcopy(f.risk["context_packet"]["ledger_inputs"])
            r=review(ledger_inputs=z,stores=dict(M1=e,M2=None,M3=None),selection=dict(M1=a["row_hash"],M2=None,M3=None))
            self.assertEqual(r["cases"]["M1"]["opportunity_id"],f.risk["record_id"])
            self.assertFalse(r["cases"]["M1"]["economic_present"])
            self.assertFalse(r["comparison_ready"])
            self.assertEqual(len(e.history()),1)

    def test_manifest_paths_and_wrong_revision(self):
        from fede_august_session_review422 import run_request
        import json
        with TemporaryDirectory() as d:
            p=Path(d);q=packet()
            with M3Store(p/"m3.db",create=True) as s:
                a=s.save(dict(dossier_id="a",expected_head=None,request=q))
            manifest=dict(ledger=json.loads(json.dumps(context(q),default=lambda x:x.isoformat())),
                dossiers=dict(M1=None,M2=None,M3=dict(database="m3.db",row_hash=a["row_hash"])))
            r=run_request(manifest,base_dir=p)
            self.assertEqual(r["cases"]["M3"]["row_hash"],a["row_hash"])
            from fede_local_journal_store import canonical
            self.assertEqual(json.loads(canonical(r)),r)
            self.assertFalse(r["execution_authorized"])
            manifest["dossiers"]["M3"]["row_hash"]="foreign"
            with self.assertRaisesRegex(ValueError,"Unknown"):run_request(manifest,base_dir=p)
