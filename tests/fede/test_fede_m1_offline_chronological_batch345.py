import json,unittest
from fede_m1_offline_chronological_batch345 import SPEC,PRIOR_REGISTRY,check_selection,INPUT_REPORTS,audit_reports,RECOVERY_AUDIT
from fede_m1_offline_registered_batch import preflight,MANIFEST
class Chronological345Tests(unittest.TestCase):
    def test_next_selection(self):
        c=json.loads(PRIOR_REGISTRY.read_text(encoding="utf-8"))
        m=json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(check_selection(c,SPEC),SPEC["window_keys"])
        self.assertEqual(len(preflight(m,c,SPEC)),2)
        with self.assertRaises(ValueError):check_selection(c,dict(SPEC,window_keys=list(reversed(SPEC["window_keys"]))))
    def test_recovery_reused_exactly(self):
        self.assertEqual(audit_reports(INPUT_REPORTS),json.loads(RECOVERY_AUDIT.read_text(encoding="utf-8")))
        with self.assertRaises(ValueError):audit_reports(tuple(x for x in INPUT_REPORTS if x[0]!=326))
