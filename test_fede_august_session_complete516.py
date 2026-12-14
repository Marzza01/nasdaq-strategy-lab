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
        panel.invalidate.assert_not_called()
        q=deepcopy(f.row["request"]);q["review"]["context"]["opportunities"]["M1"]=dict(value="no_entry",available_at=q["review"]["cut"],evidence_ref="synthetic")
        with M2Store(f.db) as s:s.save(dict(dossier_id="a",expected_head=f.row["row_hash"],request=q))
        with self.assertRaisesRegex(ValueError,"Superseded"):AugustSessionPanel.export_complete_path(panel,f.p/"stale.json")
        self.assertFalse((f.p/"stale.json").exists())
        panel.invalidate.assert_called_once()
    def test_complete_export_validation_failure_clears_cached_state(self):
        from unittest.mock import Mock
        for failure in ("missing","malformed","replay"):
            with self.subTest(failure=failure),TemporaryDirectory() as tmp:
                p=Path(tmp);path=p/"manifest.json";dest=p/"export.json"
                manifest=dict(ledger={},dossiers=dict(M1=None,M2=None,M3=None))
                if failure!="missing":
                    path.write_text("{" if failure=="malformed" else canonical(manifest),encoding="utf-8")
                panel=AugustSessionPanel.__new__(AugustSessionPanel)
                panel.path=path;panel.result={"review_sha256":"synthetic"}
                panel.complete_result={"session_review":panel.result}
                panel.request_digest=digest(manifest)
                panel.diagnostic=panel.m1_diagnostic=panel.m3_diagnostic={"synthetic":True}
                panel.status=Mock();panel.ui=Mock();panel.output=object()
                expected_error=FileNotFoundError if failure=="missing" else ValueError
                with patch("fede_august_session_panel423.run_request",side_effect=ValueError("synthetic replay failure")) as replay:
                    with self.assertRaises(expected_error):
                        panel.export_complete_path(dest)
                    if failure=="replay":
                        replay.assert_called_once_with(manifest,base_dir=p,include_complete=True)
                    else:replay.assert_not_called()
                for field in ("result","complete_result","request_digest","diagnostic","m1_diagnostic","m3_diagnostic"):
                    self.assertIsNone(getattr(panel,field),field)
                panel.ui.put.assert_called_once_with(panel.output,"")
                panel.status.set.assert_called_once()
                self.assertEqual(panel.path,path)
                self.assertFalse(dest.exists())
                with self.assertRaisesRegex(ValueError,"No hay revision conjunta vigente"):
                    panel.export_complete_path(dest)
                self.assertFalse(dest.exists())
    def test_individual_diagnostic_replay_invalidates_stale_review(self):
        from unittest.mock import Mock
        routes=(
            ("fede_august_session_m1_diagnostic505","show_m1_diagnostic","export_m1_diagnostic_path","m1_diagnostic"),
            ("fede_august_session_m2_diagnostic504","show_diagnostic","export_diagnostic_path","diagnostic"),
            ("fede_august_session_m3_diagnostic507","show_m3_diagnostic","export_m3_diagnostic_path","m3_diagnostic"))
        for module,show,export,field in routes:
            for action in ("show","export"):
                for failure in ("manifest_changed","missing","parent_changed","replay_error","diagnostic_changed"):
                    if action=="show" and failure=="diagnostic_changed":continue
                    with self.subTest(model=field,action=action,failure=failure),TemporaryDirectory() as tmp:
                        p=Path(tmp);path=p/"manifest.json";dest=p/"diagnostic.json"
                        manifest=dict(ledger={},dossiers=dict(M1=None,M2=None,M3=None),scenario_adjudications={})
                        path.write_text(canonical(manifest),encoding="utf-8")
                        panel=AugustSessionPanel.__new__(AugustSessionPanel)
                        panel.path=path;panel.result={"review_sha256":"parent"}
                        panel.complete_result={"session_review":panel.result}
                        panel.request_digest=digest(manifest)
                        expected=dict(parent_session_sha256="parent",status="synthetic")
                        panel.diagnostic=panel.m1_diagnostic=panel.m3_diagnostic=expected
                        panel.status=Mock();panel.ui=Mock();panel.output=object()
                        if failure=="manifest_changed":
                            changed=deepcopy(manifest);changed["scenario_adjudications"]["changed"]=True
                            path.write_text(canonical(changed),encoding="utf-8")
                        elif failure=="missing":path.unlink()
                        replayed=deepcopy(expected)
                        if failure=="parent_changed":replayed["parent_session_sha256"]="other"
                        if failure=="diagnostic_changed":replayed["status"]="different"
                        with patch(module+".derive",return_value=replayed,
                            side_effect=ValueError("synthetic replay error") if failure=="replay_error" else None) as replay:
                            with self.assertRaises(FileNotFoundError if failure=="missing" else ValueError):
                                if action=="show":getattr(panel,show)()
                                else:getattr(panel,export)(dest)
                            if failure in ("manifest_changed","missing"):replay.assert_not_called()
                            else:replay.assert_called_once_with(manifest,p)
                        for key in ("result","complete_result","request_digest","diagnostic","m1_diagnostic","m3_diagnostic"):
                            self.assertIsNone(getattr(panel,key),key)
                        panel.ui.put.assert_called_once_with(panel.output,"")
                        self.assertFalse(dest.exists())

    def test_individual_diagnostic_valid_export_and_collision(self):
        from unittest.mock import Mock
        routes=(
            ("fede_august_session_m1_diagnostic505","show_m1_diagnostic","export_m1_diagnostic_path","m1_diagnostic"),
            ("fede_august_session_m2_diagnostic504","show_diagnostic","export_diagnostic_path","diagnostic"),
            ("fede_august_session_m3_diagnostic507","show_m3_diagnostic","export_m3_diagnostic_path","m3_diagnostic"))
        for module,show,export,field in routes:
            with self.subTest(model=field),TemporaryDirectory() as tmp:
                p=Path(tmp);path=p/"manifest.json";dest=p/"diagnostic.json"
                manifest=dict(ledger={},dossiers=dict(M1=None,M2=None,M3=None))
                path.write_text(canonical(manifest),encoding="utf-8")
                panel=AugustSessionPanel.__new__(AugustSessionPanel)
                panel.path=path;parent={"review_sha256":"parent"};panel.result=parent
                panel.complete_result=None;panel.request_digest=digest(manifest)
                panel.diagnostic=panel.m1_diagnostic=panel.m3_diagnostic=None
                panel.status=Mock();panel.ui=Mock();panel.output=object()
                expected=dict(parent_session_sha256="parent",status="synthetic")
                with patch(module+".derive",return_value=expected) as replay:
                    with self.assertRaisesRegex(ValueError,"Visualice IFVG"):
                        getattr(panel,export)(dest)
                    replay.assert_not_called()
                    self.assertEqual(getattr(panel,show)(),expected)
                    self.assertEqual(getattr(panel,field),expected)
                    self.assertEqual(getattr(panel,export)(dest),expected)
                    self.assertEqual(json.loads(dest.read_text(encoding="utf-8")),expected)
                    with self.assertRaises(FileExistsError):getattr(panel,export)(dest)
                    self.assertEqual(replay.call_count,3)
                self.assertEqual(panel.result,parent)
                self.assertEqual(getattr(panel,field),expected)
                self.assertEqual(json.loads(dest.read_text(encoding="utf-8")),expected)
                panel.status.set.assert_not_called()

    def test_failed_import_clears_state_and_refresh_recovers(self):
        from unittest.mock import Mock
        for failure in ("malformed","replay","summary"):
            with self.subTest(failure=failure),TemporaryDirectory() as tmp:
                p=Path(tmp);path=p/"manifest.json";dest=p/"stale.json"
                manifest=dict(ledger={},dossiers=dict(M1=None,M2=None,M3=None))
                path.write_text(canonical(manifest),encoding="utf-8")
                session=dict(cut="2026-08-20T14:00:00+00:00",session="NY_AM",blockers=[],
                    budget_review=dict(budget_mode="one_each_session",applicable_budget_status="unresolved",
                        ledger=dict(model_states=dict(M1="unresolved",M2="unresolved",M3="unresolved"))),
                    cases=dict(M1=None,M2=None,M3=None),comparison_ready=False,review_sha256="fresh")
                panel=AugustSessionPanel.__new__(AugustSessionPanel)
                panel.status=Mock();panel.ui=Mock();panel.output=object()
                panel.path=p/"old.json";panel.result={"review_sha256":"old"}
                panel.complete_result={"session_review":panel.result}
                panel.request_digest="old";panel.diagnostic=panel.m1_diagnostic=panel.m3_diagnostic={"old":True}
                if failure=="malformed":path.write_text("{",encoding="utf-8")
                invalid=deepcopy(session)
                if failure=="summary":invalid.pop("budget_review")
                with patch("fede_august_session_panel423.run_request",return_value=invalid,
                    side_effect=ValueError("synthetic replay failure") if failure=="replay" else None) as replay:
                    with self.assertRaises(KeyError if failure=="summary" else ValueError):
                        panel.load_path(path)
                    if failure=="malformed":replay.assert_not_called()
                    else:replay.assert_called_once_with(manifest,base_dir=p,include_complete=False)
                for field in ("result","complete_result","request_digest","diagnostic","m1_diagnostic","m3_diagnostic"):
                    self.assertIsNone(getattr(panel,field),field)
                self.assertEqual(panel.path,path.resolve())
                panel.ui.put.assert_called_with(panel.output,"")
                panel.status.set.assert_called_with("Revision no valida; exportacion deshabilitada.")
                with self.assertRaisesRegex(ValueError,"No hay revision conjunta vigente"):
                    panel.export_complete_path(dest)
                self.assertFalse(dest.exists())
                path.write_text(canonical(manifest),encoding="utf-8")
                with patch("fede_august_session_panel423.run_request",return_value=session) as replay:
                    self.assertEqual(panel.refresh(),session)
                    replay.assert_called_once_with(manifest,base_dir=p,include_complete=False)
                self.assertEqual(panel.request_digest,digest(manifest))
                self.assertIsNone(panel.complete_result)
                for field in ("diagnostic","m1_diagnostic","m3_diagnostic"):
                    self.assertIsNone(getattr(panel,field),field)
                displayed=json.loads(panel.ui.put.call_args.args[1])
                self.assertEqual(displayed["review_sha256"],"fresh")
                self.assertIsNone(displayed["position_lifecycle"])
                self.assertIsNone(displayed["scenario_precedence"])
                self.assertFalse(displayed["execution_authorized"])

    def test_import_switches_between_complete_and_plain_manifests(self):
        from unittest.mock import Mock
        with TemporaryDirectory() as tmp:
            p=Path(tmp);first=p/"complete.json";second=p/"plain.json"
            plain=dict(ledger={},dossiers=dict(M1=None,M2=None,M3=None))
            manifest=dict(plain,scenario_adjudications={})
            first.write_text(canonical(manifest),encoding="utf-8")
            second.write_text(canonical(plain),encoding="utf-8")
            session=dict(cut="2026-08-20T14:00:00+00:00",session="NY_AM",blockers=[],
                budget_review=dict(budget_mode="one_each_session",applicable_budget_status="unresolved",
                    ledger=dict(model_states=dict(M1="unresolved",M2="unresolved",M3="unresolved"))),
                cases=dict(M1=None,M2=None,M3=None),comparison_ready=False,review_sha256="session")
            scenario=dict(review=dict(status="session_trade_status_unresolved",
                opportunity_states=dict(M1="unresolved",M2="unresolved",M3="unresolved"),
                trade_already_taken=None,day_conditions_good=None,selected_scenario_for_manual_review=None,
                missed_earlier_opportunities=[],m3_no_entry_fallback_satisfied=False,
                m3_after_missed_requires_adjudication=False))
            complete=dict(session_review=session,scenario_precedence=scenario,review_sha256="complete")
            panel=AugustSessionPanel.__new__(AugustSessionPanel)
            panel.status=Mock();panel.ui=Mock();panel.output=object()
            for path,request,result,is_complete in ((first,manifest,complete,True),
                (second,plain,session,False),(first,manifest,complete,True)):
                panel.diagnostic=panel.m1_diagnostic=panel.m3_diagnostic={"old":True}
                with patch("fede_august_session_panel423.run_request",return_value=result) as replay:
                    self.assertEqual(panel.load_path(path),session)
                    replay.assert_called_once_with(request,base_dir=p,include_complete=is_complete)
                self.assertEqual(panel.path,path.resolve())
                self.assertEqual(panel.request_digest,digest(request))
                self.assertEqual(panel.complete_result,complete if is_complete else None)
                for field in ("diagnostic","m1_diagnostic","m3_diagnostic"):
                    self.assertIsNone(getattr(panel,field),field)
                displayed=json.loads(panel.ui.put.call_args.args[1])
                self.assertEqual(displayed["scenario_precedence"],
                    panel.scenario_precedence_summary() if is_complete else None)
                self.assertIsNone(displayed["selected_model"])
                self.assertFalse(displayed["execution_authorized"])

    def test_verified_export_rejects_stale_manifest_or_review(self):
        from unittest.mock import Mock
        for failure in ("optional_changed","missing_digest","missing_file","malformed",
            "base_changed","complete_changed","replay_error"):
            with self.subTest(failure=failure),TemporaryDirectory() as tmp:
                p=Path(tmp);path=p/"manifest.json";dest=p/"verified.json"
                manifest=dict(ledger={},dossiers=dict(M1=None,M2=None,M3=None),
                    scenario_adjudications={"synthetic":True})
                path.write_text(canonical(manifest),encoding="utf-8")
                panel=AugustSessionPanel.__new__(AugustSessionPanel)
                panel.path=path;panel.result={"review_sha256":"parent"}
                panel.complete_result=dict(session_review=panel.result,scenario_precedence={"status":"original"})
                panel.request_digest=digest(manifest)
                panel.diagnostic=panel.m1_diagnostic=panel.m3_diagnostic={"old":True}
                panel.status=Mock();panel.ui=Mock();panel.output=object()
                replayed=deepcopy(panel.complete_result)
                if failure=="optional_changed":
                    altered=deepcopy(manifest);altered["scenario_adjudications"]["synthetic"]=False
                    path.write_text(canonical(altered),encoding="utf-8")
                elif failure=="missing_digest":panel.request_digest=None
                elif failure=="missing_file":path.unlink()
                elif failure=="malformed":path.write_text("{",encoding="utf-8")
                elif failure=="base_changed":replayed["session_review"]["review_sha256"]="new"
                elif failure=="complete_changed":replayed["scenario_precedence"]["status"]="new"
                with patch("fede_august_session_panel423.run_request",return_value=replayed,
                    side_effect=ValueError("synthetic replay failure") if failure=="replay_error" else None) as replay:
                    with self.assertRaises(FileNotFoundError if failure=="missing_file" else ValueError):
                        panel.export_path(dest)
                    if failure in ("optional_changed","missing_digest","missing_file","malformed"):
                        replay.assert_not_called()
                    else:replay.assert_called_once_with(manifest,base_dir=p,include_complete=True)
                for field in ("result","complete_result","request_digest","diagnostic","m1_diagnostic","m3_diagnostic"):
                    self.assertIsNone(getattr(panel,field),field)
                self.assertFalse(dest.exists())
                panel.ui.put.assert_called_once_with(panel.output,"")
                with self.assertRaisesRegex(ValueError,"No hay revision conjunta vigente"):
                    panel.export_path(dest)

    def test_verified_export_preserves_valid_review_and_destination(self):
        from unittest.mock import Mock
        for complete in (False,True):
            with self.subTest(complete=complete),TemporaryDirectory() as tmp:
                p=Path(tmp);path=p/"manifest.json";dest=p/"verified.json"
                manifest=dict(ledger={},dossiers=dict(M1=None,M2=None,M3=None))
                if complete:manifest["scenario_adjudications"]={"synthetic":True}
                path.write_text(canonical(manifest),encoding="utf-8")
                panel=AugustSessionPanel.__new__(AugustSessionPanel)
                panel.path=path;parent={"review_sha256":"parent"};panel.result=parent
                panel.complete_result=dict(session_review=parent,scenario_precedence={"status":"original"}) if complete else None
                panel.request_digest=digest(manifest)
                panel.diagnostic=panel.m1_diagnostic=panel.m3_diagnostic={"valid":True}
                panel.status=Mock();panel.ui=Mock();panel.output=object()
                with patch("fede_august_session_panel423.run_request",
                    return_value=panel.complete_result if complete else parent) as replay:
                    self.assertEqual(panel.export_path(dest),parent)
                    original=dest.read_bytes()
                    self.assertEqual(json.loads(original),parent)
                    with self.assertRaises(FileExistsError):panel.export_path(dest)
                    self.assertEqual(replay.call_count,2)
                    replay.assert_called_with(manifest,base_dir=p,include_complete=complete)
                self.assertEqual(dest.read_bytes(),original)
                self.assertEqual(panel.result,parent)
                self.assertEqual(panel.request_digest,digest(manifest))
                self.assertEqual(panel.diagnostic,{"valid":True})
                panel.status.set.assert_not_called()
                panel.ui.put.assert_not_called()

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
        def fake_project(base0,inputs0,stores0,selected0,rows0,position_lifecycle=None,scenario_adjudications=None):
            captured["block"]=position_lifecycle
            return {"format":"test_complete/v1","position_lifecycle_received":position_lifecycle is not None}
        with patch("fede_august_session_review422.review",return_value=base):
            with patch("fede_august_session_complete516.project",side_effect=fake_project):
                exported=run_request(manifest,include_complete=True)
        self.assertTrue(exported["position_lifecycle_received"])
        self.assertEqual(captured["block"]["risk_inputs"]["context_packet"]["context"]["day"],ctx["day"])
    def test_scenario_adjudications_are_cut_and_budget_bound(self):
        from copy import deepcopy
        from datetime import timedelta
        from fede_2026_session_budget_review import review_budget
        from test_fede_2026_session_budget_review import fixture,report,AM
        from fede_august_session_complete516 import decode_scenario_adjudications,project_scenario_precedence
        from fede_local_journal_store import encode,digest
        q=fixture();budget=review_budget(**q);row_hash="selected-m1-row"
        case=dict(model="M1",opportunity_id="a",instrument="MNQ",feed_id="synthetic-feed",
            cut=q["as_of"].isoformat(),row_hash=row_hash)
        base=dict(budget_review=budget,cases=dict(M1=case,M2=None,M3=None),review_sha256="parent-session")
        block=dict(opportunities={
            "M1":dict(state="available",known_at=q["as_of"],evidence_ref="reviewed M1 dossier"),
            "M2":dict(state="no_entry",known_at=q["as_of"],evidence_ref="reviewed M2"),
            "M3":dict(state="no_entry",known_at=q["as_of"],evidence_ref="reviewed M3")},
            trade_already_taken=dict(value=False,known_at=q["as_of"],evidence_ref="session ledger"),
            day_conditions_good=dict(value=True,known_at=q["as_of"],evidence_ref="session review"),
            binding=dict(parent_session_sha256="parent-session",budget_sha256=digest(budget),
                day=q["day"],session=q["session"],as_of=q["as_of"],instrument="MNQ",
                feed_id="synthetic-feed",known_at=q["as_of"],evidence_ref="reviewer binding"))
        decoded=decode_scenario_adjudications(json.loads(canonical(encode(block))))
        result=project_scenario_precedence(base,q,decoded)
        self.assertEqual(result["review"]["selected_scenario_for_manual_review"],"M1")
        self.assertEqual(result["review"]["status"],"manual_review_in_source_order")
        self.assertTrue(result["budget_crosscheck"]["budget_identity_verified"])
        self.assertFalse(result["chronology_verified_by_function"])
        self.assertFalse(result["execution_authorized"])
        self.assertFalse(result["trade_signal"])
        self.assertEqual(result["review"]["opportunity_states"]["M2"],"no_entry")
        bad=deepcopy(decoded);bad["binding"]["budget_sha256"]="wrong"
        with self.assertRaisesRegex(ValueError,"budget identity"):project_scenario_precedence(base,q,bad)
        bad=deepcopy(decoded);bad["opportunities"]["M1"]["known_at"]=q["as_of"]+timedelta(seconds=1)
        with self.assertRaisesRegex(ValueError,"future evidence"):project_scenario_precedence(base,q,bad)
        bad=deepcopy(decoded);bad["opportunities"]["M1"]["state"]="available";bad["binding"]["feed_id"]="other"
        with self.assertRaisesRegex(ValueError,"market/cut identity"):project_scenario_precedence(base,q,bad)
        bad=deepcopy(decoded);bad["trade_already_taken"]["value"]=True
        with self.assertRaisesRegex(ValueError,"unconsumed budget"):project_scenario_precedence(base,q,bad)
        consumed=fixture();consumed["execution_reports"]=[report(AM+timedelta(minutes=5))]
        consumed_budget=review_budget(**consumed)
        consumed_base=dict(budget_review=consumed_budget,cases=base["cases"],review_sha256="parent-session")
        bad=deepcopy(decoded);bad["trade_already_taken"]["value"]=False
        bad["binding"]["budget_sha256"]=digest(consumed_budget)
        with self.assertRaisesRegex(ValueError,"consumed budget"):project_scenario_precedence(consumed_base,consumed,bad)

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
        from fede_august_session_review422 import decode_ledger,run_request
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
        parent=run_request(manifest,base_dir=f.p,include_complete=True)
        session=parent["session_review"];session_budget=session["budget_review"]
        manifest["scenario_adjudications"]=encode(dict(
            opportunities={
                "M1":dict(state="no_entry",known_at=cut,evidence_ref="synthetic M1 review"),
                "M2":dict(state="available",known_at=cut,evidence_ref="synthetic M2 review"),
                "M3":dict(state="no_entry",known_at=cut,evidence_ref="synthetic M3 review")},
            trade_already_taken=dict(value=True,known_at=cut,evidence_ref="linked execution report"),
            day_conditions_good=dict(value=True,known_at=cut,evidence_ref="session review"),
            binding=dict(parent_session_sha256=session["review_sha256"],
                budget_sha256=digest(session_budget),day=later["day"],session=later["session"],
                as_of=cut,instrument=f.row["result"]["instrument"],feed_id=f.row["result"]["feed_id"],
                known_at=cut,evidence_ref="synthetic reviewer binding")))
        path=f.p/"position_manifest.json";path.write_text(canonical(manifest),encoding="utf-8")
        class Status:
            def set(self,value):self.value=value
        panel=SimpleNamespace(path=None,result=None,complete_result=None,request_digest=None,
            diagnostic=None,m1_diagnostic=None,m3_diagnostic=None,status=Status(),output=None,
            ui=SimpleNamespace(put=lambda widget,value:None),display=lambda value:value)
        panel.invalidate=lambda message:AugustSessionPanel.invalidate(panel,message)
        panel.require=lambda:panel.result
        panel.position_lifecycle_summary=lambda:AugustSessionPanel.position_lifecycle_summary(panel)
        panel.scenario_precedence_summary=lambda:AugustSessionPanel.scenario_precedence_summary(panel)
        panel.summary=lambda:AugustSessionPanel.summary(panel)
        loaded=AugustSessionPanel.load_path(panel,path)
        self.assertEqual(loaded,panel.result)
        self.assertEqual(panel.complete_result["format"],"fede_august_complete_review_with_position_lifecycle_and_scenario_precedence/v1")
        self.assertEqual(panel.complete_result["scenario_precedence"]["review"]["status"],"session_trade_budget_consumed")
        self.assertIsNone(panel.scenario_precedence_summary()["selected_scenario_for_manual_review"])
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

    def test_persisted_m3_position_lifecycle_end_to_end(self):
        from copy import deepcopy
        from datetime import timedelta
        from test_fede_august_session_m3_diagnostic507 import make_manifest,missing_request
        from test_fede_2026_position_budget_lifecycle import fixture as lifecycle_fixture
        from test_fede_2026_bound_context_review import packet as bound_packet
        from fede_august_session_review422 import decode_ledger,run_request
        from fede_2026_bound_context_review import context_identity,budget_binding,digest as context_digest
        from fede_2026_risk_position_review import review_plan
        from fede_2026_session_budget_review import review_budget
        from fede_local_journal_store import encode
        with TemporaryDirectory() as tmp:
            p=Path(tmp);manifest,row=make_manifest(p,missing_request())
            later=decode_ledger(manifest["ledger"]);cut=later["as_of"]
            q=lifecycle_fixture();ri=q["risk_inputs"]
            cp=bound_packet(model="M3",session=later["session"]);ctx=cp["context"]
            ctx.update(day=later["day"],as_of=cut-timedelta(seconds=20),opportunity_id=row["dossier_id"],
                instrument=row["result"]["instrument"],feed_id=row["result"]["feed_id"],trigger_seconds=60)
            pre=deepcopy(later);pre["as_of"]=ctx["as_of"]
            pre["events"]=[
                dict(opportunity_id=row["dossier_id"],model="M3",state="observed",
                    event_at=ctx["as_of"]-timedelta(seconds=60),known_at=ctx["as_of"]-timedelta(seconds=60),evidence_ref="synthetic"),
                dict(opportunity_id=row["dossier_id"],model="M3",state="available",
                    event_at=ctx["as_of"]-timedelta(seconds=30),known_at=ctx["as_of"]-timedelta(seconds=30),evidence_ref="synthetic")]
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
                dict(opportunity_id=row["dossier_id"],model="M3",state="taken",
                    event_at=entry,known_at=entry,evidence_ref="synthetic")]
            for c in later["coverage"]:c["end"]=c["known_at"]=cut
            later["execution_reports"]=[dict(trade_id=ri["position_binding"]["trade_id"],
                opportunity_id=row["dossier_id"],event_at=entry,known_at=entry,evidence_ref="synthetic")]
            binding=dict(account_scope=ctx["account_scope"],context_sha256=h,
                risk_plan_sha256=rr["risk_plan_sha256"],trade_id=ri["position_binding"]["trade_id"],
                budget_sha256=context_digest(review_budget(**later)),known_at=cut,evidence_ref="synthetic")
            manifest["ledger"]=encode(later)
            manifest["position_lifecycle"]=encode(dict(risk_inputs=ri,binding=binding,closure=None))
            result=run_request(manifest,base_dir=p,include_complete=True)
            item=result["position_lifecycle"]
            self.assertEqual(item["model"],"M3")
            self.assertEqual(item["dossier_row_hash"],row["row_hash"])
            self.assertTrue(item["review"]["ledger_execution_linked"])
            self.assertEqual(item["review"]["reported_remaining_contracts"],3)
            self.assertIn("position_reported_open",item["review"]["blockers"])
            self.assertEqual(result["diagnostics"]["M3"]["status"],"missing")
            self.assertFalse(item["broker_execution_authenticated"])
            self.assertFalse(item["execution_authorized"])
            self.assertFalse(result["execution_authorized"])

    def test_persisted_m1_position_lifecycle_end_to_end(self):
        from copy import deepcopy
        from datetime import timedelta
        from test_fede_m1_evidence_store import EvidenceTests
        from test_fede_live_observer_store import CFG
        from test_fede_2026_position_budget_lifecycle import fixture as lifecycle_fixture
        from test_fede_2026_bound_context_review import packet as bound_packet
        from fede_live_observer_store import ObserverStore
        from fede_m1_evidence_store import M1EvidenceStore
        from fede_m1_review_workflow import save_review
        from fede_august_session_review422 import run_request
        from fede_2026_bound_context_review import context_identity,budget_binding,digest as context_digest
        from fede_2026_risk_position_review import review_plan
        from fede_2026_session_budget_review import review_budget
        from fede_2026_opportunity_ledger_review import bounds
        from fede_local_journal_store import encode
        f=EvidenceTests();f.setUp();self.addCleanup(f.doCleanups)
        record_id=f.risk["record_id"];cut=f.risk["context_packet"]["context"]["as_of"]
        side=f.risk["plan"]["side"]
        q=lifecycle_fixture();ri=q["risk_inputs"]
        cp=bound_packet(model="M1",session=CFG["session"]);ctx=cp["context"]
        ctx.update(day=CFG["day"],as_of=cut-timedelta(seconds=20),opportunity_id=record_id,
            instrument="MNQ",feed_id=CFG["feed_id"],trigger_seconds=60)
        pre=deepcopy(cp["ledger_inputs"]);pre.update(day=CFG["day"],session=CFG["session"],as_of=ctx["as_of"])
        start,end=bounds(CFG["day"],CFG["session"])
        pre["events"]=[
            dict(opportunity_id=record_id,model="M1",state="observed",
                event_at=ctx["as_of"]-timedelta(seconds=60),known_at=ctx["as_of"]-timedelta(seconds=60),evidence_ref="synthetic"),
            dict(opportunity_id=record_id,model="M1",state="available",
                event_at=ctx["as_of"]-timedelta(seconds=30),known_at=ctx["as_of"]-timedelta(seconds=30),evidence_ref="synthetic")]
        for c in pre["coverage"]:c.update(start=start,end=ctx["as_of"],known_at=ctx["as_of"])
        pre["day_suitability"]["known_at"]=start;pre["budget_plan"]["known_at"]=start;pre["execution_reports"]=[]
        cp["ledger_inputs"]=pre
        _,h=context_identity(ctx)
        for v in cp["conditions"].values():v.update(context_sha256=h,available_at=ctx["as_of"])
        cp["trigger_coverage"].update(context_sha256=h,available_at=ctx["as_of"])
        cp["budget_scope"]=budget_binding(context=ctx,ledger_inputs=pre,known_at=ctx["as_of"],
            evidence_ref="synthetic coverage",all_account_instruments=True)
        ri["context_packet"]=cp
        ri["plan"].update(context_sha256=h,known_at=ctx["as_of"],side=side,initial_stop=100-side*5)
        rr=review_plan(context_packet=cp,plan=ri["plan"])
        pos=ri["position"];pos["side"]=side;pos["entry_fill"]["price"]=100+side*0.25
        pos["plan"].update(initial_stop=100-side*5,final_target=100+side*10,intermediate=100+side*4)
        old=pos["entry_fill"]["at"];entry=cut-timedelta(seconds=10);delta=entry-old
        pos["as_of"]=cut;pos["order"]["requested_at"]+=delta
        pos["entry_fill"]["at"]+=delta;pos["entry_fill"]["known_at"]+=delta
        pos["plan"]["known_at"]=ctx["as_of"]
        ri["position_binding"].update(risk_plan_sha256=rr["risk_plan_sha256"],
            budget_snapshot_sha256=rr["budget_snapshot_sha256"],known_at=pos["entry_fill"]["known_at"])
        with ObserverStore(f.parent,**CFG) as o,M1EvidenceStore(f.path,o) as e:
            saved=save_review(e,dict(**f.anchor,expected_head=None,
                review_inputs=dict(record_id=record_id,context_packet=f.risk["context_packet"])))
            config=o.observer.config
        base_dir=f.parent.parent
        (base_dir/"config.json").write_text(canonical(config),encoding="utf-8")
        later=deepcopy(pre);later["as_of"]=cut
        later["events"]=deepcopy(pre["events"])+[
            dict(opportunity_id=record_id,model="M1",state="taken",event_at=entry,known_at=entry,evidence_ref="synthetic")]
        later["execution_reports"]=[dict(trade_id=ri["position_binding"]["trade_id"],
            opportunity_id=record_id,event_at=entry,known_at=entry,evidence_ref="synthetic")]
        for c in later["coverage"]:c["end"]=c["known_at"]=cut
        binding=dict(account_scope=ctx["account_scope"],context_sha256=h,
            risk_plan_sha256=rr["risk_plan_sha256"],trade_id=ri["position_binding"]["trade_id"],
            budget_sha256=context_digest(review_budget(**later)),known_at=cut,evidence_ref="synthetic")
        manifest=dict(ledger=encode(later),dossiers=dict(
            M1=dict(observer=f.parent.name,evidence=f.path.name,config="config.json",row_hash=saved["row_hash"]),
            M2=None,M3=None),position_lifecycle=encode(dict(risk_inputs=ri,binding=binding,closure=None)))
        result=run_request(manifest,base_dir=base_dir,include_complete=True)
        item=result["position_lifecycle"]
        self.assertEqual(item["model"],"M1")
        self.assertEqual(item["dossier_row_hash"],saved["row_hash"])
        self.assertTrue(item["review"]["ledger_execution_linked"])
        self.assertEqual(item["review"]["reported_remaining_contracts"],3)
        self.assertIn("position_reported_open",item["review"]["blockers"])
        self.assertEqual(result["diagnostics"]["M1"]["status"],"retrospective_association")
        self.assertFalse(item["broker_execution_authenticated"])
        self.assertFalse(item["execution_authorized"])
        self.assertFalse(result["execution_authorized"])

    def test_three_persisted_dossiers_same_cut_through_complete_panel(self):
        from datetime import timedelta,datetime
        import tkinter as tk
        from fede_integrated_journal_ui import IntegratedJournalUI,ChartAssets
        from fede_local_journal_store import JournalStore
        from fede_local_opportunity_store import OpportunityStore
        from test_fede_live_observer_store import CFG
        from test_fede_live_observer import row
        from test_fede_m2_dossier417 import request as m2_request
        from test_fede_m3_dossier420 import request as m3_request
        from test_fede_2026_position_budget_lifecycle import fixture as lifecycle_fixture
        from test_fede_2026_bound_context_review import packet as bound_packet
        from fede_live_observer_store import ObserverStore
        from fede_m1_evidence_store import M1EvidenceStore
        from fede_m1_review_workflow import save_review
        from fede_m2_dossier417 import M2Store
        from fede_m3_dossier420 import M3Store
        from fede_august_session_review422 import run_request
        from fede_2026_bound_context_review import context_identity,budget_binding,digest as context_digest
        from fede_2026_risk_position_review import review_plan
        from fede_2026_session_budget_review import review_budget
        from fede_2026_opportunity_ledger_review import bounds
        from fede_local_journal_store import encode
        from fede_august_session_panel423 import AugustSessionPanel
        def shift_clocks(value,delta):
            if isinstance(value,dict):return {k:shift_clocks(v,delta) for k,v in value.items()}
            if isinstance(value,list):return [shift_clocks(v,delta) for v in value]
            if isinstance(value,str) and "T" in value:
                try:return (datetime.fromisoformat(value)+delta).isoformat()
                except ValueError:return value
            return value
        with TemporaryDirectory() as tmp:
            base_dir=Path(tmp);day=CFG["day"];session=CFG["session"];start,end=bounds(day,session)
            with ObserverStore(base_dir/"observer.db",**CFG) as observer:
                for i in range(239+46):observer.ingest(row(observer.observer,i))
                selected=None
                for i,prices in enumerate([(400,404,396,400),(410,414,408,412),(420,424,418,422),
                    (422,425,402,420),(420,422,398,400),(400,404,396,400)],239+46):
                    output=observer.ingest(row(observer.observer,i,prices))["output"]
                    from fede_2026_model_review_contract import observer_m1_review
                    candidates=observer_m1_review(output,prefix_rows=observer.observer.rows)
                    if candidates:selected=candidates[0];break
                self.assertIsNotNone(selected)
                record_id=selected["record_id"];cut=datetime.fromisoformat(output["payload"]["cut"])
                candidate=next(c for ob in output["payload"]["observations"] if ob["cadence"]==60
                    for c in ob["candidate_geometry"] if c["record_id"]==record_id)
                side=candidate["identity"]["side"]
                observer_seq=observer.count;observer_hash=observer.head;config=observer.observer.config
                with M1EvidenceStore(base_dir/"evidence.db",observer) as evidence:
                    ctx1=dict(account_scope="synthetic",instrument="MNQ",feed_id=CFG["feed_id"],day=day,
                        session=session,as_of=cut,model="M1",opportunity_id=record_id,trigger_seconds=60)
                    cp1=dict(context=ctx1,ledger_inputs=dict(day=day,session=session,as_of=cut,events=[],coverage=[]))
                    m1row=save_review(evidence,dict(observer_seq=observer_seq,observer_row_hash=observer_hash,
                        expected_head=None,review_inputs=dict(record_id=record_id,context_packet=cp1)))
            (base_dir/"observer-config.json").write_text(canonical(config),encoding="utf-8")
            m2=m2_request();m2["feed_id"]=CFG["feed_id"]
            m2delta=cut-datetime.fromisoformat(m2["review"]["cut"])
            m2["review"]=shift_clocks(m2["review"],m2delta)
            m3=m3_request();m3["feed_id"]=CFG["feed_id"]
            original_m3=m3_request()["review"]
            m3delta=cut-datetime.fromisoformat(m3["review"]["cut"])
            m3["review"]=shift_clocks(m3["review"],m3delta)
            if isinstance(m3["review"].get("tape"),dict):m3["review"]["tape"]["feed_id"]=CFG["feed_id"]
            for key in ("reaction_id","destination_id"):
                old_id=original_m3["selection"][key]
                tf,rest=old_id.split(":",1);stamp,direction=rest.rsplit(":",1)
                new_stamp=(datetime.fromisoformat(stamp)+m3delta).isoformat()
                m3["review"]["selection"][key]=f"{tf}:{new_stamp}:{direction}"
            with M2Store(base_dir/"m2.db",create=True) as store:
                m2row=store.save(dict(dossier_id="m2",expected_head=None,request=m2))
            with M3Store(base_dir/"m3.db",create=True) as store:
                m3row=store.save(dict(dossier_id="m3",expected_head=None,request=m3))
            ids=((record_id,"M1"),("m2","M2"),("m3","M3"))
            events=[]
            for oid,model in ids:
                events.extend([
                    dict(opportunity_id=oid,model=model,state="observed",event_at=cut-timedelta(seconds=60),
                        known_at=cut-timedelta(seconds=60),evidence_ref="synthetic"),
                    dict(opportunity_id=oid,model=model,state="available",event_at=cut-timedelta(seconds=30),
                        known_at=cut-timedelta(seconds=30),evidence_ref="synthetic")])
            pre=dict(day=day,session=session,as_of=cut-timedelta(seconds=20),events=deepcopy(events),
                coverage=[dict(scope=m,start=start,end=cut-timedelta(seconds=20),
                    known_at=cut-timedelta(seconds=20),evidence_ref="synthetic") for m in ("M1","M2","M3","execution")],
                day_suitability=dict(value=True,known_at=start,evidence_ref="synthetic"),
                budget_plan=dict(value="one_each_session",known_at=start,evidence_ref="synthetic"),
                execution_reports=[],prior_execution_coverage=None)
            risk=lifecycle_fixture()["risk_inputs"]
            cp=bound_packet(model="M1",session=session);ctx=cp["context"]
            ctx.update(day=day,as_of=pre["as_of"],opportunity_id=record_id,instrument="MNQ",
                feed_id=CFG["feed_id"],trigger_seconds=60)
            cp["ledger_inputs"]=pre
            _,h=context_identity(ctx)
            for v in cp["conditions"].values():v.update(context_sha256=h,available_at=pre["as_of"])
            cp["trigger_coverage"].update(context_sha256=h,available_at=pre["as_of"])
            cp["budget_scope"]=budget_binding(context=ctx,ledger_inputs=pre,known_at=pre["as_of"],
                evidence_ref="synthetic coverage",all_account_instruments=True)
            risk["context_packet"]=cp
            risk["plan"].update(context_sha256=h,known_at=pre["as_of"],side=side,initial_stop=100-side*5)
            rr=review_plan(context_packet=cp,plan=risk["plan"])
            pos=risk["position"];pos["side"]=side;pos["entry_fill"]["price"]=100+side*0.25
            pos["plan"].update(initial_stop=100-side*5,final_target=100+side*10,intermediate=100+side*4)
            entry=cut-timedelta(seconds=10);delta=entry-pos["entry_fill"]["at"]
            pos["as_of"]=cut;pos["order"]["requested_at"]+=delta
            pos["entry_fill"]["at"]+=delta;pos["entry_fill"]["known_at"]+=delta
            pos["plan"]["known_at"]=pre["as_of"]
            risk["position_binding"].update(risk_plan_sha256=rr["risk_plan_sha256"],
                budget_snapshot_sha256=rr["budget_snapshot_sha256"],known_at=pos["entry_fill"]["known_at"])
            later=deepcopy(pre);later["as_of"]=cut
            later["events"]=deepcopy(events)+[dict(opportunity_id=record_id,model="M1",state="taken",
                event_at=entry,known_at=entry,evidence_ref="synthetic")]
            for c in later["coverage"]:c["end"]=c["known_at"]=cut
            later["execution_reports"]=[dict(trade_id=risk["position_binding"]["trade_id"],
                opportunity_id=record_id,event_at=entry,known_at=entry,evidence_ref="synthetic")]
            binding=dict(account_scope=ctx["account_scope"],context_sha256=h,
                risk_plan_sha256=rr["risk_plan_sha256"],trade_id=risk["position_binding"]["trade_id"],
                budget_sha256=context_digest(review_budget(**later)),known_at=cut,evidence_ref="synthetic")
            manifest=dict(ledger=encode(later),dossiers=dict(
                M1=dict(observer="observer.db",evidence="evidence.db",config="observer-config.json",row_hash=m1row["row_hash"]),
                M2=dict(database="m2.db",row_hash=m2row["row_hash"]),
                M3=dict(database="m3.db",row_hash=m3row["row_hash"])),
                position_lifecycle=encode(dict(risk_inputs=risk,binding=binding,closure=None)))
            parent_review=run_request(manifest,base_dir=base_dir,include_complete=True)["session_review"]
            selected_case=parent_review["cases"]["M1"]
            manifest["scenario_adjudications"]=encode(dict(
                opportunities={
                    "M1":dict(state="available",known_at=cut,evidence_ref="synthetic M1 dossier review"),
                    "M2":dict(state="available",known_at=cut,evidence_ref="synthetic M2 dossier review"),
                    "M3":dict(state="unresolved",known_at=cut,evidence_ref="synthetic M3 native tape unavailable")},
                trade_already_taken=dict(value=True,known_at=cut,evidence_ref="linked synthetic execution report"),
                day_conditions_good=dict(value=True,known_at=cut,evidence_ref="synthetic session review"),
                binding=dict(parent_session_sha256=parent_review["review_sha256"],
                    budget_sha256=digest(parent_review["budget_review"]),day=day,session=session,
                    as_of=cut,instrument=selected_case["instrument"],feed_id=selected_case["feed_id"],
                    known_at=cut,evidence_ref="synthetic reviewer binding")))
            manifest_path=base_dir/"three-model-manifest.json"
            manifest_path.write_text(canonical(manifest),encoding="utf-8")
            with JournalStore(base_dir/"journal.db") as journal, OpportunityStore(base_dir/"opportunities.db") as opportunities:
                root=tk.Tk();root.withdraw()
                try:
                    app=IntegratedJournalUI(root,journal,ChartAssets(base_dir/"assets"),opportunities,
                        companion_path=base_dir/"partial.db",legacy_path=base_dir/"journal.db",assets_path=base_dir/"assets")
                    panel=app.august_session_panel
                    panel.load_path(manifest_path)
                    result=panel.complete_result
                    self.assertEqual(result["cut"],cut.isoformat())
                    self.assertEqual(set(result["diagnostics"]),{"M1","M2","M3"})
                    self.assertTrue(all(result["session_review"]["cases"][m] is not None for m in ("M1","M2","M3")))
                    self.assertTrue(all(result["session_review"]["cases"][m]["cut"]==cut.isoformat()
                        for m in ("M1","M2","M3")))
                    self.assertEqual({m:v["status"] for m,v in result["diagnostics"].items()},
                        {"M1":"retrospective_association","M2":"retrospective_association","M3":"missing"})
                    self.assertEqual(result["position_lifecycle"]["model"],"M1")
                    self.assertEqual(result["position_lifecycle"]["dossier_row_hash"],m1row["row_hash"])
                    self.assertTrue(result["position_lifecycle"]["review"]["ledger_execution_linked"])
                    self.assertEqual(result["position_lifecycle"]["review"]["later_ledger_budget"],"consumed_reported")
                    self.assertFalse(result["position_lifecycle"]["review"]["reentry_authorized"])
                    self.assertEqual(result["position_lifecycle"]["review"]["reported_remaining_contracts"],3)
                    self.assertIn("native_30s_prefix_unavailable",
                        result["diagnostics"]["M3"]["diagnostic"]["geometry_blockers"])
                    for model in ("M1","M2","M3"):
                        diagnostic=result["diagnostics"][model]["diagnostic"]
                        if "execution_authorized" in diagnostic:self.assertFalse(diagnostic["execution_authorized"])
                    self.assertIn("simultaneous_availability_requires_adjudication",result["session_review"]["blockers"])
                    self.assertIn("single_available_model_not_established",result["session_review"]["blockers"])
                    self.assertIsNone(result["session_review"]["selected_model"])
                    self.assertFalse(result["execution_authorized"])
                    self.assertEqual(panel.position_lifecycle_summary()["model"],"M1")
                    self.assertEqual(result["scenario_precedence"]["review"]["status"],"session_trade_budget_consumed")
                    scenario_summary=panel.scenario_precedence_summary()
                    self.assertEqual(scenario_summary["status"],"session_trade_budget_consumed")
                    self.assertEqual(scenario_summary["opportunity_states"],
                        {"M1":"available","M2":"available","M3":"unresolved"})
                    self.assertIsNone(scenario_summary["selected_scenario_for_manual_review"])
                    self.assertFalse(scenario_summary["execution_authorized"])
                    # Verify the actual read-only widget, not only the summary helper.
                    displayed=json.loads(panel.output.get("1.0","end-1c"))
                    self.assertEqual(displayed["scenario_precedence"],scenario_summary)
                    self.assertEqual(displayed["position_lifecycle"],panel.position_lifecycle_summary())
                    self.assertEqual(displayed["review_sha256"],parent_review["review_sha256"])
                    self.assertIsNone(displayed["selected_model"])
                    self.assertFalse(displayed["execution_authorized"])
                    self.assertEqual(str(panel.output.cget("state")),"disabled")
                    self.assertEqual(panel.detail(),result)
                    self.assertEqual(panel.show_m1_diagnostic()["status"],"retrospective_association")
                    self.assertEqual(panel.show_diagnostic()["status"],"retrospective_association")
                    self.assertEqual(panel.show_m3_diagnostic()["status"],"missing")
                    exported=panel.export_complete_path(base_dir/"three-model-complete.json")
                    self.assertEqual(exported,result)
                    self.assertEqual(json.loads((base_dir/"three-model-complete.json").read_text()),result)
                    # Editing only the optional scenario block must invalidate the cached review.
                    altered=deepcopy(manifest)
                    altered["scenario_adjudications"]["binding"]["budget_sha256"]="tampered"
                    manifest_path.write_text(canonical(altered),encoding="utf-8")
                    stale_path=base_dir/"stale-scenario-export.json"
                    with self.assertRaisesRegex(ValueError,"solicitud cambio"):
                        panel.export_complete_path(stale_path)
                    self.assertFalse(stale_path.exists())
                    self.assertIsNone(panel.result)
                    self.assertIsNone(panel.complete_result)
                    self.assertIsNone(panel.request_digest)
                    self.assertEqual(panel.output.get("1.0","end-1c"),"")
                    self.assertEqual(str(panel.output.cget("state")),"disabled")
                    with self.assertRaisesRegex(ValueError,"No hay revision conjunta vigente"):
                        panel.export_complete_path(stale_path)
                    self.assertFalse(stale_path.exists())
                finally:
                    root.destroy()

    def test_empty(self):
        with TemporaryDirectory() as tmp:
            p=Path(tmp);m,_=make_manifest(p,missing_request());m["dossiers"]=dict.fromkeys(("M1","M2","M3"))
            r=run_request(m,base_dir=p,include_complete=True)
            self.assertTrue(all(d["status"]=="no_dossier" and d["diagnostic"] is None for d in r["diagnostics"].values()))
            self.assertIsNone(r["selected_model"])
if __name__=="__main__":unittest.main()
