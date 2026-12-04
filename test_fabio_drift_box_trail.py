import unittest

from fabio_drift_box_trail import evaluate_nq_drift_box_trail


DECISION = "2026-12-04T11:00:00-05:00"


def box(box_id, minute, low, high, **extra):
    return {
        "box_id": box_id,
        "available_at": f"2026-12-04T10:{minute:02d}:00-05:00",
        "low": low,
        "high": high,
        **extra,
    }


class FabioNQDriftBoxTrailTests(unittest.TestCase):
    def evaluate(self, boxes):
        return evaluate_nq_drift_box_trail(
            entry_price=21000.0,
            initial_stop=20990.0,
            boxes=boxes,
            decision_at=DECISION,
        )

    def test_no_box_keeps_initial_stop(self):
        result = self.evaluate([])
        self.assertEqual(result["current_stop_after_review"], 20990.0)
        self.assertEqual(result["processed_boxes"], 0)

    def test_first_box_does_not_invent_a_stop_change(self):
        result = self.evaluate([box("B1", 10, 20995.0, 21010.0)])
        self.assertEqual(result["current_stop_after_review"], 20990.0)
        self.assertFalse(result["stop_changes"][0]["stop_changed"])

    def test_second_box_moves_stop_to_entry(self):
        result = self.evaluate([
            box("B1", 10, 20995.0, 21010.0),
            box("B2", 20, 21005.0, 21020.0),
        ])
        self.assertEqual(result["current_stop_after_review"], 21000.0)
        self.assertTrue(result["stop_at_or_beyond_entry"])
        self.assertEqual(
            result["stop_changes"][1]["rule"],
            "second_box_moves_stop_to_entry_risk_to_zero",
        )

    def test_later_box_trails_below_immediately_prior_box(self):
        result = self.evaluate([
            box("B1", 10, 20995.0, 21010.0),
            box("B2", 20, 21005.0, 21020.0),
            box("B3", 30, 21010.0, 21030.0,
                trail_reference_box_id="B2", trail_stop_below_prior_box=21002.5),
        ])
        self.assertEqual(result["current_stop_after_review"], 21002.5)
        self.assertEqual(result["stop_changes"][2]["reference_box_id"], "B2")

    def test_each_later_box_references_the_immediately_previous_box(self):
        result = self.evaluate([
            box("B1", 10, 20995.0, 21010.0),
            box("B2", 20, 21005.0, 21020.0),
            box("B3", 30, 21010.0, 21030.0,
                trail_reference_box_id="B2", trail_stop_below_prior_box=21002.5),
            box("B4", 40, 21020.0, 21040.0,
                trail_reference_box_id="B3", trail_stop_below_prior_box=21005.0),
        ])
        self.assertEqual(result["current_stop_after_review"], 21005.0)
        self.assertEqual(result["stop_changes"][3]["reference_box_id"], "B3")

    def test_missing_manual_trail_geometry_stops_review_without_guessing(self):
        result = self.evaluate([
            box("B1", 10, 20995.0, 21010.0),
            box("B2", 20, 21005.0, 21020.0),
            box("B3", 30, 21010.0, 21030.0),
        ])
        self.assertEqual(result["status"], "manual_trail_level_required")
        self.assertEqual(result["current_stop_after_review"], 21000.0)
        self.assertEqual(result["processed_boxes"], 2)

    def test_trail_must_reference_immediately_previous_box(self):
        with self.assertRaisesRegex(ValueError, "must be B2"):
            self.evaluate([
                box("B1", 10, 20995.0, 21010.0),
                box("B2", 20, 21005.0, 21020.0),
                box("B3", 30, 21010.0, 21030.0,
                    trail_reference_box_id="B1", trail_stop_below_prior_box=21000.0),
            ])

    def test_trail_must_be_strictly_below_prior_box_low(self):
        with self.assertRaisesRegex(ValueError, "strictly below"):
            self.evaluate([
                box("B1", 10, 20995.0, 21010.0),
                box("B2", 20, 21005.0, 21020.0),
                box("B3", 30, 21010.0, 21030.0,
                    trail_reference_box_id="B2", trail_stop_below_prior_box=21005.0),
            ])

    def test_trail_that_does_not_tighten_stop_requires_manual_review(self):
        result = self.evaluate([
            box("B1", 10, 20995.0, 21010.0),
            box("B2", 20, 21005.0, 21020.0),
            box("B3", 30, 21010.0, 21030.0,
                trail_reference_box_id="B2", trail_stop_below_prior_box=20995.0),
        ])
        self.assertEqual(result["status"], "manual_review_required")
        self.assertEqual(result["current_stop_after_review"], 21000.0)

    def test_future_box_is_rejected_as_lookahead(self):
        with self.assertRaisesRegex(ValueError, "not available"):
            self.evaluate([{
                "box_id": "B1", "available_at": "2026-12-04T11:01:00-05:00",
                "low": 20995.0, "high": 21010.0,
            }])

    def test_naive_timestamp_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "timezone-aware"):
            self.evaluate([{
                "box_id": "B1", "available_at": "2026-12-04T10:10:00",
                "low": 20995.0, "high": 21010.0,
            }])

    def test_box_order_must_be_strictly_causal(self):
        with self.assertRaisesRegex(ValueError, "strictly increasing"):
            self.evaluate([
                box("B1", 10, 20995.0, 21010.0),
                box("B2", 10, 21005.0, 21020.0),
            ])

    def test_tick_alignment_is_required(self):
        with self.assertRaisesRegex(ValueError, "tick_size"):
            self.evaluate([box("B1", 10, 20995.1, 21010.0)])

    def test_no_partials_and_no_orders_are_explicit(self):
        result = self.evaluate([])
        self.assertEqual(
            result["partial_profit_policy"],
            "no_partials_in_source_described_NQ_drift_model",
        )
        self.assertFalse(result["trade_signal"])
        self.assertFalse(result["order_authorized"])
        self.assertFalse(result["box_geometry_source_verified"])
        self.assertFalse(result["trail_buffer_source_verified"])


if __name__ == "__main__":
    unittest.main()
