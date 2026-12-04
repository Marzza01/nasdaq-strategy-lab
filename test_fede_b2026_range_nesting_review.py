import unittest

from fede_b2026_range_nesting_review import TF_ORDER, build_nesting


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

    def test_no_external_internal_or_trade_decisions_are_generated(self):
        self.assertEqual(self.summary["source_external_internal_adjudications"], 0)
        self.assertEqual(self.summary["trade_signals"], 0)
        self.assertTrue(self.ranges.external_internal_adjudication.isna().all())
        self.assertTrue((~self.ranges.eligible_for_trade_signal).all())


if __name__ == "__main__":
    unittest.main()
