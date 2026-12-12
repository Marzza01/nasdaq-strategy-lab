import json,unittest
from copy import deepcopy
from fede_m1_offline_blocked_audit376 import FINAL,AUDIT,FIRST,PRIOR,SPEC,plan,select_final,close,verify_windows
class Blocked376Tests(unittest.TestCase):
    def inputs(self):
        c=json.loads(FINAL.read_text(encoding="utf-8"));a=json.loads(AUDIT.read_text(encoding="utf-8"))
        return plan(c,a),json.loads(FIRST.read_text(encoding="utf-8")),json.loads(PRIOR.read_text(encoding="utf-8")),c,a
    def test_final_selection(self):
        items,f,p,c,a=self.inputs()
        chosen=select_final(items,f,p,c,a)
        self.assertEqual([[w["day"],w["session"]] for w in chosen],SPEC["window_keys"])
        self.assertEqual(sum(len(w["cuts"]) for w in chosen),6)
        with self.assertRaises(ValueError):close(items,f["windows"]+p["windows"])
    def test_reject_tamper(self):
        items,f,p,c,a=self.inputs()
        bad=deepcopy(p);bad["prior_report_sha256"]="changed"
        with self.assertRaises(ValueError):select_final(items,f,bad,c,a)
        bad=deepcopy(f["windows"]);bad[0]["records"][0]["diagnostic_execution"]=True
        with self.assertRaises(ValueError):verify_windows(items[:2],bad)
        bad=deepcopy(f["windows"]);bad[0]["records"][0]["candidates"][0]["before_sha256"]="changed"
        with self.assertRaises(ValueError):verify_windows(items[:2],bad)
