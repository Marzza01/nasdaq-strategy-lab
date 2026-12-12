import unittest,json
from copy import deepcopy
from fede_m1_offline_economic_batch382 import PRIOR,PREVIOUS,inputs,advance,select,coverage,SPEC
class Economic382Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        _,_,cls.reports,_=inputs()
        cls.p=json.loads(PRIOR.read_text(encoding="utf-8"))
        cls.prev=json.loads(PREVIOUS.read_text(encoding="utf-8"))
    def test_selection(self):
        p=advance(self.p,self.prev,self.reports);rows=select(p)
        self.assertEqual(sorted({(w["day"],w["session"]) for w in rows}),[tuple(k) for k in SPEC["window_keys"]])
        self.assertEqual(sum(sum(w["pending_detailed"].values()) for w in rows),4)
        self.assertEqual(p["summary"]["detailed_cases"],17)
        with self.assertRaises(ValueError):coverage(p,[],rows)
    def test_prior_tamper(self):
        bad=deepcopy(self.prev);bad["records"].pop()
        with self.assertRaises(ValueError):advance(self.p,bad,self.reports)
