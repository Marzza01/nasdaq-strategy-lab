import unittest,json
from fede_october_30s_visual415 import build,PUBLIC,calibration,inspect
class VisualTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=build()
    def test_reproduce(self):
        self.assertEqual(self.r,json.loads(PUBLIC.read_text(encoding="utf-8")))
    def test_candidate_clocks(self):
        r=self.r["comparison"];g=r["local_30s_candidate"]
        self.assertEqual(g["first_midpoint_close_available"],"10:12:30")
        self.assertEqual(g["first_far_close_available"],"10:13:00")
        self.assertEqual(g["edge_offsets_ticks"],[-27,17])
        self.assertGreater(g["max_edge_error_px"],12)
        self.assertEqual(r["bearish_gap_count"],23)
        self.assertEqual(r["matching_both_edges"],{"3":0,"6":0,"12":0})
        self.assertIsNone(r["source_30s_confirmation_selected"])
    def test_scope(self):
        r=self.r
        self.assertFalse(r["native_15s_available"]);self.assertFalse(r["execution_authorized"])
        self.assertIsNone(r["source_exact_stop_amendments"])
        self.assertLess(max(r["comparison"]["visual_calibration"]["projected_15s_zone_edge_errors_px"]),6)
        self.assertLess(r["comparison"]["visual_calibration"]["max_close_error_px"],8)
        with self.assertRaises(ValueError):inspect([])
