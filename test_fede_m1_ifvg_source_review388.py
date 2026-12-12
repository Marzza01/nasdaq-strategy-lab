import unittest
from copy import deepcopy
from fede_m1_ifvg_source_review388 import build,compare,read,PACKET,PUBLIC
class IFVG388Tests(unittest.TestCase):
    def test_reproduced_report(self):
        r=build()
        self.assertEqual(r,read(PUBLIC))
        self.assertEqual((r["new_frame_count"],r["reopened_frame_count"]),(4,4))
        self.assertFalse(r["source_rule_confirmed"])
    def test_anchor_does_not_resolve_threshold(self):
        r=compare(read(PACKET)["cases"]["M1"]["comparator_rows"])
        self.assertEqual([x["anchor_matches_wick"] for x in r],[False,True])
        self.assertTrue(all(x["anchor_matches_close"] for x in r))
        self.assertTrue(all(x["source_acceptance_time"] is None for x in r))
    def test_reject_promoted_source_and_wrong_clock(self):
        rows=deepcopy(read(PACKET)["cases"]["M1"]["comparator_rows"])
        rows[0]["source_acceptance_time"]="2026-08-17T09:33:00-04:00"
        with self.assertRaises(ValueError):compare(rows)
        with self.assertRaises(ValueError):compare(read(PACKET)["cases"]["M1"]["comparator_rows"],"2026-08-17T09:32:00-04:00")
