"""Section 542: causal liquidity/POI declaration through the existing M1 dossier."""
import unittest
from copy import deepcopy
from datetime import datetime
from fede_2026_bound_context_review import digest
from fede_2026_model_review_contract import bound_minute_prefix
from fede_2026_m1_objective_risk_binding import review_objective_risk
from fede_structure_liquidity_poi_tool import from_observer,compare_at
import test_fede_2026_m1_objective_risk_binding as fixtures


class ObjectivePOIBindingTests(unittest.TestCase):
    def setUp(self):
        self.fixture=fixtures.ObjectiveBindingTests()
        self.addCleanup(self.fixture.doCleanups)
        self.fixture.setUp()
        self.args=self.fixture.args
        q={k:self.args[k] for k in ("output","prefix_rows","record_id")}
        self.inv=from_observer(**q)
        p=self.args["output"]["payload"]
        ob=next(o for o in p["observations"] if o["cadence"]==60 and
                any(c["record_id"]==q["record_id"] for c in o["candidate_geometry"]))
        minute=bound_minute_prefix(p,q["prefix_rows"],ob["completed_bars"])
        self.bars=[dict(timestamp=b.start,open=b.open,high=b.high,low=b.low,close=b.close) for b in minute]
        l=self.inv["payload"]["liquidity"][0]
        z=self.inv["payload"]["poi"][0]
        self.ids=dict(liquidity_id=l["reference_id"],poi_id=z["reference_id"])
        self.clock=max(l["available_at"],z["available_at"])
        self.comparison=compare_at(output=self.inv,bars=self.bars,
            selection_at=datetime.fromisoformat(self.clock),**self.ids)
        self.selection=dict(**self.ids,selection_at=self.clock,
            review_sha256=self.comparison["review_sha256"],evidence_ref="synthetic declared pair")

    def with_selection(self):
        a=deepcopy(self.args)
        a["selection"]["liquidity_poi_selection"]=deepcopy(self.selection)
        return a

    def test_objective_binding_retains_exact_comparison_and_legacy_economics(self):
        base=review_objective_risk(**self.args)
        a=self.with_selection();before=deepcopy(a)
        r=review_objective_risk(**a)
        self.assertEqual(a,before)
        d=r["objective_declaration"]
        self.assertEqual(d["liquidity_poi_selection"]["review"],self.comparison)
        self.assertEqual(d["liquidity_poi_selection"]["scope"],"observer_completed_prefix_only")
        self.assertEqual(d["record_id"],a["record_id"])
        self.assertEqual(r["objective_declaration_sha256"],digest(d))
        self.assertNotEqual(r["objective_declaration_sha256"],base["objective_declaration_sha256"])
        self.assertEqual({k:v for k,v in d.items() if k!="liquidity_poi_selection"},base["objective_declaration"])
        self.assertEqual(r["planned_gross_reward_risk_exact"],base["planned_gross_reward_risk_exact"])
        self.assertFalse(d["liquidity_poi_selection"]["source_selection_confirmed"])
        self.assertFalse(r["execution_authorized"])

    def test_wrong_digest_reference_and_future_clock_rejected(self):
        for k,v in (("review_sha256","0"*64),("poi_id","foreign"),
                    ("selection_at","2027-01-01T00:00:00+00:00"),("evidence_ref","")):
            a=self.with_selection();a["selection"]["liquidity_poi_selection"][k]=v
            with self.subTest(k=k),self.assertRaises(ValueError):
                review_objective_risk(**a)
        a=self.with_selection();a["selection"]["liquidity_poi_selection"].pop("selection_at")
        with self.assertRaises(ValueError):review_objective_risk(**a)

    def test_durable_objective_position_and_backup_replay(self):
        self.fixture.args=self.with_selection()
        # Existing full acceptance: immutable declared risk, position and exit,
        # budget, backup and restore; includes the new declaration hash.
        self.fixture.check_durable_objective_position_and_backup()


if __name__=="__main__":
    unittest.main()
