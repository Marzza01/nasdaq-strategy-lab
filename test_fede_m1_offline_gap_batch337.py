import json,unittest
from copy import deepcopy
from fede_m1_offline_gap_batch337 import SPEC,PRIOR_REGISTRY,check_gap_selection,matched_summary
from fede_m1_offline_registered_batch import preflight,MANIFEST
class Gap337Tests(unittest.TestCase):
    def setUp(self):
        self.c=json.loads(PRIOR_REGISTRY.read_text(encoding="utf-8"))
        self.m=json.loads(MANIFEST.read_text(encoding="utf-8"))
    def test_final_gap(self):
        self.assertEqual(len(self.c["unstudied_earlier_windows"]),1)
        self.assertEqual(check_gap_selection(self.c,SPEC),SPEC["window_keys"])
        self.assertEqual(len(preflight(self.m,self.c,SPEC)),1)
    def test_diagnostic_upgrade_only(self):
        d=[w for w in self.c["windows"] if set(w["evidence"])=={"diagnostic_5"}]
        self.assertEqual(len(d),7)
        s=dict(SPEC,window_limit=1,window_keys=[[d[0]["day"],d[0]["session"]]],prior_evidence_scope="diagnostic_only")
        self.assertEqual(len(preflight(self.m,self.c,s)),1)
        with self.assertRaises(ValueError):preflight(self.m,self.c,dict(s,prior_evidence_scope="unstudied"))
        bad=deepcopy(self.c)
        for w in bad["windows"]:
            if [w["day"],w["session"]]==s["window_keys"][0]:w["evidence"]["v2_5"]={"status":"complete"}
        with self.assertRaises(ValueError):preflight(self.m,bad,s)
        with self.assertRaises(ValueError):preflight(self.m,self.c,dict(SPEC,prior_evidence_scope="diagnostic_only"))
    def test_prior_summary(self):
        r=matched_summary(self.c)
        self.assertEqual(r["matched_windows"],18)
        self.assertEqual(r["modes"]["fixed"]["shared_positions"],4)
