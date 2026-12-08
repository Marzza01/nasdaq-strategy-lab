import unittest

from fede_b2026_cross_timeframe_poi_overlap import build_audit, render_markdown


class FedeB2026CrossTimeframePoiOverlapTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = build_audit()
        cls.events = {e["trading_date"]: e for e in cls.data["events"]}

    def test_full_coverage_of_six_events_and_eleven_variants(self):
        s = self.data["summary"]
        self.assertEqual(s["variant_count"], 11)
        self.assertEqual(s["unique_event_count"], 6)
        self.assertEqual(s["multi_variant_event_count"], 3)
        self.assertEqual(s["single_variant_event_count"], 3)

    def test_july_31_5m_and_1m_zones_are_disjoint(self):
        e = self.events["2026-07-31"]
        p = e["pairwise_geometry"][0]
        self.assertEqual(p["relation"], "disjoint")
        self.assertAlmostEqual(p["gap_points"], 18.5)
        self.assertFalse(e["common_intersection"]["has_positive_width"])

    def test_august_7_5m_is_contained_in_15m_and_1m_is_separate(self):
        e = self.events["2026-08-07"]
        by_pair = {(p["timeframe_a_minutes"], p["timeframe_b_minutes"]): p for p in e["pairwise_geometry"]}
        self.assertEqual(by_pair[(5, 15)]["relation"], "a_contained_in_b")
        self.assertAlmostEqual(by_pair[(5, 15)]["overlap_points"], 52.5)
        self.assertEqual(by_pair[(1, 5)]["relation"], "disjoint")
        self.assertEqual(by_pair[(1, 15)]["relation"], "disjoint")
        self.assertEqual(e["earliest_ifvg_timeframes_minutes"], [5, 15])
        self.assertEqual(e["earliest_ifvg_tie_count"], 2)

    def test_september_25_has_three_way_common_intersection(self):
        e = self.events["2026-09-25"]
        self.assertTrue(e["common_intersection"]["has_positive_width"])
        self.assertAlmostEqual(e["common_intersection"]["lower"], 30813.0)
        self.assertAlmostEqual(e["common_intersection"]["upper"], 30820.25)
        self.assertAlmostEqual(e["common_intersection"]["width"], 7.25)
        self.assertEqual(e["earliest_ifvg_timeframes_minutes"], [1])
        self.assertEqual(e["earliest_ifvg_available_at_et"], "2026-09-25T09:31:00-04:00")
        by_pair = {(p["timeframe_a_minutes"], p["timeframe_b_minutes"]): p for p in e["pairwise_geometry"]}
        self.assertEqual(by_pair[(1, 5)]["relation"], "a_contained_in_b")
        self.assertEqual(by_pair[(1, 15)]["relation"], "partial_overlap")

    def test_single_variant_events_are_not_misrepresented_as_multiframe(self):
        for date in ("2026-06-03", "2026-10-07", "2026-10-14"):
            e = self.events[date]
            self.assertEqual(e["variant_count"], 1)
            self.assertEqual(e["pairwise_geometry"], [])
            self.assertIsNone(e["common_intersection"])

    def test_report_preserves_source_and_trading_boundaries(self):
        report = render_markdown(self.data)
        self.assertIn("no POI validados", report)
        self.assertIn("no define un maximo universal", report)
        self.assertIn("ninguno de los 35 campos de decision por evento", report)
        self.assertEqual(self.data["summary"]["source_video_matched_events"], 0)
        self.assertEqual(self.data["summary"]["manual_decisions_filled"], 0)
        self.assertEqual(self.data["summary"]["signals_created"], 0)
        self.assertEqual(self.data["summary"]["backtest_trades_created"], 0)
        self.assertFalse(self.data["summary"]["live_execution_enabled"])


if __name__ == "__main__":
    unittest.main()
