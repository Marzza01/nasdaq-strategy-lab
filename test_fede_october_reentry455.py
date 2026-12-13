import unittest,json
from fede_october_reentry455 import fixture,review,build,PUBLIC
class ReentryTests(unittest.TestCase):
    def test_new_sequence(self):
        r=review(**fixture());self.assertEqual(r["diagnostics"],[])
        self.assertEqual(r["previous_net_usd_exact"],"-5")
        self.assertEqual(r["remaining_declared_daily_budget_usd_exact"],"195")
        self.assertLess(r["previous_exit_known_at"],r["liquidity"]["first_new_sweep"])
        self.assertLess(r["liquidity"]["first_new_sweep"],r["trigger"]["observed_at"])
        self.assertFalse(r["execution_authorized"])
    def test_budget_conflict(self):
        r=review(**dict(fixture(),proposed_risk_usd=196))
        self.assertIn("proposed_risk_exceeds_declared_remaining_daily_budget",r["diagnostics"])
    def test_open_position_rejected(self):
        q=fixture();q["previous"]["management"]["events"].pop()
        with self.assertRaisesRegex(ValueError,"explicitly flat"):review(**q)
    def test_reused_trigger(self):
        q=fixture();q["trigger"]=q["previous"]["initial_selection"]
        r=review(**q);self.assertIn("initial_trigger_reused",r["diagnostics"])
        self.assertIn("trigger_not_strictly_after_prior_exit_evidence",r["diagnostics"])
    def test_report(self):
        self.assertEqual(build(),json.loads(PUBLIC.read_text(encoding="utf-8")))
