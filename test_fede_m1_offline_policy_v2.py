import unittest
from copy import deepcopy
from unittest.mock import patch
from test_fede_m1_offline_policy import fixture
from fede_m1_offline_policy import _evaluate as v1
from fede_m1_offline_policy_v2 import _evaluate,evaluate,POLICY_SHA256,V1_SHA256

def case():
    r=fixture()
    p=r["expanded_opening_context"]["opening_sequence"]["pairs"][0]["triggers"]["first_strict_close"]
    p.update(weak_bar_order=True,all_completed_before_trigger_bar=False)
    v=r["expanded_opening_context"]["approach_path"]["scopes"]["1"]["variants"]["formation_bar"]
    v.update(formed_count=2,first_strict_close_now=1,without_strict_close=0)
    r["htf_context"]["variants"]["60m_w1_session18_within"]["state"]="higher_highs_lows"
    r["htf_context"]["variants"]["240m_w1_session18_within"]["state"]="higher_highs_lows"
    return r

class V2Tests(unittest.TestCase):
    def test_context_not_majority_and_completed_same_bar(self):
        r=case();x=_evaluate(r)
        self.assertFalse(v1(r)["scenario_eligible"])
        self.assertTrue(x["scenario_eligible"])
        self.assertTrue(x["same_bar_order_not_proven"])
        self.assertEqual(x["higher_tf_conflicts"],[60,240])
        self.assertNotEqual(POLICY_SHA256,V1_SHA256)
        self.assertFalse(x["trade_signal"])
        self.assertEqual(x["source_conditions"]["ifvg_invalidation"],"unresolved")
    def test_missing_pair_does_not_double_count_path(self):
        r=case();r["expanded_opening_context"]["opening_sequence"]["pairs"]=[]
        x=_evaluate(r)
        self.assertEqual(x["exclusions"],["opening_sequence_missing"])
        self.assertEqual(x["approach_status"],"not_evaluated")
    def test_remaining_gap_and_missing_context(self):
        r=case();r["expanded_opening_context"]["approach_path"]["scopes"]["1"]["variants"]["formation_bar"]["without_strict_close"]=1
        self.assertIn("opposing_approach_gap_unresolved",_evaluate(r)["exclusions"])
        r=case();r["htf_context"]["variants"]["240m_w1_session18_within"]["state"]="insufficient"
        self.assertIn("htf_context_insufficient",_evaluate(r)["exclusions"])
        r=case();r["htf_context"]["variants"]["15m_w1_session18_within"]["state"]="higher_highs_lows"
        self.assertIn("15m_direction_not_aligned",_evaluate(r)["exclusions"])
    def test_public_tie_and_external(self):
        a=case();b=deepcopy(a);b["record_id"]="aaa"
        with patch("fede_m1_offline_policy_v2.observer_m1_review",return_value=[a,b]):
            r=evaluate(output={"payload":{"input_kind":"synthetic_test"}},prefix_rows=[],htf_history=None)
        self.assertEqual([x["record_id"] for x in r["results"] if x["scenario_eligible"]],["aaa"])
        with self.assertRaises(ValueError):evaluate(output={"payload":{"input_kind":"external_unverified"}},prefix_rows=[],htf_history=None)
    def test_bound_exposed_case(self):
        from test_fede_2026_m1_period_trigger_context import PeriodTriggerTests
        PeriodTriggerTests.setUpClass();x=PeriodTriggerTests
        args={k:v for k,v in x.at["09:33"].items() if k!="record_id"}
        r=evaluate(**args,htf_history=x.history)
        self.assertEqual(len(r["results"]),2)
        self.assertTrue(all(not z["execution_authorized"] for z in r["results"]))
        self.assertEqual(sum(z["scenario_eligible"] for z in r["results"]),1)
        self.assertTrue(all(z["higher_tf_conflicts"]==[60,240] for z in r["results"]))
        self.assertEqual([z["exclusions"] for z in r["results"] if not z["scenario_eligible"]],[["opposing_approach_gap_unresolved"]])
        print("EXPOSED V2:",[(z["scenario_eligible"],z["exclusions"],z["higher_tf_conflicts"],z["approach_status"]) for z in r["results"]],flush=True)
        print("V2 HASH:",POLICY_SHA256,flush=True)
        bad=deepcopy(args);bad["output"]["payload_sha256"]="changed"
        with self.assertRaises(ValueError):evaluate(**bad,htf_history=x.history)
