import unittest
from copy import deepcopy
from fede_ifvg_context_review389 import build,read,PUBLIC,validate_cases,CASES
class Context389Tests(unittest.TestCase):
    def test_exact_review(self):
        r=build()
        self.assertEqual(r,read(PUBLIC))
        self.assertEqual(r["frame_count"],18)
        self.assertEqual(r["distinct_instrument_date_cases"],3)
        self.assertFalse(r["definitive_2026_rule_confirmed"])
    def test_reject_unsupported_rule(self):
        c=deepcopy(CASES);c[1]["certified_wick_exception"]=True
        with self.assertRaises(ValueError):validate_cases(c)
    def test_reject_missing_sample(self):
        c=deepcopy(CASES);c[0]["observation_groups"].pop()
        with self.assertRaises(ValueError):validate_cases(c)
