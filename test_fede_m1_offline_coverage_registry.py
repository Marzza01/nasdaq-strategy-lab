import unittest
from copy import deepcopy
from fede_m1_offline_coverage_registry import register
from fede_m1_offline_bracket import V2_MODES
META=dict(day="2026-10-14",session="NY_AM",start="2026-10-14T13:30:00+00:00")
def replay():
    return dict(day=META["day"],session=META["session"],status="complete",common={"candidates":2},
        review_hashes=[{"cut":"t"}],counts={k:{"offline_bracket_scenario":1} for k in V2_MODES},
        fills={k:[dict(cut="t",net_usd=-1.5)] for k in V2_MODES})
class CoverageTests(unittest.TestCase):
    def test_deduplication_across_configurations(self):
        a=replay()
        d=dict(day=a["day"],session=a["session"],status="complete",counts={"all_candidates":2})
        r=register([META],[("a","v2",5,[a]),("b","v2",10,[a]),("d","diagnostic",5,[d])])
        self.assertEqual(r["candidate_observations"],2)
        self.assertEqual(r["v2_matched_complete_windows"],1)
        self.assertEqual(r["configurations"]["v2_5_fixed"]["net_usd"],-1.5)
        self.assertEqual(r["configurations"]["v2_10_fixed"]["positions"],1)
    def test_reject_duplicate_and_conflicting_coverage(self):
        a=replay();entry=("a","v2",5,[a])
        with self.assertRaises(ValueError):register([META],[entry,entry])
        b=deepcopy(a);b["common"]["candidates"]=3
        with self.assertRaises(ValueError):register([META],[entry,("b","v2",10,[b])])
        b=deepcopy(a);b["fills"]["fixed"].append(dict(cut="t",net_usd=2))
        with self.assertRaises(ValueError):register([META],[("b","v2",10,[b])])
