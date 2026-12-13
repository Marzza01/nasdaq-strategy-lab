import unittest,json
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch
from tempfile import TemporaryDirectory
from fede_august_session_review422 import run_request
from fede_august_session_m2_diagnostic504 import derive as m2
from fede_august_session_m3_diagnostic507 import derive as m3
from fede_august_session_m1_diagnostic505 import derive as m1
from fede_local_journal_store import canonical,digest,encode
from test_fede_august_session_m2_diagnostic504 import DiagnosticTests as M2Fixture
from test_fede_august_session_m1_diagnostic505 import ReceiptTests
from test_fede_august_session_m3_diagnostic507 import make_manifest,missing_request,synthetic_requests
from fede_m2_dossier417 import M2Store
from fede_august_session_panel423 import AugustSessionPanel

class CompleteTests(unittest.TestCase):
    def check(self,manifest,p,model,derive):
        base=run_request(manifest,base_dir=p)
        expected=derive(manifest,p)
        r=run_request(manifest,base_dir=p,include_complete=True)
        self.assertEqual(r["session_review"],base)
        self.assertEqual(r["diagnostics"][model]["diagnostic"],expected[model.lower()])
        self.assertEqual(r["diagnostics"][model]["status"],expected["status"])
        self.assertEqual(r["precedence"]["current_budget_sha256"],digest(base["budget_review"]))
        self.assertEqual(r["review_sha256"],digest({k:v for k,v in r.items() if k!="review_sha256"}))
        self.assertFalse(r["execution_authorized"])
        self.assertFalse(r["atomic_cross_store_snapshot"])
        return r
    def test_m1(self):
        ReceiptTests.setUpClass()
        self.addCleanup(ReceiptTests.tearDownClass)
        r=self.check(ReceiptTests.manifest,ReceiptTests.p,"M1",m1)
        self.assertEqual(r["diagnostics"]["M1"]["diagnostic"]["receipt_delay_seconds"],3)
    def test_m2_and_export(self):
        f=M2Fixture();f.setUp();self.addCleanup(f.doCleanups)
        before=f.db.read_bytes()
        r=self.check(f.manifest,f.p,"M2",m2)
        from types import SimpleNamespace
        from unittest.mock import Mock
        # Test actual panel export method without constructing native widgets.
        path=f.p/"manifest.json";path.write_text(canonical(f.manifest),encoding="utf-8")
        panel=SimpleNamespace(path=path,require=lambda:r["session_review"],invalidate=Mock(),request_digest=digest(f.manifest),complete_result=None)
        dest=f.p/"full.json"
        self.assertEqual(AugustSessionPanel.export_complete_path(panel,dest),r)
        self.assertEqual(json.loads(dest.read_text()),r)
        self.assertEqual(before,f.db.read_bytes())
        with self.assertRaises(FileExistsError):AugustSessionPanel.export_complete_path(panel,dest)
        q=deepcopy(f.row["request"]);q["review"]["context"]["opportunities"]["M1"]=dict(value="no_entry",available_at=q["review"]["cut"],evidence_ref="synthetic")
        with M2Store(f.db) as s:s.save(dict(dossier_id="a",expected_head=f.row["row_hash"],request=q))
        with self.assertRaisesRegex(ValueError,"Superseded"):AugustSessionPanel.export_complete_path(panel,f.p/"stale.json")
        self.assertFalse((f.p/"stale.json").exists())
    def test_m3_missing_and_synthetic(self):
        for q in [missing_request(),*(packet for _,packet in synthetic_requests())]:
            with TemporaryDirectory() as tmp:
                p=Path(tmp);m,_=make_manifest(p,q)
                r=self.check(m,p,"M3",m3)
                self.assertIn(r["diagnostics"]["M3"]["status"],("missing","synthetic"))
    def test_optional_position_lifecycle_is_identity_bound(self):
        from unittest.mock import patch
        from datetime import datetime
        from test_fede_2026_position_budget_lifecycle import fixture as lifecycle_fixture
        from fede_2026_position_budget_lifecycle import review as lifecycle_review
        from fede_2026_session_budget_review import review_budget
        from fede_august_session_complete516 import project,decode_position_lifecycle,project_position_lifecycle
        from fede_local_journal_store import canonical,digest,encode
        q=lifecycle_fixture()
        risk=q["risk_inputs"];ctx=risk["context_packet"]["context"];inputs=q["ledger_inputs"]
        block=dict(risk_inputs=risk,binding=q["binding"],closure=None)
        decoded=decode_position_lifecycle(json.loads(canonical(encode(block))))
        budget=review_budget(**inputs)
        row_hash="selected-row"
        case=dict(model=ctx["model"],opportunity_id=ctx["opportunity_id"],instrument=ctx["instrument"],
            feed_id=ctx["feed_id"],cut=inputs["as_of"].isoformat(),row_hash=row_hash)
        base=dict(budget_review=budget,cases=dict(M1=case,M2=None,M3=None),cut=inputs["as_of"].isoformat(),review_sha256="parent-session")
        selected=dict(M1=row_hash,M2=None,M3=None)
        rows=dict(M1=[dict(row_hash=row_hash)])
        expected=lifecycle_review(risk_inputs=decoded["risk_inputs"],ledger_inputs=inputs,
            binding=decoded["binding"],closure=None)
        with patch("fede_august_session_complete516.precedence",return_value={"current_budget_sha256":digest(budget)}):
            with patch("fede_august_session_complete516.m1",return_value={"association_status":"retrospective_association"}):
                result=project(base,inputs,dict(M1=object(),M2=None,M3=None),selected,rows,position_lifecycle=decoded)
        joined=result["position_lifecycle"]
        self.assertEqual(result["format"],"fede_august_complete_review_with_position_lifecycle/v1")
        self.assertEqual(joined["model"],"M1");self.assertEqual(joined["dossier_row_hash"],row_hash)
        self.assertEqual(joined["review"],expected)
        self.assertFalse(joined["account_authenticated"])
        self.assertFalse(joined["broker_execution_authenticated"])
        self.assertFalse(joined["execution_authorized"])
        self.assertEqual(result["review_sha256"],digest({k:v for k,v in result.items() if k!="review_sha256"}))
        bad=decode_position_lifecycle(json.loads(canonical(encode(block))))
        bad["risk_inputs"]["context_packet"]["context"]["feed_id"]="other"
        with self.assertRaisesRegex(ValueError,"exactly one selected"):project_position_lifecycle(base,inputs,selected,bad)
        with self.assertRaisesRegex(ValueError,"exactly one selected"):project_position_lifecycle(base,inputs,dict(M1=None,M2=None,M3=None),decoded)
        with self.assertRaisesRegex(ValueError,"complete review"):run_request({"ledger":{},"dossiers":dict(M1=None,M2=None,M3=None),"position_lifecycle":block})
        manifest=dict(ledger=encode(inputs),dossiers=dict(M1=None,M2=None,M3=None),
            position_lifecycle=encode(block))
        captured={}
        def fake_project(base0,inputs0,stores0,selected0,rows0,position_lifecycle=None):
            captured["block"]=position_lifecycle
            return {"format":"test_complete/v1","position_lifecycle_received":position_lifecycle is not None}
        with patch("fede_august_session_review422.review",return_value=base):
            with patch("fede_august_session_complete516.project",side_effect=fake_project):
                exported=run_request(manifest,include_complete=True)
        self.assertTrue(exported["position_lifecycle_received"])
        self.assertEqual(captured["block"]["risk_inputs"]["context_packet"]["context"]["day"],ctx["day"])
    def test_native_panel_loads_and_displays_optional_position_lifecycle(self):
        from types import SimpleNamespace
        from unittest.mock import Mock
        from fede_august_session_panel423 import AugustSessionPanel
        from fede_local_journal_store import digest
        with TemporaryDirectory() as tmp:
            p=Path(tmp)/"manifest.json"
            manifest=dict(ledger={},dossiers=dict(M1=None,M2=None,M3=None),position_lifecycle={"risk_inputs":{},"binding":{},"closure":None})
            p.write_text(canonical(manifest),encoding="utf-8")
            session=dict(cut="2026-08-20T14:00:00+00:00",session="NY_AM",blockers=[],
                budget_review={"budget_mode":"one_each_session","applicable_budget_status":"consumed_reported",
                    "ledger":{"model_states":dict(M1="available",M2="no_entry",M3="no_entry")}},
                cases=dict(M1=None,M2=None,M3=None),comparison_ready=False,review_sha256="session")
            lifecycle=dict(model="M1",opportunity_id="a",dossier_row_hash="row",
                review=dict(entry_reported=True,ledger_execution_linked=True,later_ledger_budget="consumed_reported",
                    reported_remaining_contracts=2,closure_reason_reported=None,blockers=["position_reported_open"],
                    broker_execution_authenticated=False,execution_authorized=False))
            complete=dict(session_review=session,position_lifecycle=lifecycle,review_sha256="complete")
            class Status:
                def set(self,value):self.value=value
            panel=SimpleNamespace(path=None,result=None,complete_result=None,request_digest=None,
                diagnostic=None,m1_diagnostic=None,m3_diagnostic=None,status=Status(),output=None,
                require=lambda:session,invalidate=Mock(),summary=Mock(return_value="summary"),
                display=lambda value:value)
            with patch("fede_august_session_panel423.run_request",return_value=complete) as run:
                loaded=AugustSessionPanel.load_path(panel,p)
            self.assertEqual(loaded,session)
            self.assertTrue(run.call_args.kwargs["include_complete"])
            self.assertEqual(panel.result,session)
            self.assertEqual(panel.complete_result,complete)
            self.assertEqual(panel.request_digest,digest(manifest))
            self.assertEqual(AugustSessionPanel.position_lifecycle_summary(panel)["reported_remaining_contracts"],2)
            self.assertEqual(AugustSessionPanel.detail(panel),complete)
            with patch("fede_august_session_panel423.run_request",return_value=complete) as run:
                dest=Path(tmp)/"complete.json"
                exported=AugustSessionPanel.export_complete_path(panel,dest)
            self.assertTrue(run.call_args.kwargs["include_complete"])
            self.assertEqual(json.loads(dest.read_text()),complete)
            self.assertEqual(exported,complete)
            manifest["position_lifecycle"]["binding"]["trade_id"]="changed"
            p.write_text(canonical(manifest),encoding="utf-8")
            with self.assertRaisesRegex(ValueError,"solicitud cambio"):
                AugustSessionPanel.export_complete_path(panel,Path(tmp)/"stale.json")

            plain=Path(tmp)/"plain_manifest.json"
            plain.write_text(canonical({"ledger":{},"dossiers":dict(M1=None,M2=None,M3=None)}),encoding="utf-8")
            with patch("fede_august_session_panel423.run_request",return_value=session) as run:
                AugustSessionPanel.load_path(panel,plain)
            self.assertFalse(run.call_args.kwargs["include_complete"])
            self.assertIsNone(panel.complete_result)

    def test_persisted_m2_position_lifecycle_end_to_end_through_panel(self):
        from copy import deepcopy
        from datetime import timedelta
        from types import SimpleNamespace
        from test_fede_2026_position_budget_lifecycle import fixture as lifecycle_fixture
        from test_fede_2026_bound_context_review import packet as bound_packet
        from fede_august_session_review422 import decode_ledger
        from fede_2026_bound_context_review import context_identity,budget_binding,digest as context_digest
        from fede_2026_risk_position_review import review_plan
        from fede_2026_session_budget_review import review_budget
        from fede_local_journal_store import encode
        from fede_august_session_panel423 import AugustSessionPanel
        f=M2Fixture();f.setUp();self.addCleanup(f.doCleanups)
        later=decode_ledger(f.manifest["ledger"]);cut=later["as_of"]
        q=lifecycle_fixture();ri=q["risk_inputs"]
        cp=bound_packet(model="M2",session=later["session"]);ctx=cp["context"]
        ctx.update(day=later["day"],as_of=cut-timedelta(seconds=20),opportunity_id="a",
            instrument=f.row["result"]["instrument"],feed_id=f.row["result"]["feed_id"],trigger_seconds=60)
        pre=deepcopy(later);pre["as_of"]=ctx["as_of"]
        pre["events"]=[
            dict(opportunity_id="a",model="M2",state="observed",event_at=ctx["as_of"]-timedelta(seconds=60),known_at=ctx["as_of"]-timedelta(seconds=60),evidence_ref="synthetic"),
            dict(opportunity_id="a",model="M2",state="available",event_at=ctx["as_of"]-timedelta(seconds=30),known_at=ctx["as_of"]-timedelta(seconds=30),evidence_ref="synthetic")]
        for c in pre["coverage"]:c["end"]=c["known_at"]=ctx["as_of"]
        pre["execution_reports"]=[]
        cp["ledger_inputs"]=pre
        _,h=context_identity(ctx)
        for v in cp["conditions"].values():v.update(context_sha256=h,available_at=ctx["as_of"])
        cp["trigger_coverage"].update(context_sha256=h,available_at=ctx["as_of"])
        cp["budget_scope"]=budget_binding(context=ctx,ledger_inputs=pre,known_at=ctx["as_of"],
            evidence_ref="synthetic coverage",all_account_instruments=True)
        ri["context_packet"]=cp
        ri["plan"]["context_sha256"]=h;ri["plan"]["known_at"]=ctx["as_of"]
        rr=review_plan(context_packet=cp,plan=ri["plan"])
        pos=ri["position"];old=pos["entry_fill"]["at"];entry=cut-timedelta(seconds=10);delta=entry-old
        pos["as_of"]=cut;pos["order"]["requested_at"]+=delta
        pos["entry_fill"]["at"]+=delta;pos["entry_fill"]["known_at"]+=delta
        pos["plan"]["known_at"]=ctx["as_of"]
        ri["position_binding"].update(risk_plan_sha256=rr["risk_plan_sha256"],
            budget_snapshot_sha256=rr["budget_snapshot_sha256"],known_at=pos["entry_fill"]["known_at"])
        later["events"]=deepcopy(pre["events"])+[
            dict(opportunity_id="a",model="M2",state="taken",event_at=entry,known_at=entry,evidence_ref="synthetic")]
        for c in later["coverage"]:c["end"]=c["known_at"]=cut
        later["execution_reports"]=[dict(trade_id=ri["position_binding"]["trade_id"],
            opportunity_id="a",event_at=entry,known_at=entry,evidence_ref="synthetic")]
        binding=dict(account_scope=ctx["account_scope"],context_sha256=h,
            risk_plan_sha256=rr["risk_plan_sha256"],trade_id=ri["position_binding"]["trade_id"],
            budget_sha256=context_digest(review_budget(**later)),known_at=cut,evidence_ref="synthetic")
        block=dict(risk_inputs=ri,binding=binding,closure=None)
        manifest=dict(ledger=encode(later),dossiers=deepcopy(f.manifest["dossiers"]),
            position_lifecycle=encode(block))
        path=f.p/"position_manifest.json";path.write_text(canonical(manifest),encoding="utf-8")
        class Status:
            def set(self,value):self.value=value
        panel=SimpleNamespace(path=None,result=None,complete_result=None,request_digest=None,
            diagnostic=None,m1_diagnostic=None,m3_diagnostic=None,status=Status(),output=None,
            ui=SimpleNamespace(put=lambda widget,value:None),display=lambda value:value)
        panel.invalidate=lambda message:AugustSessionPanel.invalidate(panel,message)
        panel.require=lambda:panel.result
        panel.position_lifecycle_summary=lambda:AugustSessionPanel.position_lifecycle_summary(panel)
        panel.summary=lambda:AugustSessionPanel.summary(panel)
        loaded=AugustSessionPanel.load_path(panel,path)
        self.assertEqual(loaded,panel.result)
        self.assertEqual(panel.complete_result["format"],"fede_august_complete_review_with_position_lifecycle/v1")
        summary=AugustSessionPanel.position_lifecycle_summary(panel)
        self.assertEqual(summary["model"],"M2")
        self.assertTrue(summary["ledger_execution_linked"])
        self.assertEqual(summary["reported_remaining_contracts"],3)
        self.assertIn("position_reported_open",summary["blockers"])
        m1_diagnostic=AugustSessionPanel.show_m1_diagnostic(panel)
        m2_diagnostic=AugustSessionPanel.show_diagnostic(panel)
        m3_diagnostic=AugustSessionPanel.show_m3_diagnostic(panel)
        self.assertEqual(m1_diagnostic["status"],"no_m1_dossier")
        self.assertEqual(m2_diagnostic["status"],"retrospective_association")
        self.assertEqual(m3_diagnostic["status"],"no_m3_dossier")
        self.assertEqual(m1_diagnostic["parent_session_sha256"],panel.result["review_sha256"])
        self.assertEqual(m2_diagnostic["parent_session_sha256"],panel.result["review_sha256"])
        self.assertEqual(m3_diagnostic["parent_session_sha256"],panel.result["review_sha256"])
        full=AugustSessionPanel.detail(panel)
        self.assertEqual(full["position_lifecycle"]["dossier_row_hash"],f.row["row_hash"])
        dest=f.p/"position_complete.json"
        exported=AugustSessionPanel.export_complete_path(panel,dest)
        self.assertEqual(exported,full)
        self.assertEqual(AugustSessionPanel.export_m1_diagnostic_path(panel,f.p/"m1-diagnostic.json"),m1_diagnostic)
        self.assertEqual(AugustSessionPanel.export_diagnostic_path(panel,f.p/"m2-diagnostic.json"),m2_diagnostic)
        self.assertEqual(AugustSessionPanel.export_m3_diagnostic_path(panel,f.p/"m3-diagnostic.json"),m3_diagnostic)
        self.assertEqual(json.loads(dest.read_text()),full)
        self.assertFalse(exported["position_lifecycle"]["execution_authorized"])
        self.assertFalse(exported["position_lifecycle"]["broker_execution_authenticated"])
        self.assertTrue(exported["position_lifecycle"]["review"]["ledger_execution_linked"])
        self.assertIn("reported_entry_consumes_session_slot",exported["position_lifecycle"]["review"]["blockers"])
        self.assertFalse(exported["execution_authorized"])
        self.assertEqual(exported["review_sha256"],digest({k:v for k,v in exported.items() if k!="review_sha256"}))

    def test_empty(self):
        with TemporaryDirectory() as tmp:
            p=Path(tmp);m,_=make_manifest(p,missing_request());m["dossiers"]=dict.fromkeys(("M1","M2","M3"))
            r=run_request(m,base_dir=p,include_complete=True)
            self.assertTrue(all(d["status"]=="no_dossier" and d["diagnostic"] is None for d in r["diagnostics"].values()))
            self.assertIsNone(r["selected_model"])
if __name__=="__main__":unittest.main()
