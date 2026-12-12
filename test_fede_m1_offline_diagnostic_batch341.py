import json,unittest
from copy import deepcopy
from fede_m1_offline_diagnostic_batch341 import SPEC,PRIOR_REGISTRY,check_selection,reconcile_diagnostic,DIAG
from fede_m1_offline_registered_batch import preflight,MANIFEST
class Diagnostic341Tests(unittest.TestCase):
    def test_selection(self):
        c=json.loads(PRIOR_REGISTRY.read_text(encoding="utf-8"))
        m=json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.assertEqual(check_selection(c,SPEC),SPEC["window_keys"])
        self.assertEqual(c["diagnostic_only_windows"],1)
        self.assertEqual(len(preflight(m,c,SPEC)),1)
        with self.assertRaises(ValueError):check_selection(c,dict(SPEC,window_keys=[["2026-09-29","NY_AM"]]))
    def test_reconciliation_rejects_mismatch(self):
        d=json.loads(DIAG.read_text(encoding="utf-8"))
        w=next(w for w in d["windows"] if w["day"]=="2026-09-29" and w["session"]=="ASIA_PM")
        rows=w["records"]
        r=dict(manifest_sha256=d["manifest_sha256"],baseline_sha256=d["baseline_sha256"],
            windows={"5":[dict(day=w["day"],session=w["session"],status="complete",bars=w["bars"],
                history_sha256=w["history_sha256"],common=dict(candidates=w["counts"]["all_candidates"],candidate_cuts=w["counts"]["all_candidate_cuts"]),
                review_hashes=[dict(cut=c) for c in sorted({x["cut"] for x in rows})])]},
            candidate_comparison=dict(records=[dict(cut=x["cut"],record_id=x["record_id"],before_eligible=x["results"]["v2"]["eligible"],before_result_sha256=x["results"]["v2"]["sha256"],before_exclusions=x["results"]["v2"]["exclusions"]) for x in rows],unpaired_budget_cuts=[]))
        self.assertEqual(reconcile_diagnostic(r,d)[0]["strict_candidate_eligibility_matched"],len(rows))
        bad=deepcopy(r);bad["windows"]["5"][0]["common"]["candidates"]+=1
        with self.assertRaises(ValueError):reconcile_diagnostic(bad,d)
        bad=deepcopy(r);bad["candidate_comparison"]["records"][0]["before_eligible"]=not rows[0]["results"]["v2"]["eligible"]
        with self.assertRaises(ValueError):reconcile_diagnostic(bad,d)
        bad=deepcopy(r);bad["candidate_comparison"]["records"][0]["before_result_sha256"]="0"*64
        with self.assertRaises(ValueError):reconcile_diagnostic(bad,d)
