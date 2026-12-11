import unittest
from copy import deepcopy
from unittest.mock import patch
from fede_m1_offline_policy import _evaluate,evaluate,POLICY_SHA256
from fede_2026_bound_context_review import digest

def fixture():
    cut="2026-08-17T13:33:00+00:00"
    trigger="first_strict_close_observed_at"
    pair=dict(reference_index=1,pivot_width=1,poi_timeframe_minutes=15,
        penetration_bar="2026-08-17T13:30:00+00:00",
        triggers={"first_strict_close":{"all_completed_before_trigger_bar":True}})
    path=dict(candidate_included=True,formed_count=1,first_strict_close_now=1)
    refs=[dict(scope="observer_prefix",first_directional_threshold_at=None)]
    ladder=dict(side=-1,cut=cut,levels=[dict(level_id="far",distance_ticks=20,references=refs),
        dict(level_id="near",distance_ticks=10,references=refs)])
    return dict(record_id="fixture",observer_payload_sha256="fixture",decision_cut=cut,
        ifvg_chronology={trigger:cut},objective_ladders={trigger:ladder},
        expanded_opening_context=dict(opening_sequence=dict(pairs=[pair]),
            approach_path=dict(reference_links=[dict(reference_index=1,pivot_width=1,anchors=dict(penetration_start="1"))],
                scopes={"1":{"variants":{"formation_bar":path}}})),
        htf_context=dict(variants={f"{tf}m_w1_session18_within":{"state":s} for tf,s in
            ((15,"lower_highs_lows"),(60,"lower_highs_lows"),(240,"mixed_or_equal"))}),
        source_conditions={"ifvg_invalidation":"unresolved"})

class OfflinePolicyTests(unittest.TestCase):
    def test_selection_and_source_separation(self):
        r=_evaluate(fixture())
        self.assertTrue(r["scenario_eligible"])
        self.assertEqual(r["final_level_id"],"near")
        self.assertEqual(r["policy_sha256"],POLICY_SHA256)
        self.assertFalse(r["trade_signal"])
        self.assertFalse(r["execution_authorized"])
        self.assertEqual(r["source_conditions"]["ifvg_invalidation"],"unresolved")
    def test_gate_exclusions(self):
        r=fixture();r["expanded_opening_context"]["approach_path"]["scopes"]["1"]["variants"]["formation_bar"]["formed_count"]=2
        self.assertIn("unique_approach_fvg_not_established",_evaluate(r)["exclusions"])
        r=fixture();r["htf_context"]["variants"]["240m_w1_session18_within"]["state"]="insufficient"
        self.assertIn("htf_majority_not_established",_evaluate(r)["exclusions"])
        r=fixture();r["ifvg_chronology"]["first_strict_close_observed_at"]=None
        self.assertIn("no_current_strict_close",_evaluate(r)["exclusions"])
        r=fixture();r["objective_ladders"]["first_strict_close_observed_at"]["levels"]=[]
        self.assertIn("unreached_local_target_missing",_evaluate(r)["exclusions"])
        r=fixture();r.pop("expanded_opening_context")
        self.assertIn("bound_opening_context_missing",_evaluate(r)["exclusions"])
        r=fixture();r["decision_cut"]="2026-08-17T14:00:00+00:00"
        self.assertIn("outside_hypothesis_opening_window",_evaluate(r)["exclusions"])
    def test_public_rejects_external_and_ties(self):
        with self.assertRaisesRegex(ValueError,"Historical"):
            evaluate(output={"payload":{"input_kind":"external_unverified"}},prefix_rows=[],htf_history=None)
        a=fixture();b=deepcopy(a);b["record_id"]="aaa"
        with patch("fede_m1_offline_policy.observer_m1_review",return_value=[a,b]):
            r=evaluate(output={"payload":{"input_kind":"synthetic_test"}},prefix_rows=[],htf_history=None)
        self.assertEqual([x["record_id"] for x in r["results"] if x["scenario_eligible"]],["aaa"])
        self.assertFalse(r["backtest_trade"])
    def test_archived_bound_case(self):
        from test_fede_2026_m1_period_trigger_context import PeriodTriggerTests
        PeriodTriggerTests.setUpClass()
        x=PeriodTriggerTests
        args={k:v for k,v in x.at["09:33"].items() if k!="record_id"}
        r=evaluate(**args,htf_history=x.history)
        self.assertEqual(len(r["results"]),2)
        self.assertEqual(r["policy_sha256"],POLICY_SHA256)
        self.assertTrue(all(not z["execution_authorized"] for z in r["results"]))
        # Exposed calibration example: retain the exclusion; do not tune it away.
        self.assertEqual(sum(z["scenario_eligible"] for z in r["results"]),0)
        self.assertTrue(all("htf_majority_not_established" in z["exclusions"] for z in r["results"]))
        self.assertEqual(sum("unique_approach_fvg_not_established" in z["exclusions"] for z in r["results"]),1)
        print("EXPOSED CASE POLICY:",[(z["scenario_eligible"],z["htf_states"],z["exclusions"]) for z in r["results"]],flush=True)
        print("POLICY SHA256:",POLICY_SHA256,flush=True)
        bad=deepcopy(args);bad["output"]["payload_sha256"]="changed"
        with self.assertRaises(ValueError):evaluate(**bad,htf_history=x.history)
