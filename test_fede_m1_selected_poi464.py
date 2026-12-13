import unittest
from copy import deepcopy
from pathlib import Path
from fede_m1_selected_poi464 import review,from_store,export
from test_fede_m1_selection433 import request
from test_fede_m1_integrated_review import IntegratedTests
from test_fede_2026_m1_objective_risk_binding import ObjectiveBindingTests
from fede_m1_review_workflow import save_review
from fede_live_observer_store import ObserverStore
from fede_m1_evidence_store import M1EvidenceStore
from test_fede_live_observer_store import CFG
class SelectedPOITests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        IntegratedTests.setUpClass()
        cls.row=dict(kind="integrated_review",row_hash="fixture-row",result=IntegratedTests.local)
        cls.args={k:v for k,v in IntegratedTests.args.items() if k!="record_id"}
    def test_bound_and_missing(self):
        q=request(self.row);r=review(self.row,q,**self.args)
        self.assertEqual(r["source_conditions"],self.row["result"]["source_conditions"])
        self.assertEqual(r["selected_poi_id"],q["poi_id"])
        self.assertFalse(r["execution_authorized"])
        self.assertIsNotNone(r["episodes"])
        n=review(self.row,dict(q,poi_id=None),**self.args)
        self.assertIsNone(n["episodes"])
        self.assertIn("poi_not_declared",n["selection_diagnostics"])
    def test_prefix_guard(self):
        q=request(self.row)
        with self.assertRaises(ValueError):review(self.row,q,**dict(self.args,prefix_rows=self.args["prefix_rows"][:-1]))
        bad=deepcopy(self.args["output"]);bad["payload_sha256"]="foreign"
        with self.assertRaises(ValueError):review(self.row,q,**dict(self.args,output=bad))
    def test_saved_export(self):
        f=ObjectiveBindingTests();f.setUp();self.addCleanup(f.doCleanups);x=f.fixture
        with ObserverStore(x.parent,**CFG) as o,M1EvidenceStore(x.path,o) as e:
            inputs={k:v for k,v in f.args.items() if k not in ("output","prefix_rows")}
            row=save_review(e,dict(**x.anchor,expected_head=None,review_inputs=inputs))
            q=request(row);before=e.history();r=from_store(e,q)
            self.assertEqual(r["saved_row_hash"],row["row_hash"])
            dest=x.parent.with_name("poi-chronology.json")
            self.assertEqual(export(e,q,dest),r)
            with self.assertRaises(FileExistsError):export(e,q,dest)
            self.assertEqual(before,e.history())
