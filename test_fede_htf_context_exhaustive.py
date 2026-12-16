"""Exhaustive contract checks for the manual HTF context gate, not source validation."""
from collections import Counter
from itertools import product
import unittest

from fede_2026_htf_alignment import evaluate_2026_htf_trend_alignment


class ExhaustiveHtfContextTests(unittest.TestCase):
    def test_all_scenario_direction_combinations(self):
        labels = ("bullish", "bearish", "neutral", "unclear", "unavailable")
        counts = Counter()
        for model, trends in product(("M1", "M2", "M3"), product(labels, repeat=3)):
            with self.subTest(model=model, trends=trends):
                result = evaluate_2026_htf_trend_alignment(model, *trends)
                directional = set(trends) <= {"bullish", "bearish"}
                consensus = trends[0] if directional and len(set(trends)) == 1 else None
                alignment = ("aligned" if consensus else "mixed" if directional
                             else "insufficient_or_non_directional")
                context = consensus if model != "M3" else None
                self.assertEqual(result["htf_alignment"], alignment)
                self.assertEqual(result["htf_consensus_direction"], consensus)
                self.assertEqual(result["candidate_direction_for_m1_m2_context_only"], context)
                self.assertEqual(result["status"], "trend_aligned" if context else "manual_review_required")
                self.assertEqual(result["source_reviewed_trend_annotations"], dict(zip(("1H", "4H", "15m"), trends)))
                self.assertTrue(result["manual_review_required"])
                self.assertFalse(result["daily_bias_pdh_pdl_formula_applied"])
                self.assertFalse(result["trade_signal"])
                counts[model, alignment] += 1
        for model in ("M1", "M2", "M3"):
            self.assertEqual([counts[model, key] for key in ("aligned", "mixed", "insufficient_or_non_directional")], [2, 6, 117])

    def test_malformed_labels_rejected_consistently(self):
        for bad in (None, True, 1, [], {}, set(), "", "M4"):
            with self.subTest(scenario=repr(bad)):
                with self.assertRaisesRegex(ValueError, "scenario"):
                    evaluate_2026_htf_trend_alignment(bad, "bullish", "bullish", "bullish")
        for index, field in enumerate(("1H", "4H", "15m")):
            for bad in (None, True, 1, [], {}, set(), "", "up"):
                with self.subTest(field=field, bad=repr(bad)):
                    trends = ["bullish"] * 3
                    trends[index] = bad
                    with self.assertRaisesRegex(ValueError, field + " direction"):
                        evaluate_2026_htf_trend_alignment("M1", *trends)


if __name__ == "__main__":
    unittest.main()
