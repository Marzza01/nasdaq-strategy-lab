import json
import unittest
from fede_2026_m3_destination_visual_reconciliation import build,PUBLIC,local

class M3DestinationVisualTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.r=build()
    def test_manifest(self):
        self.assertEqual(self.r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual(self.r["sample_count"],18)
        self.assertTrue(self.r["native_3m_view_confirmed"])
        self.assertTrue(self.r["line_adjustment_on_3m_confirmed"])
    def test_calibration_and_candidate(self):
        x=self.r["symbols"]
        for sym in ("NQ","MNQ"):
            c=x[sym]["candidate"]
            self.assertTrue(c["minute_high_equals_lower_edge"])
            self.assertEqual(c["triplet_start_ny"],["09:42","09:45","09:48"])
            self.assertEqual(c["formed_ny"],"09:51")
            self.assertTrue(all(v is None for v in c["through_context_cut"].values()))
            self.assertEqual(c["after_context_cut"],{"first_overlap":"09:56","first_near_threshold":"09:56","first_far_threshold":None,"first_close_beyond_far":None})
        self.assertLess(x["MNQ"]["fit"]["max_error_pixels"],x["NQ"]["fit"]["max_error_pixels"])
        self.assertAlmostEqual(x["MNQ"]["candidate"]["adjusted_line_minus_lower_points"],.137,places=3)
        self.assertFalse(x["ES"]["candidate_exists"])
    def test_no_source_promotion(self):
        for k in ("source_destination_selected_at_decision","source_tp_selected_at_decision","source_trigger_selected_at_decision"):
            self.assertIsNone(self.r[k])
        for k in ("source_zone_identity_authenticated","native_30s_data_verified","source_mandatory_3m_destination_confirmed","source_2026_rule_confirmed","execution_authorized"):
            self.assertFalse(self.r[k])
        self.assertEqual((self.r["signals"],self.r["backtest_trades"]),(0,0))
        with self.assertRaisesRegex(ValueError,"125"):local([])
