import unittest,json
from copy import deepcopy
from fede_october_management411 import review,source,PUBLIC
def packet():
    def event(i,kind,**extra):
        t=f"2026-10-09T14:00:{i:02d}+00:00"
        return dict(id=str(i),kind=kind,at=t,known_at=t,evidence_ref="synthetic",**extra)
    return dict(instrument="MNQ",side=1,cut="2026-10-09T14:01:00+00:00",
      plan=dict(known_at="2026-10-09T14:00:00+00:00",evidence_ref="fixture",initial_stop_ticks=90,
      trade_budget_usd=30,daily_budget_usd=50,prior_daily_loss_usd=20,exit_fee_per_contract_usd="1/2",slippage_ticks=1),
      events=[event(1,"entry",price_ticks=100,contracts=2,fee_usd=1,confirmation_id=None),
      event(2,"confirmation",basis="30s_ifvg",reference_id="fixture-gap"),
      event(3,"stop",stop_ticks=99,protected_reference="fixture-low",confirmation_id="2"),
      event(4,"entry",price_ticks=110,contracts=2,fee_usd=1,confirmation_id="2"),
      event(5,"exit",price_ticks=120,contracts=2,fee_usd=1)])
class ManagementTests(unittest.TestCase):
    def test_source(self):
        r=source();self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual(r["example_amounts_usd"]["base"],250);self.assertIsNone(r["source_universal_daily_limit"])
    def test_average_and_risk(self):
        r=review(packet());rows=r["timeline"]
        self.assertEqual(rows[0]["conservative_exposure_usd_exact"],"13")
        self.assertEqual(rows[3]["weighted_entry_ticks_exact"],"105")
        self.assertEqual(rows[3]["conservative_exposure_usd_exact"],"18")
        self.assertEqual(rows[4]["realized_net_usd_exact"],"18")
        self.assertEqual(rows[4]["weighted_entry_ticks_exact"],"110")
        self.assertFalse(r["execution_authorized"])
    def test_future_and_reuse(self):
        q=packet();q["events"][1]["known_at"]="2026-10-09T14:00:05+00:00"
        with self.assertRaises(ValueError):review(q)
        q=packet();q["events"][4]=dict(q["events"][3],id="5",at=q["events"][4]["at"],known_at=q["events"][4]["at"])
        with self.assertRaisesRegex(ValueError,"already used"):review(q)
    def test_budget_and_stop(self):
        q=packet();q["plan"]["trade_budget_usd"]=10
        self.assertFalse(review(q)["within_trade_budget"])
        q=packet();q["events"][2]["stop_ticks"]=89
        with self.assertRaisesRegex(ValueError,"tighten"):review(q)
    def test_flat_reentry(self):
        q=packet();q["events"][4]["contracts"]=4
        self.assertIsNone(review(q)["timeline"][-1]["weighted_entry_ticks_exact"])
        q["events"].append(dict(q["events"][3],id="6",at="2026-10-09T14:00:06+00:00",known_at="2026-10-09T14:00:06+00:00"))
        with self.assertRaisesRegex(ValueError,"Reentry"):review(q)

    def test_profits_do_not_credit_losses(self):
        q=packet()
        q["events"].append(dict(q["events"][-1],id="6",at="2026-10-09T14:00:06+00:00",known_at="2026-10-09T14:00:06+00:00",price_ticks=100))
        last=review(q)["timeline"][-1]
        self.assertEqual(last["realized_net_usd_exact"],"6")
        self.assertEqual(last["realized_loss_without_profit_credits_usd_exact"],"12")
        self.assertEqual(last["conservative_exposure_usd_exact"],"12")
