import unittest
from datetime import datetime,timedelta,timezone
from copy import deepcopy
from fractions import Fraction
from fede_partial_entry_review import review,digest
from fede_day17_19_execution_review import review_fills

T=datetime(2026,10,1,14,tzinfo=timezone.utc)
def event(i,kind,price,qty,commission="1"):
    t=T+timedelta(seconds=i)
    return dict(fill_id=str(i),kind=kind,fill=dict(at=t,known_at=t,evidence_ref="fixture",price=price,contracts=qty,commission_usd=commission))
def fixture():
    return dict(as_of=T+timedelta(minutes=1),side=1,order=dict(type="limit",requested_at=T,limit_price=101,contracts=4,evidence_ref="fixture"),
        risk=dict(initial_stop=95,budget_usd=50,estimated_exit_fee_per_contract="0.5",estimated_exit_slippage_ticks=1,known_at=T,evidence_ref="fixture"),
        events=[event(1,"entry",100,2),event(2,"exit",102,1),event(3,"entry",101,2),event(4,"exit",103,2)])

class PartialEntryTests(unittest.TestCase):
    def test_fifo_interleaving(self):
        q=fixture();before=deepcopy(q);r=review(**q);p=r["payload"]
        self.assertEqual(q,before);self.assertEqual(r["payload_sha256"],digest(p))
        self.assertEqual((p["entry_contracts"],p["closed_contracts"],p["remaining_contracts"]),(4,3,1))
        self.assertEqual(Fraction(p["closed_gross_usd_exact"]),14)
        self.assertEqual(Fraction(p["closed_net_usd_exact"]),Fraction(21,2))
        self.assertEqual(Fraction(p["unallocated_entry_fees_usd_exact"]),Fraction(1,2))
        self.assertEqual(Fraction(p["cumulative_entry_risk_usd_exact"]),50)
        self.assertEqual(Fraction(p["peak_open_initial_stop_cost_scenario_usd_exact"]),Fraction(77,2))
        self.assertTrue(p["cumulative_entry_risk_within_declared_budget"])
        self.assertFalse(p["execution_authorized"])
    def test_full_close_and_no_reentry(self):
        q=fixture();q["events"].append(event(5,"exit",104,1))
        p=review(**q)["payload"];self.assertEqual(p["remaining_contracts"],0)
        self.assertEqual(p["unallocated_entry_fees_usd_exact"],"0");self.assertFalse(p["slot_released_by_exit"])
        q=fixture();q["events"]=[event(1,"entry",100,1),event(2,"exit",101,1),event(3,"entry",100,1)]
        with self.assertRaisesRegex(ValueError,"Reentry"):review(**q)
    def test_incomplete_order_not_cancelled(self):
        q=fixture();q["events"]=q["events"][:1];p=review(**q)["payload"]
        self.assertEqual(p["unfilled_order_quantity"],2);self.assertEqual(p["order_remainder_status"],"unresolved")
        self.assertTrue(p["entry_slot_consumed_from_supplied_fill"])
        q["events"]=[];self.assertFalse(review(**q)["payload"]["entry_slot_consumed_from_supplied_fill"])
    def test_risk_over_cap_and_no_profit_credit(self):
        q=fixture();q["risk"]["budget_usd"]=40;p=review(**q)["payload"]
        self.assertFalse(p["cumulative_entry_risk_within_declared_budget"]);self.assertTrue(p["peak_open_risk_within_declared_budget"])
        q["risk"]["known_at"]=T+timedelta(seconds=1)
        with self.assertRaises(ValueError):review(**q)
    def test_invalid_fills(self):
        for evs in ([event(1,"entry",102,1)],[event(1,"entry",100,5)],[event(1,"exit",100,1)],[event(1,"entry",100,1),event(1,"entry",100,1)],[event(2,"entry",100,1),event(1,"entry",100,1)],[event(1,"entry",94,1)],[event(61,"entry",100,1)]):
            q=fixture();q["events"]=evs
            with self.subTest(evs=evs),self.assertRaises(ValueError):review(**q)
    def test_short_and_single_fill_parity(self):
        q=fixture();q["side"]=-1;q["order"]["limit_price"]=99;q["risk"]["initial_stop"]=105
        q["events"]=[event(1,"entry",100,4,"2"),event(2,"exit",98,2,"1")]
        p=review(**q)["payload"]
        old=review_fills(as_of=q["as_of"],side=-1,order=q["order"],entry_fill=q["events"][0]["fill"],exit_fills=[q["events"][1]["fill"]])
        self.assertEqual(float(Fraction(p["closed_net_usd_exact"])),old["closed_net_usd"])
        self.assertEqual(p["remaining_contracts"],old["remaining_contracts"])
