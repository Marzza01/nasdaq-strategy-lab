import json,unittest
from fede_2026_october_source_review409 import build,PUBLIC,TRACKS,midpoint_geometry
class OctoberSourceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=build()
    def test_report_reproduction(self):
        self.assertEqual(self.r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual(set(self.r["sources"]),set(TRACKS))
        self.assertEqual(len(self.r["findings"]),11)
    def test_version_boundaries(self):
        r=self.r;a=r["october_16"];b=r["october_28"]
        self.assertTrue(a["opposite_candle_close_explicit"])
        self.assertIsNone(a["exact_invalidation_price"])
        self.assertEqual((a["elapsed_minutes"],a["spoken_minutes"]),(45,40))
        self.assertTrue(b["midpoint_close_mentioned"])
        self.assertFalse(b["bearish_symmetry_confirmed"])
        self.assertFalse(b["universal_path_exception_confirmed"])
        self.assertTrue(r["august_model_unchanged"])
        self.assertFalse(r["execution_authorized"])
        self.assertFalse(r["october_profile_certified"])

    def test_midpoint_visual_not_far_edge(self):
        v=self.r["visual"]["october_28_visual"];g=v["derived_ticks"]
        self.assertEqual((g["zone_width_ticks"],g["visible_price_from_lower_ticks"],g["visible_price_to_upper_ticks"]),(68,51,17))
        self.assertTrue(g["strict_above_midpoint"]);self.assertFalse(g["strict_above_far_edge"])
        self.assertIsNone(v["source_actual_execution"])
        self.assertFalse(midpoint_geometry(lower_ticks=0,upper_ticks=5,visible_price_ticks=2)["strict_above_midpoint"])
        self.assertTrue(midpoint_geometry(lower_ticks=0,upper_ticks=5,visible_price_ticks=3)["strict_above_midpoint"])
        self.assertFalse(midpoint_geometry(lower_ticks=0,upper_ticks=6,visible_price_ticks=3)["strict_above_midpoint"])
        with self.assertRaises(ValueError):midpoint_geometry(lower_ticks=1,upper_ticks=1,visible_price_ticks=1)
