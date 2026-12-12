import unittest,json
from fede_ifvg_htf_visual_boundary408 import build,visual_relation,PUBLIC
class VisualBoundaryTests(unittest.TestCase):
    def test_reproduction_and_version_boundary(self):
        r=build()
        self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual(len(r["frame_sha256"]),9)
        c=r["conclusion"]
        self.assertTrue(c["historical_htf_wick_crossing_visually_supported"])
        self.assertIsNone(c["source_entry_accepted_by_wick"])
        self.assertFalse(c["definitive_2026_ifvg_rule_confirmed"])
        self.assertFalse(c["historical_universal_wick_exception_confirmed"])
    def test_uncertain_boundary_not_promoted(self):
        a=visual_relation(edge_y=450,wick_y=458,body_bottom_y=398,uncertainty_px=4)
        self.assertFalse(a["wick_beyond"])
        self.assertIsNone(a["source_entry_trigger"])
        with self.assertRaises(ValueError):visual_relation(edge_y=450,wick_y=450,body_bottom_y=451,uncertainty_px=2)
