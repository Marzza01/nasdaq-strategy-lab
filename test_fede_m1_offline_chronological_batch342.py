import json,unittest
from copy import deepcopy
from fede_m1_offline_chronological_batch342 import SPEC,PRIOR_REGISTRY,check_selection,cumulative,ROOT
from fede_m1_offline_registered_batch import preflight,MANIFEST
class Chronological342Tests(unittest.TestCase):
    def test_selection(self):
        c=json.loads(PRIOR_REGISTRY.read_text(encoding="utf-8"))
        m=json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(check_selection(c,SPEC),SPEC["window_keys"])
        self.assertEqual(len(preflight(m,c,SPEC)),2)
        with self.assertRaises(ValueError):check_selection(c,dict(SPEC,window_keys=list(reversed(SPEC["window_keys"]))))
    def test_transition_reconciliation(self):
        r=json.loads((ROOT/"reports/fede_m1_offline_lookback_section327_2026-12-11.json").read_text(encoding="utf-8"))
        a=cumulative([(327,r)])
        self.assertEqual(a["matched_candidate_observations"],12)
        self.assertEqual(a["removed_exclusions"],{"htf_context_insufficient":6})
        self.assertEqual(len(a["unpaired_budget_cuts"]),5)
        with self.assertRaises(ValueError):cumulative([(327,r),(327,r)])
        b=deepcopy(r);b["candidate_comparison"]["matched_candidates"]+=1
        with self.assertRaises(ValueError):cumulative([(327,b)])
        b=deepcopy(r);b.pop("candidate_comparison")
        self.assertEqual(cumulative([(327,b)])["windows_with_candidate_transitions"],0)
