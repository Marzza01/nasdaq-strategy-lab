import unittest,json
from fede_m1_offline_economic_batch380 import PRIOR,select,coverage,SPEC
class Economic380Tests(unittest.TestCase):
    def test_selection(self):
        p=json.loads(PRIOR.read_text(encoding="utf-8"));rows=select(p)
        self.assertEqual(sorted({(w["day"],w["session"]) for w in rows}),[tuple(k) for k in SPEC["window_keys"]])
        self.assertEqual(sum(sum(w["pending_detailed"].values()) for w in rows),6)
    def test_incomplete_rejected(self):
        p=json.loads(PRIOR.read_text(encoding="utf-8"))
        with self.assertRaises(ValueError):coverage(p,[],select(p))
