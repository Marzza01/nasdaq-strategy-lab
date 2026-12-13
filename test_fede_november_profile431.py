import unittest,json
from copy import deepcopy
from fede_november_profile431 import documentary,review,PUBLIC
def fixture():
    return dict(day="2026-11-24",cut="2026-11-24T10:00:00-05:00",equity_cents=1000000,equity_known_at="2026-11-24T09:00:00-05:00",
      coverage=dict(start="2026-11-24T00:00:00-05:00",end="2026-11-24T10:00:00-05:00",known_at="2026-11-24T10:00:00-05:00",evidence_ref="synthetic"),
      trades=[],proposed_risk_cents=5000)
def trade(i=1,n=-5000,k="sl"):
    return dict(trade_id=str(i),entry_at="2026-11-24T09:"+("31" if i==1 else "41")+":00-05:00",closed_at="2026-11-24T09:"+("40" if i==1 else "50")+":00-05:00",known_at="2026-11-24T09:"+("40" if i==1 else "50")+":00-05:00",net_cents=n,exit_kind=k,evidence_ref="synthetic")
class NovemberTests(unittest.TestCase):
    def test_source(self):
        r=documentary();self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")));self.assertTrue(r["risk"]["stop_after_two_losses"]);self.assertIsNone(r["entry"]["first_eligible_selector"])
    def test_remaining_budget(self):
        q=fixture();self.assertTrue(review(q)["comparison_passed"])
        q["trades"]=[trade()];self.assertTrue(review(q)["comparison_passed"])
        q["trades"]=[trade(n=-7000)];r=review(q)
        self.assertEqual(r["remaining_cap_cents_exact"],"3000")
        self.assertIn("remaining_cap_below_reported_minimum",r["blockers"]);self.assertFalse(r["comparison_passed"])
    def test_terminal_outcomes(self):
        q=fixture();q["trades"]=[trade(n=4000,k="tp")]
        self.assertIn("winning_position_or_tp_reported",review(q)["blockers"])
        q["trades"]=[trade(n=-2000),trade(2,n=-2000)]
        self.assertIn("two_losing_positions_or_sl_reported",review(q)["blockers"])
        q["trades"]=[trade(n=0,k="be")]
        self.assertIn("break_even_policy_unresolved",review(q)["blockers"])
    def test_coverage_clock_and_future(self):
        q=fixture();q["coverage"]=None
        self.assertIn("complete_declared_day_coverage_missing",review(q)["blockers"])
        q["cut"]="2026-11-24T10:15:00-05:00"
        self.assertIn("outside_november_half_open_window",review(q)["blockers"])
        q=fixture();q["trades"]=[trade()];q["trades"][0]["known_at"]="2026-11-24T10:01:00-05:00"
        with self.assertRaises(ValueError):review(q)
    def test_no_risk_resizing(self):
        q=fixture();q["proposed_risk_cents"]=3000
        self.assertIn("proposed_risk_outside_reported_band",review(q)["blockers"])
        self.assertFalse(review(q)["execution_authorized"])
