import unittest,json
from fede_risk_version_comparison452 import source,scenario,november_interval,build,PUBLIC
from test_fede_november_profile431 import fixture,trade
class VersionRiskTests(unittest.TestCase):
    def test_sources(self):
        r=source();self.assertFalse(r["versions_interchangeable"])
        self.assertIsNone(r["october"]["universal_daily_limit"])
    def test_loss_intervals(self):
        for k,interval in (("none",[5000,7000]),("loss50",[5000,5000]),("loss70",None)):
            r=scenario(k);self.assertEqual(r["november"]["reviewable_interval_cents"],interval)
            self.assertEqual(r["august"]["budget_status"],"not_consumed_reported" if k=="none" else "consumed_reported")
    def test_terminal_and_uncertain(self):
        for k in ("win","be","be_with_cost","two_losses","unknown","after_window"):
            r=scenario(k);self.assertIsNone(r["november"]["reviewable_interval_cents"])
            self.assertFalse(r["november"]["execution_authorized"])
        self.assertEqual(scenario("after_window")["august"]["budget_status"],"not_consumed_reported")
    def test_integer_cent_bounds_and_proposal_separate(self):
        q=fixture();q["equity_cents"]=1000001;q["proposed_risk_cents"]=5000
        r=november_interval(q);self.assertEqual(r["reviewable_interval_cents"],[5001,7000])
        self.assertIn("proposed_risk_outside_reported_band",r["proposal_blockers"])
        q["trades"]=[trade(n=-5000)];self.assertIsNone(november_interval(q)["arithmetic_interval_cents"])
    def test_report(self):
        self.assertEqual(build(),json.loads(PUBLIC.read_text(encoding="utf-8")))
