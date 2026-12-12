import unittest
from copy import deepcopy
from fede_m1_visual_zone_match402 import build,match,CASES

class VisualTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=build()
    def test_aug20(self):
        f=self.r["cases"]["aug20_ifvg"]["feeds"]
        for sym in ("NQ","MNQ"):
            z=f[sym];a=z["top_matches"][0]
            self.assertEqual(a["formation_bar"][11:16],"09:36")
            self.assertEqual(a["first_strict_close_available_at"][11:16],"09:41")
            self.assertEqual(a["first_wick_available_at"],a["first_strict_close_available_at"])
            self.assertIsNone(a["source_selected"])
        self.assertLess(f["MNQ"]["fit"]["normalized_rmse"],f["ES"]["fit"]["normalized_rmse"])
    def test_no_source_promotion(self):
        for k in ("source_gap_identity_certified","source_poi_identity_certified","source_entry_time_certified","execution_authorized"):
            self.assertFalse(self.r[k])
        for c in self.r["cases"].values():
            for f in c["feeds"].values():
                self.assertFalse(f["raw_prices_published"])
    def test_reject_missing_prefix(self):
        with self.assertRaises(ValueError):match([],CASES["aug20_ifvg"])
