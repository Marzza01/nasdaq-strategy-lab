import unittest,json
from copy import deepcopy
from fede_m1_offline_transition_recovery344 import ORIGINAL,reconcile
class Recovery344Tests(unittest.TestCase):
    def setUp(self):
        self.o=json.loads(ORIGINAL.read_text(encoding="utf-8"))
        self.r=dict(deepcopy(self.o),candidate_comparison={})
    def test_original_binding(self):
        x=reconcile(self.o,self.r)
        self.assertTrue(x["original_fields_exact"])
        self.assertEqual(x["additional_coverage_windows"],0)
    def test_reject_changed_journal_or_fields(self):
        b=deepcopy(self.r);b["journals"]["5"]["head"]="0"*64
        with self.assertRaises(ValueError):reconcile(self.o,b)
        b=deepcopy(self.r);b["windows"]["5"][0]["review_hashes"][0]["results"]["fixed"]="0"*64
        with self.assertRaises(ValueError):reconcile(self.o,b)
        with self.assertRaises(ValueError):reconcile(self.o,self.o)
        b=deepcopy(self.r);b["unexpected"]=True
        with self.assertRaises(ValueError):reconcile(self.o,b)
