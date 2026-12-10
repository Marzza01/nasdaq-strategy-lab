import json,unittest
from fede_vpr_pixel_geometry import build,diagnostic,MEASUREMENTS,TOLERANCE,PUBLIC
class PixelGeometryTests(unittest.TestCase):
    def test_report(self):
        r=build();self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual(r["diagnostic"]["corner_variants"],64)
        self.assertEqual(r["diagnostic"]["detector_agreement_count"],64)
    def test_narrow_rectangle_not_full_overlap(self):
        r=diagnostic(MEASUREMENTS,TOLERANCE)
        self.assertEqual(r["intersection_width_range_px"],[116,140])
        self.assertEqual(r["narrow_width_range_px"],[40,64])
        self.assertEqual(r["narrow_lower_edge_above_intersection_range_px"],[64,88])
        self.assertTrue(r["body_inversion_robust"])
    def test_no_source_promotion(self):
        r=build();self.assertIsNone(r["source_vpr_equivalence"]);self.assertFalse(r["source_detector_authorized"])
        self.assertFalse(r["interpretation"]["actual_ohlc_recovered"])
        self.assertIsNone(r["interpretation"]["source_selected_pair"])
        self.assertFalse(r["execution_authorized"])
    def test_invalid_tolerance(self):
        with self.assertRaises(ValueError):diagnostic(MEASUREMENTS,-1)
