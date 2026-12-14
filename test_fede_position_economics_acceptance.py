"""Section 536: acceptance through the actual Fede position/budget consumers."""
import unittest
from copy import deepcopy
from datetime import timedelta
from fractions import Fraction

from fede_2026_position_budget_lifecycle import review
from fede_2026_risk_position_review import reconcile
from test_fede_2026_position_budget_lifecycle import fixture, exit_at, bind
from test_fede_2026_risk_position_review import position_case
from test_fede_2026_position_management_review import execution


class PositionEconomicsAcceptanceTests(unittest.TestCase):
    def test_partial_stop_acknowledgement_and_full_closure(self):
        q = fixture()
        p = q["risk_inputs"]["position"]
        ent = p["entry_fill"]["at"]
        p["exit_fills"] = [exit_at(q, 20, 104, 1)]
        r = review(**q)
        self.assertTrue(r["ledger_execution_linked"])
        self.assertEqual(r["closed_net_usd_exact"], "6")
        self.assertEqual(r["position_economics"]["residual_net_at_stop_usd_exact"], "-25")
        self.assertEqual(r["position_economics"]["combined_net_at_stop_usd_exact"], "-19")
        self.assertEqual(r["position_economics"]["reported_stop_ticks"], 380)

        def event(sec, price):
            t = ent + timedelta(seconds=sec)
            return dict(at=t, known_at=t, price=price, evidence_ref="synthetic")

        p["events"] = dict(intermediate_touch=event(15, 104),
                           move_decision=event(25, 100.25),
                           amendment_request=event(35, 100.25))
        r = review(**q)
        self.assertFalse(r["stop_change_reported_acknowledged"])
        self.assertEqual(r["position_economics"]["reported_stop_ticks"], 380)
        p["events"]["amendment_acknowledged"] = event(45, 100.25)
        before = deepcopy(q)
        r = review(**q)
        self.assertEqual(q, before)
        self.assertTrue(r["stop_change_reported_acknowledged"])
        self.assertEqual(r["position_economics"]["reported_stop_ticks"], 401)
        self.assertEqual(r["position_economics"]["combined_net_at_stop_usd_exact"], "2")
        self.assertFalse(r["position_economics"]["broker_protection_authenticated"])
        self.assertFalse(r["position_economics"]["stop_amendment_authorized"])

        last = exit_at(q, 60, 100.25, 2)
        last["commission_usd"] = "1.5"
        p["exit_fills"].append(last)
        q["closure"] = dict(reason="break_even", at=last["at"],
                            known_at=last["known_at"], evidence_ref="synthetic")
        r = review(**q)
        self.assertEqual(r["closed_net_usd_exact"], "3")
        self.assertEqual(r["reported_remaining_contracts"], 0)
        self.assertIsNone(r["position_economics"]["reported_stop_ticks"])
        self.assertIsNone(r["position_economics"]["combined_net_at_stop_usd_exact"])
        self.assertEqual(r["position_economics"]["projection_status"], "flat_no_residual_projection")
        self.assertEqual(r["closure_reason_reported"], "break_even")
        self.assertTrue(r["session_slot_consumed_from_supplied_entry"])
        self.assertFalse(r["slot_released_by_exit"])
        self.assertFalse(r["reentry_authorized"])
        self.assertFalse(r["execution_authorized"])

    def test_symmetric_long_short_risk_reconciliation(self):
        for side in (-1, 1):
            with self.subTest(side=side):
                q = position_case(side)
                p = q["position"]
                x = execution(0, 100+side*4, 1)
                x["at"] = x["known_at"] = p["entry_fill"]["at"] + timedelta(seconds=20)
                p["exit_fills"] = [x]
                before = deepcopy(q)
                r = reconcile(**q)
                self.assertEqual(q, before)
                self.assertEqual(Fraction(r["entry_implied_initial_risk_usd_exact"]), Fraction(75, 2))
                e = r["position_economics"]
                self.assertEqual(e["closed_net_usd_exact"], "6")
                self.assertEqual(e["unallocated_entry_fee_usd_exact"], "3/2")
                self.assertEqual(e["residual_net_at_stop_usd_exact"], "-25")
                self.assertEqual(e["combined_net_at_stop_usd_exact"], "-19")
                self.assertFalse(e["source_stop_rule_confirmed"])
                self.assertFalse(r["execution_authorized"])

    def test_unlinked_entry_does_not_release_budget(self):
        q = fixture()
        q["risk_inputs"]["position"]["exit_fills"] = [exit_at(q, 20, 104, 1)]
        q["ledger_inputs"]["execution_reports"] = []
        q["ledger_inputs"]["events"].pop()
        bind(q)
        r = review(**q)
        self.assertFalse(r["ledger_execution_linked"])
        self.assertEqual(r["closed_net_usd_exact"], "6")
        self.assertEqual(r["position_economics"]["remaining_contracts"], 2)
        self.assertTrue(r["session_slot_consumed_from_supplied_entry"])
        self.assertFalse(r["slot_released_by_exit"])
        self.assertFalse(r["reentry_authorized"])
        self.assertFalse(r["execution_authorized"])


if __name__ == "__main__":
    unittest.main()
