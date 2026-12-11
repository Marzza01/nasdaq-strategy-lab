import unittest
from datetime import datetime,timedelta
from copy import deepcopy
from unittest.mock import patch
from fede_m1_offline_bracket import economics,_plan_and_replay,run,SPEC_SHA256
from fede_b2026_bracket_replay import Bar
from fede_2026_source_schedule import NY

CUT=datetime(2026,8,17,10,0,tzinfo=NY)
def path(opening=100,high=103,low=99,close=101):
    return [Bar(CUT+timedelta(minutes=i),opening,high,low,close) for i in range(60)]

class OfflineBracketTests(unittest.TestCase):
    def plan(self,**changes):
        args=dict(cut=CUT,side=1,close_ticks=400,stop_ticks=392,target_ticks=412,
            terms=economics("10000","0.5","1.50",1),bars=path())
        return _plan_and_replay(**dict(args,**changes))
    def test_exact_risk_and_conservative_replay(self):
        r=self.plan()
        self.assertEqual(r["status"],"offline_bracket_scenario")
        self.assertEqual(r["plan"]["contracts"],7)
        self.assertEqual(r["plan"]["planned_total_risk_usd_exact"],"91/2")
        self.assertEqual(r["opening_implied_risk_usd_exact"],"91/2")
        self.assertEqual(r["scenario"]["entry_price"],100.25)
        self.assertEqual(r["scenario"]["reason"],"target")
        self.assertEqual(r["scenario"]["net_usd"],24.5)
        self.assertFalse(r["trade_signal"])
        self.assertFalse(r["backtest_trade"])
        r=self.plan(bars=path(low=98))
        self.assertTrue(r["scenario"]["ambiguous_stop_target"])
        self.assertEqual(r["scenario"]["reason"],"stop")
        self.assertEqual(r["scenario"]["net_usd"],-45.5)
    def test_veto_before_future_path(self):
        with patch("fede_m1_offline_bracket.replay_bracket") as replay:
            r=self.plan(bars=path(opening=101,close=101)[:1])
            self.assertEqual(r["status"],"opening_risk_exceeds_budget")
            self.assertEqual(r["plan"]["contracts"],7)
            self.assertEqual(self.plan(bars=path(opening=103)[:1])["status"],"not_filled_invalid_bracket_at_open")
            replay.assert_not_called()
        with self.assertRaises(ValueError):self.plan(bars=path()[:-1])
        self.assertEqual(self.plan(terms=economics("100","0.5","1.50",1))["status"],"insufficient_risk_budget")
    def test_short_and_declared_cost_validation(self):
        r=self.plan(side=-1,stop_ticks=408,target_ticks=388,bars=path(high=101,low=97,close=99))
        self.assertEqual(r["scenario"]["reason"],"target")
        self.assertEqual(r["scenario"]["net_usd"],24.5)
        for terms in (("10000","0.8","1.50",1),("10000","0.5","1.001",1),("10000","0.5","1.50",True)):
            with self.assertRaises(ValueError):economics(*terms)
    def test_archived_exclusion_and_no_live(self):
        from test_fede_2026_m1_period_trigger_context import PeriodTriggerTests
        PeriodTriggerTests.setUpClass();x=PeriodTriggerTests
        args={k:v for k,v in x.at["09:33"].items() if k!="record_id"}
        kwargs=dict(**args,htf_history=x.history,bars=[],equity_usd="10000",risk_percent="0.5",
            commission_round_trip_usd="1.50",slippage_ticks_per_side=1)
        r=run(**kwargs)
        self.assertEqual(r["status"],"no_eligible_scenario")
        self.assertEqual(r["spec_sha256"],SPEC_SHA256)
        bad=deepcopy(kwargs);bad["output"]["payload"]["input_kind"]="external_unverified"
        with self.assertRaises(ValueError):run(**bad)

    def test_bound_bracket_integration_with_mocked_eligibility(self):
        # Deliberately override only eligibility to exercise the wiring with an
        # actual exposed archive prefix. This is NOT a V1 accepted market case.
        from test_fede_2026_m1_period_trigger_context import PeriodTriggerTests
        from fede_2026_model_review_contract import observer_m1_review
        from fede_m1_offline_policy import POLICY
        PeriodTriggerTests.setUpClass();x=PeriodTriggerTests
        args={k:v for k,v in x.at["09:33"].items() if k!="record_id"}
        rows=observer_m1_review(**args,htf_history=x.history)
        row=next(r for r in rows if r["record_id"]==x.at["09:33"]["record_id"])
        ladder=row["objective_ladders"][POLICY["trigger"]]
        level=next(l for l in ladder["levels"] if l["local_reference"] and l["any_threshold_unobserved"])
        cut=datetime.fromisoformat(row["decision_cut"]);p=args["prefix_rows"][-1]["close_ticks"]/4
        bars=[Bar(cut+timedelta(minutes=i),p,p,p,p) for i in range(87)]
        choice=dict(results=[dict(scenario_eligible=True,record_id=row["record_id"],cut=row["decision_cut"],final_level_id=level["level_id"])])
        with patch("fede_m1_offline_bracket.evaluate",return_value=choice):
            r=run(**args,htf_history=x.history,bars=bars,equity_usd="100000",risk_percent="0.5",
                commission_round_trip_usd="1.51",slippage_ticks_per_side=0)
        self.assertEqual(r["status"],"offline_bracket_scenario")
        self.assertEqual(r["record_id"],row["record_id"])
        self.assertEqual(r["target_level_id"],level["level_id"])
        self.assertEqual(r["scenario"]["reason"],"window_close")
        self.assertTrue(r["declared_risk_review"]["planned_risk_within_cap"])
        self.assertEqual(r["declared_risk_review"]["planned_total_risk_usd_exact"],r["plan"]["planned_total_risk_usd_exact"])
        self.assertFalse(r["declared_risk_review"]["execution_authorized"])
