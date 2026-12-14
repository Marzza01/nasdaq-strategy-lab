import unittest,json
from fede_review_manifest_integrity import verify_current
from datetime import timedelta
from fractions import Fraction
from copy import deepcopy
from fede_2026_risk_position_review import review_plan,reconcile,build,PUBLIC
from fede_2026_bound_context_review import context_identity
from test_fede_2026_bound_context_review import packet
from test_fede_2026_position_management_review import fixture as position_fixture

def fixture(side=1):
    q=packet();_,h=context_identity(q["context"])
    plan=dict(context_sha256=h,known_at=q["context"]["as_of"],equity_usd="10000",
        risk_percent="0.5",side=side,entry_reference=100,initial_stop=100-side*5,
        contracts=4,entry_fee_per_contract="0.75",exit_fee_per_contract="0.75",
        entry_slippage_ticks=1,exit_slippage_ticks=1,evidence_ref="synthetic")
    return dict(context_packet=q,plan=plan)

def position_case(side=1):
    args=fixture(side);args["plan"]["contracts"]=3
    r=review_plan(**args)
    pos=position_fixture(side)
    cut=args["context_packet"]["context"]["as_of"]
    delta=cut+timedelta(seconds=2)-pos["entry_fill"]["at"]
    for row,keys in ((pos,("as_of",)),(pos["order"],("requested_at",)),
                     (pos["entry_fill"],("at","known_at")),(pos["plan"],("known_at",))):
        for k in keys:row[k]+=delta
    pos["entry_fill"]["price"]=100+side*0.25
    args.update(position=pos,position_binding=dict(risk_plan_sha256=r["risk_plan_sha256"],
        budget_snapshot_sha256=r["budget_snapshot_sha256"],trade_id="synthetic-trade",
        known_at=pos["entry_fill"]["known_at"],evidence_ref="synthetic"))
    return args

class RiskTests(unittest.TestCase):
    def test_floor_and_exact_boundary(self):
        q=fixture();r=review_plan(**q)
        self.assertEqual(r["maximum_whole_contracts"],4)
        self.assertEqual(Fraction(r["planned_total_risk_usd_exact"]),50)
        self.assertEqual(r["status"],"manual_risk_review_ready")
        q["plan"]["equity_usd"]="9999.99";r=review_plan(**q)
        self.assertEqual(r["maximum_whole_contracts"],3)
        self.assertIn("planned_quantity_exceeds_budget",r["blockers"])
    def test_range_and_bad_costs(self):
        for k,v in (("risk_percent","0.499"),("risk_percent","0.701"),("equity_usd",0),
                    ("entry_fee_per_contract",-1),("exit_slippage_ticks",True),("contracts",0),("initial_stop",101)):
            q=fixture();q["plan"][k]=v
            with self.assertRaises(ValueError):review_plan(**q)
    def test_risk_cap_not_minimum_quantity(self):
        q=fixture();q["plan"]["contracts"]=1
        self.assertTrue(review_plan(**q)["planned_risk_within_cap"])
        q["plan"]["equity_usd"]=100
        self.assertEqual(review_plan(**q)["maximum_whole_contracts"],0)
    def test_blocked_context_not_ready_even_with_valid_size(self):
        q=fixture();q["context_packet"]["budget_scope"]=None
        r=review_plan(**q)
        self.assertTrue(r["planned_risk_within_cap"])
        self.assertIn("opportunity_review_not_ready",r["blockers"])
        self.assertFalse(r["cash_risk_reserved"])
    def test_future_or_mismatched_plan(self):
        q=fixture();q["plan"]["known_at"]+=timedelta(seconds=1)
        with self.assertRaisesRegex(ValueError,"Future"):review_plan(**q)
        q=fixture();q["plan"]["context_sha256"]="other"
        with self.assertRaisesRegex(ValueError,"mismatch"):review_plan(**q)
    def test_actual_entry_replaces_estimates_both_sides(self):
        for side in (-1,1):
            q=position_case(side);r=reconcile(**q)
            self.assertEqual(Fraction(r["entry_implied_initial_risk_usd_exact"]),Fraction(75,2))
            self.assertEqual(r["entry_adverse_slippage_ticks"],1)
            self.assertTrue(r["entry_implied_risk_within_original_cap"])
            self.assertIsNone(r["remaining_account_risk_budget_usd"])
            self.assertFalse(r["execution_authorized"])
    def test_adverse_fill_over_cap(self):
        q=position_case();q["position"]["entry_fill"]["price"]=103
        r=reconcile(**q)
        self.assertFalse(r["entry_implied_risk_within_original_cap"])
        self.assertIn("reported_entry_implied_risk_exceeds_original_budget",r["blockers"])
    def test_binding_and_chronology_and_quantity(self):
        q=position_case();q["position_binding"]["budget_snapshot_sha256"]="other"
        with self.assertRaisesRegex(ValueError,"binding"):reconcile(**q)
        q=position_case();q["position"]["order"]["requested_at"]-=timedelta(seconds=2)
        with self.assertRaisesRegex(ValueError,"chronology"):reconcile(**q)
        q=position_case();q["position"]["entry_fill"]["contracts"]=2
        with self.assertRaisesRegex(ValueError,"differs"):reconcile(**q)
    def test_manifest_and_immutability(self):
        q=position_case();before=deepcopy(q);reconcile(**q);self.assertEqual(q,before)
        r=verify_current(build,PUBLIC)
        self.assertFalse(r["real_account_data_accessed"])
