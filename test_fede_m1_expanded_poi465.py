import unittest
from copy import deepcopy
from fede_m1_expanded_poi465 import review
from fede_m1_integrated_review import review as integrated
from test_fede_m1_selected_poi464 import SelectedPOITests
from test_fede_m1_selection433 import request
from test_fede_m1_integrated_review import IntegratedTests
from fede_2026_bound_context_review import digest
class ExpandedPOITests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        IntegratedTests.setUpClass()
        cls.history=IntegratedTests.history
        cls.args={k:v for k,v in IntegratedTests.args.items() if k!="record_id"}
        cls.row=dict(kind="integrated_review",row_hash="expanded-fixture",result=integrated(**IntegratedTests.args,htf_history=cls.history))
        cls.q=dict(selection=request(cls.row),expanded_liquidity_id=None,expanded_poi_id=None)
    def test_catalog_and_select(self):
        r=review(self.row,self.q,history=self.history,**self.args)
        self.assertEqual(r["prepended_minutes"],810);self.assertEqual(r["expanded_minutes"],941)
        self.assertIsNone(r["expanded_episodes"]);self.assertFalse(r["local_selection_changed"])
        z=next(x for x in r["poi_catalog"] if not x["local_exact_id"])
        l=next(x for x in r["liquidity_catalog"] if not x["local_exact_id"])
        q=dict(self.q,expanded_poi_id=z["reference_id"],expanded_liquidity_id=l["reference_id"])
        a=review(self.row,q,history=self.history,**self.args)
        self.assertEqual(a["poi_correspondence"],"different_reference_id")
        self.assertEqual(a["local_review"],r["local_review"])
        self.assertIsNotNone(a["expanded_episodes"])
    def test_guards(self):
        for h in (None,dict(self.history,payload_sha256="foreign")):
            with self.assertRaises(ValueError):review(self.row,self.q,history=h,**self.args)
        with self.assertRaisesRegex(ValueError,"Expanded reference absent"):review(self.row,dict(self.q,expanded_poi_id="foreign"),history=self.history,**self.args)
        bad=deepcopy(self.history);bad["payload"]["minutes"].pop();bad["payload_sha256"]=digest(bad["payload"])
        with self.assertRaises(ValueError):review(self.row,self.q,history=bad,**self.args)

    def test_persisted_history_export(self):
        from datetime import timedelta,datetime
        from test_fede_2026_m1_objective_risk_binding import ObjectiveBindingTests
        from test_fede_live_observer_store import CFG
        from fede_live_observer_store import ObserverStore
        from fede_m1_evidence_store import M1EvidenceStore
        from fede_m1_review_workflow import save_review
        from fede_2026_model_review_contract import htf_history_ranges
        from fede_m1_expanded_poi465 import export
        f=ObjectiveBindingTests();f.setUp();self.addCleanup(f.doCleanups);x=f.fixture
        with ObserverStore(x.parent,**CFG) as o,M1EvidenceStore(x.path,o) as e:
            origin=o.observer.prefix_start
            minutes=[[ (a+timedelta(minutes=i)).isoformat(),400,404,396,400] for a,b in htf_history_ranges(origin,5) for i in range((b-a)//timedelta(minutes=1))]
            h=dict(config_sha256=o.observer.config_sha256,input_kind="synthetic_test",feed_id=CFG["feed_id"],contract=CFG["contract"],provenance="synthetic_test",available_at=origin.isoformat(),prefix_start=origin.isoformat(),minutes=minutes)
            history=dict(payload=h,payload_sha256=digest(h))
            row=save_review(e,dict(**x.anchor,expected_head=None,review_inputs=dict(record_id=f.args["record_id"],htf_history=history)))
            q=dict(selection=request(row),expanded_liquidity_id=None,expanded_poi_id=None)
            before=e.history();dest=x.parent.with_name("expanded-poi.json")
            a=export(e,q,dest)
            self.assertEqual(a["history_sha256"],history["payload_sha256"])
            self.assertEqual(before,e.history())
            with self.assertRaises(FileExistsError):export(e,q,dest)
