import unittest
from fede_m1_path_discrimination403 import build,inspect

class PathTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=build()
    def test_two_inversions_vs_one(self):
        for s in ("NQ","MNQ"):
            a=self.r["results"][s]["17"]["gaps"]
            self.assertEqual([g["formation_bar"][11:16] for g in a if g["close_now"]],["09:26","09:31"])
            self.assertEqual([g["formation_bar"][11:16] for g in a if g["wick_now"]],["09:31"])
            b=self.r["results"][s]["20"]["gaps"]
            self.assertEqual([g["formation_bar"][11:16] for g in b if g["close_now"]],["09:36"])
    def test_consistency_is_not_unique_rule(self):
        r=self.r
        self.assertEqual(r["variants_per_case"],27)
        self.assertGreater(len(r["consistent_comparators"]),1)
        self.assertFalse(r["source_rule_certified"])
        self.assertIsNone(r["source_path_anchor"])
        for s in r["consistent_member_identities"].values():
            self.assertTrue(all(v[0][11:16]=="09:31" for v in s["17"].values()))
            self.assertTrue(all(v[0][11:16]=="09:36" for v in s["20"].values()))
    def test_whole_triplet_opening_excludes_aug17(self):
        k="opening_0930/triplet_start/close_active"
        self.assertEqual(self.r["results"]["MNQ"]["17"]["variants"][k]["member_count"],0)
        self.assertNotIn(k,self.r["consistent_comparators"])
    def test_missing_prefix(self):
        with self.assertRaises(ValueError):inspect([],17)
