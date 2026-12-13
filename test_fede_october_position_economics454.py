import unittest,json
from fede_october_position_economics454 import fixture,project,build,PUBLIC
from fede_october_management411 import review
class EconomicsTests(unittest.TestCase):
    def test_partial_and_flat(self):
        r=project(fixture());a,b,c=r["rows"][3:]
        self.assertEqual(a["weighted_entry_ticks_exact"],"105")
        self.assertEqual(a["residual_cost_neutral_reference_ticks"],108)
        self.assertEqual(b["realized_net_usd_exact"],"18")
        self.assertEqual(b["residual_cost_neutral_reference_ticks"],113)
        self.assertEqual(b["campaign_cost_neutral_reference_ticks"],95)
        self.assertEqual(b["campaign_net_if_remaining_exited_at_modeled_stop_usd_exact"],"4")
        self.assertEqual(b["conservative_total_exposure_usd_exact"],"14")
        self.assertEqual(c["realized_net_usd_exact"],"6")
        self.assertEqual(c["conservative_total_exposure_usd_exact"],"12")
        self.assertIsNone(c["residual_cost_neutral_reference_ticks"])
    def test_short_symmetry(self):
        a=project(fixture(1));b=project(fixture(-1))
        for x,y in zip(a["rows"],b["rows"]):
            for k in ("realized_net_usd_exact","conservative_total_exposure_usd_exact","campaign_net_if_remaining_exited_at_modeled_stop_usd_exact"):
                self.assertEqual(x[k],y[k])
            for k in ("residual_cost_neutral_reference_ticks","campaign_cost_neutral_reference_ticks"):
                if x[k] is not None:self.assertEqual(x[k]+y[k],220)
    def test_fractional_tick_rounding(self):
        q=fixture();q["events"][0]["fee_usd"]="1/3";q["events"]=q["events"][:1]
        r=project(q)["rows"][0]
        self.assertEqual(r["residual_cost_neutral_reference_ticks"],103)
        self.assertEqual(r["residual_net_at_rounded_reference_usd_exact"],"2/3")
    def test_legacy_and_no_profit_credit(self):
        q=fixture();p=review(q);r=project(q)
        self.assertEqual(r["parent_review_sha256"],p["review_sha256"])
        self.assertEqual(r["peak_conservative_exposure_usd_exact"],"18")
        self.assertFalse(r["execution_authorized"])
        q["events"].append(dict(q["events"][3],id="7",at="2026-10-09T14:00:07+00:00",known_at="2026-10-09T14:00:07+00:00"))
        with self.assertRaisesRegex(ValueError,"Reentry"):project(q)
    def test_report(self):
        self.assertEqual(build(),json.loads(PUBLIC.read_text(encoding="utf-8")))
