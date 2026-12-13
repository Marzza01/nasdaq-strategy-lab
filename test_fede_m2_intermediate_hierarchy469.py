import unittest,json
from copy import deepcopy
from fede_m2_intermediate_hierarchy469 import build,compare,PUBLIC
from fede_m2_sequence416 import case
class IntermediateTests(unittest.TestCase):
    def test_report_and_roles(self):
        r=build();self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        for s,d in (("NQ",364),("MNQ",365)):
            x=r["cases"][s]
            self.assertEqual(x["intermediate_distance_ticks"],149)
            self.assertEqual(x["final_distance_ticks"],d)
            self.assertTrue(x["intermediate_is_nearest_nonfinal"])
            self.assertTrue(x["alternatives"]["min_tf_1_width_2"]["matches_declared_intermediate"])
            self.assertFalse(x["alternatives"]["min_tf_5_width_2"]["matches_declared_intermediate"])
            self.assertLess(x["intermediate_first_post_cut_threshold"],x["final_first_post_cut_threshold"])
            self.assertFalse(x["break_even_authorized"])
    def test_extension_guard(self):
        q=case("NQ");b=deepcopy(case("NQ",170)["bars"]);b[0]["volume"]=123456
        with self.assertRaisesRegex(ValueError,"Extended prefix mismatch"):compare(**q,extended=b)
    def test_no_future_levels(self):
        q=case("MNQ");r=compare(**q,extended=q["bars"])
        self.assertTrue(all(x["first_post_cut_threshold_at"] is None for x in r["levels"]))
        self.assertIsNone(r["actual_amendment"])
