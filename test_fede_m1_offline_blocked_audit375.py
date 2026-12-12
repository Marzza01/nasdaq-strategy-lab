import json,unittest
from copy import deepcopy
from fede_m1_offline_blocked_audit375 import FINAL,AUDIT,PRIOR,SPEC,plan,select_next
class Blocked375Tests(unittest.TestCase):
    def test_next_selection(self):
        c=json.loads(FINAL.read_text(encoding="utf-8"));a=json.loads(AUDIT.read_text(encoding="utf-8"))
        p=json.loads(PRIOR.read_text(encoding="utf-8"));items=plan(c,a)
        selected=select_next(items,p,c,a)
        self.assertEqual([[w["day"],w["session"]] for w in selected],SPEC["window_keys"])
        self.assertEqual(sum(len(w["cuts"]) for w in selected),7)
    def test_reject_prior_tamper(self):
        c=json.loads(FINAL.read_text(encoding="utf-8"));a=json.loads(AUDIT.read_text(encoding="utf-8"))
        p=json.loads(PRIOR.read_text(encoding="utf-8"));items=plan(c,a)
        for field in ("coverage_sha256","audit_sha256","spec_sha256"):
            bad=deepcopy(p);bad[field]="changed"
            with self.assertRaises(ValueError):select_next(items,bad,c,a)
        bad=deepcopy(p);bad["windows"][0]["records"].pop()
        with self.assertRaises(ValueError):select_next(items,bad,c,a)
