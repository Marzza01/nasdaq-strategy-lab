import json,unittest
from copy import deepcopy
from fede_m1_offline_gap_batch333 import SPEC,MANIFEST,PRIOR_REGISTRY,check_gap_selection,select
class GapBatchTests(unittest.TestCase):
    def test_frozen_earliest_gaps(self):
        c=json.loads(PRIOR_REGISTRY.read_text(encoding="utf-8"))
        self.assertEqual(check_gap_selection(c,SPEC),SPEC["window_keys"])
        bad=deepcopy(c)
        for w in bad["windows"]:
            if [w["day"],w["session"]]==SPEC["window_keys"][0]:w["evidence"]={"v2_5":{"status":"complete"}}
        with self.assertRaises(ValueError):check_gap_selection(bad,SPEC)
    def test_explicit_selection_validated(self):
        rows=json.loads(MANIFEST.read_text(encoding="utf-8"))["rows"]
        chosen=[r for _,r in select(rows,spec=SPEC)]
        self.assertEqual([[r["day"],r["session"]] for r in chosen],SPEC["window_keys"])
        self.assertEqual(chosen,[r for _,r in select(list(reversed(rows)),spec=SPEC)])
        for keys in (list(reversed(SPEC["window_keys"])),[SPEC["window_keys"][0]]*2,[SPEC["window_keys"][0],["2099-01-01","NY_AM"]]):
            with self.assertRaises(ValueError):select(rows,spec=dict(SPEC,window_keys=keys))
