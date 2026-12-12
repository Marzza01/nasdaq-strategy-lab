import unittest,json
from copy import deepcopy
from fede_m1_offline_registered_batch import preflight,SPEC,MANIFEST
from fede_m1_offline_coverage_registry import PUBLIC
class RegisteredBatchTests(unittest.TestCase):
    def test_next_and_duplicate(self):
        m=json.loads(MANIFEST.read_text(encoding="utf-8"));c=json.loads(PUBLIC.read_text(encoding="utf-8"))
        selected=preflight(m,c,SPEC)
        self.assertEqual([(w["day"],w["session"]) for _,w in selected],[("2026-10-15","NY_AM"),("2026-10-15","ASIA_PM")])
        bad=deepcopy(c)
        for w in bad["windows"]:
            if (w["day"],w["session"])==("2026-10-15","NY_AM"):w["evidence"]={"v2_5":{}}
        with self.assertRaises(ValueError):preflight(m,bad,SPEC)
        with self.assertRaises(ValueError):preflight(m,c,dict(SPEC,budget_mode="one_daily"))
