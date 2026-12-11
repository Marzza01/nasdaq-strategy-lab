import unittest
from datetime import timedelta,datetime
from copy import deepcopy
from fede_m1_offline_bracket import run,V1_MODES,V2_MODES
from fede_b2026_bracket_replay import Bar
from fede_m1_offline_cohort_v2 import compare_window

class V2BindingTests(unittest.TestCase):
    def test_actual_exposed_eligibility_synthetic_path(self):
        from test_fede_2026_m1_period_trigger_context import PeriodTriggerTests
        PeriodTriggerTests.setUpClass();x=PeriodTriggerTests
        args={k:v for k,v in x.at["09:33"].items() if k!="record_id"}
        cut=datetime.fromisoformat(args["output"]["payload"]["cut"])
        p=args["prefix_rows"][-1]["close_ticks"]/4
        bars=[Bar(cut+timedelta(minutes=i),p,p,p,p) for i in range(87)]
        kwargs=dict(**args,htf_history=x.history,bars=bars,equity_usd="100000",
            risk_percent="0.5",commission_round_trip_usd="1.50",slippage_ticks_per_side=0)
        old=run(**kwargs);self.assertEqual(old["status"],"no_eligible_scenario")
        self.assertEqual(old,run(**kwargs,policy_version="v1"))
        results=[run(**kwargs,policy_version="v2",management=k) for k in V2_MODES]
        self.assertEqual({r["spec_sha256"] for r in results},set(V2_MODES.values()))
        self.assertTrue(all(r["status"]=="offline_bracket_scenario" for r in results))
        self.assertTrue(all(r["plan_sha256"]==results[0]["plan_sha256"] for r in results))
        self.assertTrue(all(not r["execution_authorized"] for r in results))
        self.assertTrue(all(r["declared_risk_review"]["planned_risk_within_cap"] for r in results))
        self.assertEqual(len(set(V1_MODES.values())|set(V2_MODES.values())),6)
        with self.assertRaises(ValueError):run(**kwargs,policy_version="v3")
    def test_comparison_rejects_changed_cut(self):
        a=dict(day="d",session="NY_AM",status="complete",bars=420,history_sha256="h",
            history_minutes=1,common={},review_hashes=[dict(cut="a")])
        compare_window(a,deepcopy(a))
        b=deepcopy(a);b["review_hashes"][0]["cut"]="b"
        with self.assertRaises(ValueError):compare_window(a,b)
