import unittest,json
from fede_review_manifest_integrity import verify_current
from copy import deepcopy
from datetime import timedelta
from fede_2026_position_budget_lifecycle import review,build,PUBLIC
from fede_2026_session_budget_review import review_budget
from fede_2026_bound_context_review import digest
from test_fede_2026_risk_position_review import position_case
from test_fede_2026_position_management_review import execution

def fixture():
    q=position_case();p=q["position"];entry=p["entry_fill"]["at"];cut=p["as_of"]
    later=deepcopy(q["context_packet"]["ledger_inputs"]);later["as_of"]=cut
    later["events"].append(dict(opportunity_id="a",model="M1",state="taken",event_at=entry,known_at=entry,evidence_ref="synthetic"))
    later["execution_reports"]=[dict(trade_id="synthetic-trade",opportunity_id="a",event_at=entry,known_at=entry,evidence_ref="synthetic")]
    for c in later["coverage"]:c["end"]=c["known_at"]=cut
    result=dict(risk_inputs=q,ledger_inputs=later,binding={})
    bind(result);return result

def bind(q):
    r=q["risk_inputs"];p=r["position"];b=r["position_binding"]
    q["binding"]=dict(account_scope=r["context_packet"]["context"]["account_scope"],context_sha256=r["plan"]["context_sha256"],
        risk_plan_sha256=b["risk_plan_sha256"],trade_id=b["trade_id"],budget_sha256=digest(review_budget(**q["ledger_inputs"])),
        known_at=p["as_of"],evidence_ref="synthetic")

def exit_at(q,seconds,price,num):
    r=execution(0,price,num);r["at"]=r["known_at"]=q["risk_inputs"]["position"]["entry_fill"]["at"]+timedelta(seconds=seconds)
    return r

class LifecycleTests(unittest.TestCase):
    def test_open(self):
        r=review(**fixture());self.assertTrue(r["ledger_execution_linked"])
        self.assertEqual(r["later_ledger_budget"],"consumed_reported");self.assertEqual(r["reported_remaining_contracts"],3)
        self.assertFalse(r["reentry_authorized"])
    def test_partial(self):
        q=fixture();q["risk_inputs"]["position"]["exit_fills"]=[exit_at(q,20,104,1)]
        r=review(**q);self.assertEqual(r["reported_remaining_contracts"],2)
        self.assertTrue(r["session_slot_consumed_from_supplied_entry"]);self.assertFalse(r["slot_released_by_exit"])
    def test_full_exit_reasons(self):
        for reason,price in (("tp",110),("sl",95),("break_even",100.25),("manual",102)):
            q=fixture();x=exit_at(q,50,price,3);q["risk_inputs"]["position"]["exit_fills"]=[x]
            q["closure"]=dict(reason=reason,at=x["at"],known_at=x["known_at"],evidence_ref="synthetic")
            r=review(**q);self.assertEqual(r["reported_remaining_contracts"],0);self.assertEqual(r["closure_reason_reported"],reason)
            self.assertFalse(r["slot_released_by_exit"]);self.assertFalse(r["reentry_authorized"])
            if reason=="break_even":self.assertLess(r["closed_net_usd"],0)
    def test_price_not_reason(self):
        q=fixture();q["risk_inputs"]["position"]["exit_fills"]=[exit_at(q,50,110,3)]
        r=review(**q);self.assertIsNone(r["closure_reason_reported"]);self.assertIn("full_exit_reason_unresolved",r["blockers"])
    def test_unlinked_fill_still_blocks(self):
        q=fixture();q["ledger_inputs"]["execution_reports"]=[];q["ledger_inputs"]["events"].pop();bind(q)
        r=review(**q);self.assertFalse(r["ledger_execution_linked"]);self.assertTrue(r["session_slot_consumed_from_supplied_entry"])
        self.assertIn("position_execution_not_reconciled_to_later_ledger",r["blockers"])
    def test_wrong_binding_or_cut(self):
        q=fixture();q["binding"]["account_scope"]="other"
        with self.assertRaises(ValueError):review(**q)
        q=fixture();q["ledger_inputs"]["as_of"]+=timedelta(seconds=1)
        with self.assertRaises(ValueError):review(**q)
    def test_no_closed_claim_on_partial(self):
        q=fixture();x=exit_at(q,20,104,1);q["risk_inputs"]["position"]["exit_fills"]=[x]
        q["closure"]=dict(reason="tp",at=x["at"],known_at=x["known_at"],evidence_ref="synthetic")
        with self.assertRaises(ValueError):review(**q)
    def test_prior_history_preserved(self):
        q=fixture();q["ledger_inputs"]["events"][0]["evidence_ref"]="changed";bind(q)
        self.assertIn("earlier_opportunity_history_not_preserved",review(**q)["blockers"])
    def test_report_and_immutability(self):
        q=fixture();before=deepcopy(q);review(**q);self.assertEqual(q,before)
        verify_current(build,PUBLIC)
    def test_acknowledged_break_even_and_partial(self):
        q=fixture();p=q["risk_inputs"]["position"];ent=p["entry_fill"]["at"]
        def ev(sec,price):
            t=ent+timedelta(seconds=sec)
            return dict(at=t,known_at=t,price=price,evidence_ref="synthetic")
        p["events"]={"intermediate_touch":ev(15,104),"move_decision":ev(25,100.25),
                     "amendment_request":ev(35,100.25),"amendment_acknowledged":ev(45,100.25)}
        p["exit_fills"]=[exit_at(q,20,104,1)]
        r=review(**q);self.assertTrue(r["stop_change_reported_acknowledged"])
        self.assertEqual(r["reported_remaining_contracts"],2);self.assertFalse(r["slot_released_by_exit"])
        x=exit_at(q,60,100.25,2);p["exit_fills"].append(x)
        q["closure"]=dict(reason="break_even",at=x["at"],known_at=x["known_at"],evidence_ref="synthetic")
        r=review(**q);self.assertEqual(r["reported_remaining_contracts"],0)
        self.assertTrue(r["session_slot_consumed_from_supplied_entry"]);self.assertFalse(r["reentry_authorized"])
    def test_late_report_cannot_link_earlier_claim(self):
        q=fixture();p=q["risk_inputs"]["position"];ent=p["entry_fill"]["at"]
        known=ent+timedelta(seconds=1);p["entry_fill"]["known_at"]=known
        q["risk_inputs"]["position_binding"]["known_at"]=known
        r=review(**q);self.assertFalse(r["ledger_execution_linked"])
        self.assertTrue(r["session_slot_consumed_from_supplied_entry"])
