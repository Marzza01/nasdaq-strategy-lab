import unittest,json
from fede_m1_second_target468 import build,PUBLIC
class SecondTargetTests(unittest.TestCase):
    def test_report(self):
        r=build();self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        for s,d in (("NQ",313),("MNQ",316)):
            x=r["results"][s]
            self.assertEqual(x["closest_pivot"]["distance_ticks"],d)
            self.assertEqual(x["tolerance_matches"]["3"],[])
            self.assertEqual(x["tolerance_matches"]["12"],[d])
            self.assertFalse(x["source_target_certified"])
            self.assertIsNone(x["source_target_id"])
