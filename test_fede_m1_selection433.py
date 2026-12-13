import unittest
from copy import deepcopy
from fede_m1_selection433 import project,from_store,export
from fede_m1_review_workflow import save_review
from fede_live_observer_store import ObserverStore
from fede_m1_evidence_store import M1EvidenceStore
from test_fede_live_observer_store import CFG
from test_fede_2026_m1_objective_risk_binding import ObjectiveBindingTests
from test_fede_m1_integrated_review import IntegratedTests
from fede_2026_bound_context_review import digest
def request(r):
    p=r["result"];s=p["sections"];c=s["core"];v=s["structure"]["payload"]
    trigger=next(k for k,t in c["objective_ladders"].items() if t is not None and t["cut"]==p["identity"]["cut"])
    ladder=c["objective_ladders"][trigger];side=ladder["side"]
    l=next((x for x in v["liquidity"] if x["side"]==-side and x["penetration_at"]),None)
    z=next((x for x in v["poi"] if x["side"]==side and x["first_overlap_at"]),None)
    return dict(row_hash=r["row_hash"],review_sha256=p["review_sha256"],trigger=trigger,
       liquidity_id=None if l is None else l["reference_id"],poi_id=None if z is None else z["reference_id"],
       final_level_id=ladder["levels"][-1]["level_id"] if ladder["levels"] else None,
       intermediate_level_id=None,reviewed_at="2026-12-12T23:00:00+00:00",rationale="Explicit retrospective fixture")
class SelectionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        IntegratedTests.setUpClass()
        cls.row=dict(kind="integrated_review",row_hash="fixture-row",result=IntegratedTests.local)
    def test_real_geometry_and_guards(self):
        q=request(self.row);r=project(self.row,q)
        self.assertIsNotNone(r["liquidity_poi_comparison"])
        self.assertEqual(r["source_conditions"],self.row["result"]["source_conditions"])
        self.assertFalse(r["decision_time_declarations_changed"])
        self.assertFalse(r["execution_authorized"])
        for key,val in (("review_sha256","foreign"),("liquidity_id","foreign"),("poi_id","foreign"),("final_level_id","foreign"),("reviewed_at","2026-08-01T00:00:00+00:00")):
            with self.assertRaises(ValueError):project(self.row,dict(q,**{key:val}))
        bad=deepcopy(self.row);bad["result"]["sections"]["core"]["status"]="changed"
        with self.assertRaises(ValueError):project(bad,q)
    def test_direction_and_missing(self):
        q=request(self.row);v=self.row["result"]["sections"]["structure"]["payload"]
        ladder=self.row["result"]["sections"]["core"]["objective_ladders"][q["trigger"]]
        l=next(x for x in v["liquidity"] if x["side"]==ladder["side"])
        z=next(x for x in v["poi"] if x["side"]==-ladder["side"])
        r=project(self.row,dict(q,liquidity_id=l["reference_id"],poi_id=z["reference_id"],intermediate_level_id=q["final_level_id"]))
        self.assertIn("liquidity_direction_mismatch",r["selection_diagnostics"])
        self.assertIn("poi_direction_mismatch",r["selection_diagnostics"])
        self.assertIn("intermediate_not_between_close_and_final",r["selection_diagnostics"])
        r=project(self.row,dict(q,liquidity_id=None,poi_id=None,final_level_id=None))
        self.assertEqual(r["selection_diagnostics"],["liquidity_not_declared","poi_not_declared","final_not_declared"])
    def test_saved_economics_and_export(self):
        f=ObjectiveBindingTests();f.setUp();self.addCleanup(f.doCleanups);x=f.fixture
        with ObserverStore(x.parent,**CFG) as o,M1EvidenceStore(x.path,o) as e:
            inputs={k:v for k,v in f.args.items() if k not in ("output","prefix_rows")}
            row=save_review(e,dict(**x.anchor,expected_head=None,review_inputs=inputs))
            q=request(row);q["trigger"]=f.args["selection"]["trigger"]
            q["final_level_id"]=f.args["selection"]["final_level_id"];q["intermediate_level_id"]=f.args["selection"]["intermediate_level_id"]
            before=e.history();r=from_store(e,q)
            self.assertNotIn("selection_conflicts_with_saved_economic_objective",r["selection_diagnostics"])
            self.assertIsNotNone(r["saved_economic_declaration_sha256"])
            bad=from_store(e,dict(q,final_level_id=None))
            self.assertIn("selection_conflicts_with_saved_economic_objective",bad["selection_diagnostics"])
            dest=x.parent.with_name("selection.json");self.assertEqual(export(e,q,dest),r)
            with self.assertRaises(FileExistsError):export(e,q,dest)
            self.assertEqual(e.history(),before)
