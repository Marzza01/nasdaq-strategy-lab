import json,unittest
from copy import deepcopy
from fede_m1_offline_htf_upgrade367 import SPEC,PRIOR_REGISTRY,check_selection,INPUT_REPORTS,audit_reports,ROOT,original_entries
from fede_m1_offline_registered_batch import preflight,MANIFEST
from fede_m1_offline_coverage_registry import upgrade_proof
class Upgrade367Tests(unittest.TestCase):
    def test_selection_and_scope(self):
        c=json.loads(PRIOR_REGISTRY.read_text(encoding="utf-8"))
        m=json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(check_selection(c,SPEC),SPEC["window_keys"])
        self.assertEqual(len(preflight(m,c,SPEC)),2)
        with self.assertRaises(ValueError):preflight(m,c,dict(SPEC,prior_evidence_scope="unstudied"))
        with self.assertRaises(ValueError):preflight(m,c,dict(SPEC,window_limit=1,window_keys=[["2026-11-25","NY_AM"]]))
    def test_prior_audit(self):
        self.assertEqual(audit_reports(INPUT_REPORTS),json.loads((ROOT/"reports/fede_m1_cumulative_transitions_section366_2026-12-11.json").read_text(encoding="utf-8")))
    def test_upgrade_proof_rejects_tampering_and_duplicates(self):
        c=json.loads(PRIOR_REGISTRY.read_text(encoding="utf-8"))
        entries=original_entries(c,SPEC["window_keys"])
        a=[w for _,_,_,rows in entries for w in rows]
        b=deepcopy(a)
        for w in b:
            w["history_sha256"]="expanded"
            w["history_minutes"]+=1
        r=dict(windows={"5":a,"10":b},matched_complete_windows=2)
        self.assertEqual(len(upgrade_proof(r,entries)),2)
        bad=deepcopy(r);bad["windows"]["5"][0]["review_hashes"][0]["results"]["fixed"]="tampered"
        with self.assertRaises(ValueError):upgrade_proof(bad,entries)
        with self.assertRaises(ValueError):upgrade_proof(r,entries+[("already","v2",10,b)])
