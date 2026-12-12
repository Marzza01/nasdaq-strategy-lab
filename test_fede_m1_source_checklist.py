import unittest
import json
from unittest.mock import patch
from fede_live_observer_store import ObserverStore
from fede_m1_evidence_store import M1EvidenceStore
from fede_m1_review_workflow import save_review
from fede_m1_source_checklist import from_store,export,catalog,REPORTS
from fede_2026_bound_context_review import digest
from test_fede_live_observer_store import CFG
from test_fede_m1_evidence_store import EvidenceTests as Fixture

class ChecklistTests(unittest.TestCase):
    def setUp(self):
        self.f=Fixture();self.f.setUp();self.addCleanup(self.f.doCleanups)
    def test_verified_saved_checklist(self):
        f=self.f
        with ObserverStore(f.parent,**CFG) as o,M1EvidenceStore(f.path,o) as e:
            r=save_review(e,dict(**f.anchor,expected_head=None,review_inputs=dict(record_id=f.risk["record_id"])))
            before=e.history();ob=o.status()
            q=from_store(e,r["row_hash"])
            self.assertEqual(q["review_sha256"],r["result"]["review_sha256"])
            self.assertEqual(len(q["conditions"]),7)
            legacy=from_store(e,r["row_hash"],version=1)
            self.assertEqual(legacy["format"],"fede_m1_source_checklist/v1")
            self.assertEqual(q["format"],"fede_m1_source_checklist/v2")
            self.assertEqual(q["legacy_checklist_sha256"],legacy["checklist_sha256"])
            self.assertEqual(sum(x["source_concept_role"]=="explicit_core_concept" for x in q["conditions"]),3)
            self.assertEqual(sum(x["source_concept_role"]=="explicit_m1_sequence" for x in q["conditions"]),2)
            self.assertFalse(q["source_framework_timing"]["fixed_30minute_veto_confirmed"])
            self.assertEqual([x["case_state"] for x in q["conditions"]],[x["case_state"] for x in legacy["conditions"]])

            self.assertTrue(all(x["case_state"]=="unresolved" for x in q["conditions"]))
            self.assertTrue(all(x["reviewer_evidence"] is None for x in q["conditions"]))
            self.assertFalse(q["execution_authorized"])
            self.assertEqual(q["checklist_sha256"],digest({k:v for k,v in q.items() if k!="checklist_sha256"}))
            path=f.parent.parent/"checklist.json"
            self.assertEqual(export(e,r["row_hash"],path),q)
            self.assertEqual(json.loads(path.read_text(encoding="utf-8")),q)
            with self.assertRaises(FileExistsError):export(e,r["row_hash"],path)
            with self.assertRaises(ValueError):from_store(e,"foreign")
            self.assertEqual(e.history(),before);self.assertEqual(o.status(),ob)
    def test_report_hash_failure(self):
        self.assertEqual(set(catalog()),set(REPORTS))
        bad=dict(REPORTS);n,h=bad["visual402"];bad["visual402"]=(n,"bad")
        with patch("fede_m1_source_checklist.REPORTS",bad):
            with self.assertRaisesRegex(ValueError,"digest mismatch"):catalog()
