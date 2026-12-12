import json,unittest
from fede_m1_offline_chronological_batch356 import SPEC,PRIOR_REGISTRY,check_selection,INPUT_REPORTS,audit_reports,ROOT
from fede_m1_offline_registered_batch import preflight,MANIFEST
class Chronological356Tests(unittest.TestCase):
    def test_next_selection(self):
        c=json.loads(PRIOR_REGISTRY.read_text(encoding="utf-8"))
        m=json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(check_selection(c,SPEC),SPEC["window_keys"])
        self.assertEqual(len(preflight(m,c,SPEC)),2)
        with self.assertRaises(ValueError):check_selection(c,dict(SPEC,window_keys=list(reversed(SPEC["window_keys"]))))
    def test_prior_audit_reproduces(self):
        old=json.loads((ROOT/"reports/fede_m1_cumulative_transitions_section355_2026-12-11.json").read_text(encoding="utf-8"))
        self.assertEqual(audit_reports(INPUT_REPORTS),old)
        self.assertEqual(old["matched_candidate_observations"],315)
