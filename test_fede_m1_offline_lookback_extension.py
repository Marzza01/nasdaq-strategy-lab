import json,unittest
from fede_m1_offline_lookback_extension import SPEC,MANIFEST,select
from fede_m1_offline_lookback_compare import compare_decisions

def row(exclusions,eligible=False,status="no_eligible_scenario"):
    c=dict(record_id="r",exclusions=exclusions,scenario_eligible=eligible,htf_states=["mixed_or_equal"]*3)
    return dict(cut="t",observer_payload_sha256="a",results={"fixed":dict(status=status,eligibility=dict(results=[c]))})
class ExtensionTests(unittest.TestCase):
    def test_selection(self):
        rows=json.loads(MANIFEST.read_text(encoding="utf-8"))["rows"]
        self.assertEqual([(r["day"],r["session"]) for _,r in select(rows,spec=SPEC)],
            [("2026-10-09","NY_AM"),("2026-10-12","ASIA_PM")])
    def test_candidate_transitions(self):
        a=row(["htf_context_insufficient"]);b=row(["15m_direction_not_aligned"])
        r=compare_decisions([a],[b],{"t"})
        self.assertEqual(r["transitions"],{"excluded_to_excluded":1})
        self.assertEqual(r["removed_exclusions"],{"htf_context_insufficient":1})
        self.assertEqual(r["added_exclusions"],{"15m_direction_not_aligned":1})
        b["results"]["fixed"]={"status":"budget_consumed"}
        self.assertEqual(len(compare_decisions([a],[b],{"t"})["unpaired_budget_cuts"]),1)
        b["observer_payload_sha256"]="b"
        with self.assertRaises(ValueError):compare_decisions([a],[b],{"t"})
