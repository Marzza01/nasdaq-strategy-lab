import json,unittest
from copy import deepcopy
from fede_m1_offline_blocked_audit374 import FINAL,AUDIT,SPEC,plan,pair,POLICY_SHA256
class Blocked374Tests(unittest.TestCase):
    def test_frozen_plan(self):
        c=json.loads(FINAL.read_text(encoding="utf-8"));a=json.loads(AUDIT.read_text(encoding="utf-8"))
        p=plan(c,a)
        self.assertEqual([len(w["cuts"]) for w in p],[2,2,5,2,1,5])
        self.assertEqual([[w["day"],w["session"]] for w in p[:2]],SPEC["window_keys"])
        a["unpaired_budget_cuts"].append(a["unpaired_budget_cuts"][0])
        with self.assertRaises(ValueError):plan(c,a)
    def test_pair_identity_and_no_promotion(self):
        row=dict(record_id="x",cut="t",observer_payload_sha256="o",policy_sha256=POLICY_SHA256,scenario_eligible=False,
            exclusions=["htf_context_insufficient"],execution_authorized=False,trade_signal=False,backtest_trade=False,source_rule_confirmed=False,source_conditions={"x":"unresolved"})
        a=dict(policy_sha256=POLICY_SHA256,source_fidelity_certified=False,execution_authorized=False,trade_signal=False,backtest_trade=False,results=[row])
        b=deepcopy(a);b["results"][0].update(scenario_eligible=True,exclusions=[])
        self.assertEqual(pair("t","o",a,b)[0]["removed_exclusions"],["htf_context_insufficient"])
        for field,value in (("record_id","other"),("observer_payload_sha256","other"),("trade_signal",True),("cut","future")):
            bad=deepcopy(b);bad["results"][0][field]=value
            with self.assertRaises(ValueError):pair("t","o",a,bad)
