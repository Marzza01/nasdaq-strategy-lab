import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from fede_m1_original_case_dossier430 import dossier,drawing_review,teaching_evidence,read_drawing,build
from fede_2026_bound_context_review import digest
from fede_m1_source_checklist import from_store
from fede_live_observer_store import ObserverStore
from fede_m1_evidence_store import M1EvidenceStore
from fede_m1_review_workflow import save_review
from test_fede_live_observer_store import CFG
import test_fede_m1_evidence_store as fixtures
class OriginalCaseTests(unittest.TestCase):
    def test_drawing(self):
        r=read_drawing()["august17"];self.assertEqual(r["states"][0]["total_span_ticks"],295)
        self.assertEqual(r["states"][1]["total_span_ticks"],295)
        self.assertTrue(r["changes"][0]["compatible_with_entry_only_shift"])
        self.assertEqual(r["changes"][0]["stop_distance_change_ticks"],-77)
        self.assertTrue(r["changes"][1]["compatible_with_target_only_shift"])
        self.assertFalse(r["actual_fill_verified"])
        self.assertEqual(build(),read_drawing())
    def test_original_case(self):
        for sym in ("NQ","MNQ"):
            for day in (17,20):
                r=dossier(sym,day);self.assertIsNone(r["observer_record_id"])
                self.assertEqual(r["decision_time_condition_declarations"],{})
                self.assertEqual(r["dossier_sha256"],digest({k:v for k,v in r.items() if k!="dossier_sha256"}))
                self.assertFalse(r["source_model_certified"])
        self.assertTrue(dossier("MNQ",17,verify_local=True)["local_inputs_reproduced"])
        with self.assertRaises(ValueError):dossier("ES",17)
    def test_checklist_v3_separate(self):
        f=fixtures.EvidenceTests();f.setUp();self.addCleanup(f.doCleanups)
        with ObserverStore(f.parent,**CFG) as o,M1EvidenceStore(f.path,o) as e:
            a=save_review(e,dict(**f.anchor,expected_head=None,review_inputs=dict(record_id=f.risk["record_id"])))
            before=e.history();v2=from_store(e,a["row_hash"],version=2);v3=from_store(e,a["row_hash"],version=3)
            self.assertEqual(v3["legacy_v2_checklist_sha256"],v2["checklist_sha256"])
            self.assertEqual(v3["conditions"],v2["conditions"])
            self.assertEqual(v3["original_teaching_evidence"],teaching_evidence())
            self.assertEqual(from_store(e,a["row_hash"]),v2)
            self.assertEqual(e.history(),before)
