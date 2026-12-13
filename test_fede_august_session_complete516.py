import unittest,json
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch
from tempfile import TemporaryDirectory
from fede_august_session_review422 import run_request
from fede_august_session_m2_diagnostic504 import derive as m2
from fede_august_session_m3_diagnostic507 import derive as m3
from fede_august_session_m1_diagnostic505 import derive as m1
from fede_local_journal_store import canonical,digest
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
    def test_empty(self):
        with TemporaryDirectory() as tmp:
            p=Path(tmp);m,_=make_manifest(p,missing_request());m["dossiers"]=dict.fromkeys(("M1","M2","M3"))
            r=run_request(m,base_dir=p,include_complete=True)
            self.assertTrue(all(d["status"]=="no_dossier" and d["diagnostic"] is None for d in r["diagnostics"].values()))
            self.assertIsNone(r["selected_model"])
if __name__=="__main__":unittest.main()
