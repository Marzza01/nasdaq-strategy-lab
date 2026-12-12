import unittest
from copy import deepcopy
from fede_m1_offline_economic_inventory379 import inputs,inventory,FILES
class Inventory379Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.c,cls.a,cls.reports,cls.evidence=inputs()
    def test_complete_frozen_inventory(self):
        r=inventory(self.c,self.reports,self.evidence)
        self.assertEqual(r["summary"]["economic_cases"],35)
        self.assertEqual(r["summary"]["detailed_cases"],7)
        self.assertEqual(r["summary"]["compact_only_cases"],2)
        self.assertEqual(r["summary"]["unreviewed_cases"],26)
    def test_tamper_rejected(self):
        bad=deepcopy(self.evidence);bad[FILES[-1][1]]["records"][0]["modes"]["fixed"]["result_sha256"]="changed"
        with self.assertRaises(ValueError):inventory(self.c,self.reports,bad)
        bad=deepcopy(self.reports);name=next(iter(bad));bad[name]["tampered"]=True
        # Use a registered V2 report actually selected by the inventory.
        name=next(w["evidence"]["v2_5"]["report"] for w in self.c["windows"] if w["calendar_eligible"])
        bad[name]["tampered"]=True
        with self.assertRaises(ValueError):inventory(self.c,bad,self.evidence)
