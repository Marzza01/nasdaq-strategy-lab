import json,unittest
from copy import deepcopy
from fede_m1_offline_chronological_batch343 import SPEC,PRIOR_REGISTRY,check_selection,INPUT_REPORTS,cumulative,ROOT
from fede_m1_offline_registered_batch import preflight,MANIFEST
class Chronological343Tests(unittest.TestCase):
    def test_next_selection(self):
        c=json.loads(PRIOR_REGISTRY.read_text(encoding="utf-8"))
        m=json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(check_selection(c,SPEC),SPEC["window_keys"])
        self.assertEqual(len(preflight(m,c,SPEC)),2)
        with self.assertRaises(ValueError):check_selection(c,dict(SPEC,window_keys=list(reversed(SPEC["window_keys"]))))
    def test_prior_audit_reproduces(self):
        a=cumulative([(n,json.loads((ROOT/f"reports/{stem}_section{n}_2026-12-11.json").read_text(encoding="utf-8"))) for n,stem,kind in INPUT_REPORTS if kind=="matched"])
        old=json.loads((ROOT/"reports/fede_m1_cumulative_transitions_section342_2026-12-11.json").read_text(encoding="utf-8"))
        self.assertEqual(a,old)
        self.assertEqual(a["matched_candidate_observations"],150)
