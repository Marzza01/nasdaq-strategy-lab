import unittest
from fede_m1_target_path_source_review391 import build,read,PUBLIC,evaluate,CUTS
class TargetPath391Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=build()
    def test_exact_report(self):
        self.assertEqual(self.r,read(PUBLIC))
        self.assertEqual(len(self.r["local_target_contrasts"]),8)
    def test_target_not_nearest(self):
        for x in self.r["local_target_contrasts"]:
            self.assertFalse(x["illustrated_equals_nearest"])
            self.assertEqual(x["nearer_unreached_levels"],5 if x["cut"]==CUTS[0].isoformat() else 3)
            self.assertIsNone(x["source_selected_final"])
    def test_distinct_scope_and_missing_prefix(self):
        self.assertTrue(all(x["distance_ladder_equal"] and x["session18_intersecting_zones"]>x["short_prefix_intersecting_zones"] for x in self.r["scope_comparisons"]))
        self.assertTrue(self.r["approach_and_target_path_are_distinct"])
        with self.assertRaises(ValueError):evaluate([],symbol="MNQ",scope="0730",cut=CUTS[0],prior={})
