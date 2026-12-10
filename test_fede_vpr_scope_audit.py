import unittest,json
from fede_vpr_scope_audit import build,scan,EXTREMA,RECT,TOL,PUBLIC
class ScopeTests(unittest.TestCase):
    def test_bounded_inventory(self):
        r=scan(EXTREMA,RECT,TOL)
        self.assertEqual(r["visible_bars"],12)
        self.assertEqual(r["possible_full_rectangle_matches"],0)
        self.assertTrue(any(x["first"]=="09:45" and x["second"]=="09:51" for x in r["opposing_pairs"]))
        self.assertTrue(any(not x["guaranteed_positive_width"] for x in r["gaps"]))
    def test_exact_report(self):
        r=build();self.assertEqual(json.loads(json.dumps(r)),json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual(r["static_dependency_audit"]["historical_modules_reachable"],[])
        self.assertEqual(r["static_dependency_audit"]["named_vpr_bpr_fields"],[])
    def test_scope_guards(self):
        r=build();self.assertEqual(r["historical_source_status"],"BLOCKED_SOURCE")
        self.assertFalse(r["source_exclusion_certified"]);self.assertIsNone(r["historical_vpr_equivalence"])
        self.assertFalse(r["execution_authorized"])
        with self.assertRaises(ValueError):scan(EXTREMA,RECT,-1)
