import unittest
from fede_m1_source_framework407 import build,load_verified,FIELDS
class FrameworkTests(unittest.TestCase):
    def test_reproduce_and_scope(self):
        r=build();self.assertEqual(r,load_verified())
        self.assertEqual(set(r["condition_roles"]),set(FIELDS))
        self.assertEqual(len(r["core_concepts"]),3)
        self.assertEqual(len(r["m1_context_sequence"]),2)
        self.assertFalse(r["timing"]["fixed_30minute_veto_confirmed"])
        self.assertTrue(all(v["case_state_inferred"] is None for v in r["condition_roles"].values()))
        self.assertFalse(r["execution_authorized"])
        self.assertFalse(r["source_model_certified"])
