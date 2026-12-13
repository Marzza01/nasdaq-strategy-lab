import unittest,json
from fede_august_closure471 import build,PUBLIC
from collections import Counter
class ClosureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=build()
    def test_report(self):self.assertEqual(self.r,json.loads(PUBLIC.read_text(encoding="utf-8")))
    def test_inventory(self):
        self.assertEqual(Counter(x["model"] for x in self.r["conditions"]),{"M1":7,"M2":9,"M3":7})
        self.assertEqual(len({x["id"] for x in self.r["conditions"]}),23)
        self.assertEqual(sum(self.r["matrix_counts"].values()),28)
    def test_fail_closed(self):
        self.assertTrue(all(not x["source_selector_certified"] and x["reviewer_case_state"] is None for x in self.r["conditions"]))
        self.assertFalse(self.r["holdout_certified"])
        self.assertFalse(self.r["execution_authorized"])
        self.assertEqual([x["id"] for x in self.r["shared_gates"] if x["status"]=="OPEN"],["G1","G2"])
