import unittest

from fede_b2026_range_nesting_review import (
    TF_ORDER, SOURCE_SEMANTICS, build_nesting, build_external_internal_review,
)


class RangeNestingInventoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ranges, cls.summary = build_nesting()

    def test_primary_range_inventory_is_not_inflated(self):
        self.assertEqual(len(self.ranges), 137)
        self.assertEqual(self.summary["unique_primary_events"], 6)
        self.assertEqual(self.ranges.candidate_range_id.nunique(), 137)

    def test_containment_counts_by_timeframe_are_reproducible(self):
        expected = {
            "15m": (48, 32, 0),
            "1h": (47, 31, 28),
            "4h": (19, 11, 11),
            "1d": (22, 4, 7),
            "1w": (1, 0, 1),
        }
        for tf, counts in expected.items():
            item = self.summary["by_timeframe"][tf]
            self.assertEqual(
                (
                    item["candidate_ranges"],
                    item["contained_by_higher_tf_candidate"],
                    item["contains_lower_tf_candidates"],
                ),
                counts,
            )

    def test_higher_and_lower_timeframe_relations_never_reverse_order(self):
        for row in self.ranges.itertuples():
            rank = TF_ORDER[row.timeframe_label]
            higher = [x for x in str(row.higher_tf_containing_timeframes).split(";") if x]
            lower = [x for x in str(row.lower_tf_contained_timeframes).split(";") if x]
            self.assertTrue(all(TF_ORDER[x] > rank for x in higher))
            self.assertTrue(all(TF_ORDER[x] < rank for x in lower))

    def test_source_semantics_are_timeframed_not_flattened(self):
        self.assertIn("Daily swing high or swing low", SOURCE_SEMANTICS["day32_daily_external"])
        self.assertIn("three-candle Daily FVG", SOURCE_SEMANTICS["day32_daily_internal"])
        self.assertIn("4H low", SOURCE_SEMANTICS["day22_4h_example_external"])
        self.assertIn("timeframe-scoped", SOURCE_SEMANTICS["guard"])

    def test_external_internal_worksheet_is_event_specific_and_blank(self):
        review, summary = build_external_internal_review()
        self.assertEqual(len(review), 6)
        self.assertEqual(review.event_id.nunique(), 6)
        self.assertEqual(summary["manual_fields"], 7)
        self.assertEqual(summary["manual_fields_populated"], 0)
        self.assertTrue(summary["daily_fvg_inventory_available"])
        self.assertEqual(summary["daily_fvg_inventory_candidates"], 88)
        self.assertEqual(summary["daily_fvg_event_context_rows"], 242)
        self.assertFalse(summary["daily_fvg_history_complete"])
        self.assertEqual(summary["daily_fvg_sample_history_start"], "2026-05-26")
        self.assertEqual(summary["current_fvg_poi_timeframes_minutes"], [5, 15, 60, 240])
        june3=review.loc[review.trading_date.eq("2026-06-03")].iloc[0]
        self.assertEqual(june3.candidate_daily_fvg_count_mnq,0)
        self.assertEqual(june3.candidate_daily_fvg_count_es,1)
        self.assertEqual(june3.daily_fvg_sample_history_complete,False)
        self.assertTrue(review.candidate_daily_weekly_pivot_count.gt(0).all())
        self.assertTrue(review.manual_analysis_timeframe.eq("").all())
        self.assertTrue(review.manual_selected_external_swing_ref.eq("").all())
        self.assertTrue(review.manual_selected_internal_liquidity_ref.eq("").all())
        self.assertTrue(review.review_status.eq("pending").all())

    def test_no_external_internal_or_trade_decisions_are_generated(self):
        self.assertEqual(self.summary["source_external_internal_adjudications"], 0)
        self.assertEqual(self.summary["trade_signals"], 0)
        self.assertTrue(self.ranges.external_internal_adjudication.isna().all())
        self.assertTrue((~self.ranges.eligible_for_trade_signal).all())


if __name__ == "__main__":
    unittest.main()
