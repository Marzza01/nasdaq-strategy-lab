import unittest
from copy import deepcopy
from datetime import timedelta
from fede_2026_m1_objective_risk_binding import review_objective_risk,reconcile_objective_position
from fede_2026_model_review_contract import observer_m1_review,review_observer_m1_risk
from fede_live_observer_store import ObserverStore
from test_fede_live_observer_store import CFG
import test_fede_m1_evidence_store as fixtures

class ObjectiveBindingTests(unittest.TestCase):
    def setUp(self):
        from unittest.mock import patch
        original=fixtures.row
        def row_with_objectives(o,i,prices=None):
            # Isolated completed extrema on the warmup prefix, both directions.
            special={20:(400,404,340,400),40:(400,460,396,400),
                     60:(400,404,360,400),80:(400,440,396,400)}
            if i in special:return original(o,i,special[i])
            return original(o,i) if prices is None else original(o,i,prices)
        self.fixture=fixtures.EvidenceTests()
        with patch.object(fixtures,"row",side_effect=row_with_objectives):
            self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        f=self.fixture
        with ObserverStore(f.parent,**CFG) as s:self.rows=deepcopy(s.observer.rows)
        self.args={k:deepcopy(f.risk[k]) for k in ("record_id","context_packet","plan")}
        self.args.update(output=f.output,prefix_rows=self.rows)
        r=next(r for r in observer_m1_review(f.output,prefix_rows=self.rows) if r["record_id"]==f.risk["record_id"])
        self.cut=self.args["context_packet"]["context"]["as_of"]
        trigger=next(k for k,v in r["objective_ladders"].items() if v is not None and v["cut"]==self.cut.isoformat())
        levels=r["objective_ladders"][trigger]["levels"]
        self.assertTrue(levels)
        self.levels=levels
        plan=self.args["plan"];side=plan["side"];entry=self.rows[-1]["close_ticks"]/4
        plan.update(entry_reference=entry,initial_stop=entry-side*5)
        pre=review_observer_m1_risk(**self.args)
        selection=dict(record_id=self.args["record_id"],observer_payload_sha256=f.output["payload_sha256"],
            risk_plan_sha256=pre["declared_risk_review"]["risk_plan_sha256"],history_sha256=None,
            trigger=trigger,final_level_id=levels[-1]["level_id"],
            intermediate_level_id=levels[0]["level_id"] if len(levels)>1 else None,
            contextual_dol_level_id=levels[-1]["level_id"],known_at=self.cut,evidence_ref="synthetic")
        self.args["selection"]=selection

    def test_bound_risk_and_position(self):
        pre=review_objective_risk(**self.args)
        roles=pre["objective_declaration"]["roles"]
        self.assertGreater(roles["final"]["planned_entry_distance_ticks"],0)
        self.assertFalse(pre["execution_authorized"])
        self.assertFalse(pre["break_even_authorized"])
        f=self.fixture
        f.risk["plan"]=self.args["plan"]
        p=f.position({"result":pre})
        position=p["position"];position["entry_fill"]["price"]=self.args["plan"]["entry_reference"]
        position["plan"].update(initial_stop=self.args["plan"]["initial_stop"],
            final_target=roles["final"]["price_ticks"]/4,
            intermediate=roles["intermediate"]["price_ticks"]/4 if roles["intermediate"] else None)
        args=dict(self.args,objective_binding_sha256=pre["objective_declaration_sha256"],
            **{k:p[k] for k in ("position","position_binding","position_scope","post_ledger_inputs")})
        result=reconcile_objective_position(**args)
        self.assertTrue(result["reported_budget_consumed"])
        self.assertFalse(result["execution_authorized"])
        bad=deepcopy(args);bad["position"]["plan"]["final_target"]+=self.args["plan"]["side"]*.25
        with self.assertRaisesRegex(ValueError,"objectives differ"):reconcile_objective_position(**bad)
        bad=deepcopy(args);bad["objective_binding_sha256"]="different"
        with self.assertRaisesRegex(ValueError,"binding mismatch"):reconcile_objective_position(**bad)
        bad=deepcopy(args);bad["position"]["plan"]["known_at"]=bad["position"]["order"]["requested_at"]+timedelta(microseconds=1)
        with self.assertRaisesRegex(ValueError,"unavailable by order"):reconcile_objective_position(**bad)

    def test_reject_changed_declaration(self):
        for k,v in (("record_id","foreign"),("history_sha256","wrong"),("risk_plan_sha256","wrong"),
            ("final_level_id","foreign"),("known_at",self.cut+timedelta(seconds=1)),
            ("intermediate_level_id",self.args["selection"]["final_level_id"])):
            bad=deepcopy(self.args);bad["selection"][k]=v
            with self.subTest(k=k),self.assertRaises(ValueError):review_objective_risk(**bad)
