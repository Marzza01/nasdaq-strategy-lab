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
        panel=SimpleNamespace(path=path,require=lambda:r["session_review"],invalidate=Mock())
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
    def test_empty(self):
        with TemporaryDirectory() as tmp:
            p=Path(tmp);m,_=make_manifest(p,missing_request());m["dossiers"]=dict.fromkeys(("M1","M2","M3"))
            r=run_request(m,base_dir=p,include_complete=True)
            self.assertTrue(all(d["status"]=="no_dossier" and d["diagnostic"] is None for d in r["diagnostics"].values()))
            self.assertIsNone(r["selected_model"])
if __name__=="__main__":unittest.main()
