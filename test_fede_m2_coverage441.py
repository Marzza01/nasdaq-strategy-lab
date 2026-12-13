import unittest
from fede_m2_coverage441 import enumerate_cut,documentary,PROFILES
from fede_shared_session437 import m2_candidate,ts
from fede_m2_sequence416 import case,review
class CoverageTests(unittest.TestCase):
    def test_original_example(self):
        q=case("MNQ");self.assertTrue(documentary()["earlier_manipulation_optional"])
        counts,found=enumerate_cut(q["bars"],q["cut"])
        self.assertEqual(found[PROFILES[0]],m2_candidate(q["bars"],ts(q["cut"])))
        self.assertGreater(counts[PROFILES[0]]["strict_close_gaps"],0)
        self.assertIsNotNone(review(**q)["chronology"]["close"])
        for name in PROFILES:
            if found[name] is not None:self.assertFalse(review(**found[name])["execution_authorized"])
    def test_earlier_prefix(self):
        q=case("MNQ",166);counts,found=enumerate_cut(q["bars"],q["cut"])
        self.assertEqual(found[PROFILES[0]],m2_candidate(q["bars"],ts(q["cut"])))
        for k in PROFILES:
            self.assertLessEqual(counts[k]["ordered_target_combinations"],counts[k]["directional_expansion_combinations"])
