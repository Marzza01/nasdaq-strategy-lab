import unittest
from copy import deepcopy
from datetime import timedelta
from fractions import Fraction
from fede_2026_partial_budget_review import prepare,review,decimal_text
from fede_2026_session_budget_review import review_budget
from fede_2026_bound_context_review import digest
from test_fede_2026_risk_position_review import fixture as risk_fixture
from test_fede_2026_bound_context_review import packet
from fede_2026_risk_position_review import review_plan

def fixture(session="NY_AM",side=1):
    a=risk_fixture(side)
    a["context_packet"]=packet(session=session)
    ctx=a["context_packet"]["context"]
    from fede_2026_bound_context_review import context_identity
    a["plan"]["context_sha256"]=context_identity(ctx)[1];a["plan"]["known_at"]=ctx["as_of"]
    pre=ctx["as_of"]
    def ev(s,kind,px,qty):
        t=pre+timedelta(seconds=s)
        return dict(fill_id=str(s),kind=kind,fill=dict(at=t,known_at=t,evidence_ref="fixture",price=px,contracts=qty,commission_usd="1"))
    a.update(as_of=pre+timedelta(seconds=60),trade_id="one",order_id="order",
        order=dict(type="market",requested_at=pre,limit_price=None,contracts=4,evidence_ref="fixture"),
        events=[ev(1,"entry",100,2),ev(2,"exit",100+side*2,1),ev(3,"entry",100+side,2),ev(4,"exit",100+side*3,3)])
    later=deepcopy(a["context_packet"]["ledger_inputs"]);later["as_of"]=a["as_of"]
    first=a["events"][0]["fill"]["at"]
    later["events"].append(dict(opportunity_id="a",model="M1",state="taken",event_at=first,known_at=first,evidence_ref="fixture"))
    later["execution_reports"]=[dict(trade_id="one",opportunity_id="a",event_at=first,known_at=first,evidence_ref="fixture")]
    for c in later["coverage"]:c["end"]=c["known_at"]=a["as_of"]
    q=dict(position_inputs=a,ledger_inputs=later);bind(q);return q

def bind(q):
    a=q["position_inputs"]
    q["binding"]=dict(position_sha256=prepare(**a)["identity_sha256"],later_budget_sha256=digest(review_budget(**q["ledger_inputs"])),
        known_at=a["as_of"],evidence_ref="fixture")

class PartialBudgetTests(unittest.TestCase):
    def test_one_slot_both_sessions_and_sides(self):
        for s in ("NY_AM","ASIA_PM"):
            for side in (-1,1):
                q=fixture(s,side);before=deepcopy(q);r=review(**q)
                self.assertEqual(q,before);self.assertTrue(r["ledger_execution_linked"])
                self.assertEqual(r["supplied_entry_fill_count"],2)
                self.assertEqual(r["later_ledger_budget"],"consumed_reported")
                self.assertTrue(r["session_slot_consumed_from_supplied_entry"]);self.assertFalse(r["slot_released_by_exit"])
                self.assertIsNone(r["actual_trade_count"]);self.assertEqual(r["ledger_reports_created"],0)
                self.assertFalse(r["execution_authorized"])
    def test_no_link_still_consumed(self):
        q=fixture();q["ledger_inputs"]["events"].pop();q["ledger_inputs"]["execution_reports"]=[];bind(q)
        r=review(**q);self.assertFalse(r["ledger_execution_linked"]);self.assertTrue(r["session_slot_consumed_from_supplied_entry"])
    def test_first_fill_clock_and_availability(self):
        q=fixture();q["position_inputs"]["events"][0]["fill"]["known_at"]+=timedelta(seconds=1);bind(q)
        self.assertFalse(review(**q)["ledger_execution_linked"])
        q=fixture();t=q["position_inputs"]["events"][2]["fill"]["at"]
        q["ledger_inputs"]["events"][-1]["event_at"]=q["ledger_inputs"]["events"][-1]["known_at"]=t
        q["ledger_inputs"]["execution_reports"][0]["event_at"]=q["ledger_inputs"]["execution_reports"][0]["known_at"]=t;bind(q)
        self.assertFalse(review(**q)["ledger_execution_linked"])
    def test_tampering_and_order_identity(self):
        for change in ("order","fills","ledger"):
            q=fixture()
            if change=="order":q["position_inputs"]["order_id"]="other"
            elif change=="fills":q["position_inputs"]["events"][0]["fill"]["commission_usd"]="2"
            else:q["ledger_inputs"]["execution_reports"][0]["evidence_ref"]="other"
            with self.assertRaisesRegex(ValueError,"binding mismatch"):review(**q)
    def test_no_fill_not_proof_of_no_trade(self):
        q=fixture();q["position_inputs"]["events"]=[];bind(q)
        r=review(**q);self.assertIsNone(r["session_slot_consumed_from_supplied_entry"])
        self.assertIn("trade_report_without_supplied_entry",r["blockers"])
    def test_risk_and_prior_history(self):
        q=fixture();q["position_inputs"]["events"][2]["fill"]["price"]=104
        q["ledger_inputs"]["events"][0]["evidence_ref"]="changed";bind(q)
        r=review(**q)
        self.assertIn("cumulative_entry_risk_exceeds_original_budget",r["blockers"])
        self.assertIn("earlier_opportunity_history_not_preserved",r["blockers"])
        self.assertIsNone(r["remaining_account_risk_budget_usd"])
    def test_exact_budget_and_bad_quantity(self):
        for x in ("1/200","99999999999999999999999/100000","3/8","0","-1/20"):
            self.assertEqual(Fraction(decimal_text(x)),Fraction(x))
        q=fixture();q["position_inputs"]["order"]["contracts"]=3
        with self.assertRaisesRegex(ValueError,"quantity"):prepare(**q["position_inputs"])
