import unittest
import pandas as pd

from fede_b2026_manual_review_template import build_template, FIELDS


class ManualReviewTemplateTests(unittest.TestCase):
    def fixture(self):
        return pd.DataFrame({
            "event_id": ["a", "b"],
            "candidate_timestamp": ["2026-06-03T09:55:00-04:00", "2026-06-04T10:00:00-04:00"],
            "chart_path": ["a.svg", "b.svg"],
            "status": ["created", "created"],
            "bar_count": [36, 36],
            "manual_review_required": [True, True],
        })

    def test_template_preserves_chart_refs_timestamps_and_leaves_all_labels_blank(self):
        result = build_template(self.fixture())
        self.assertEqual(result.event_id.tolist(), ["a", "b"])
        self.assertTrue((result[FIELDS] == "").all().all())
        self.assertEqual(result.chart_path.tolist(), ["a.svg", "b.svg"])
        self.assertEqual(result.candidate_timestamp.tolist(), [
            "2026-06-03T09:55:00-04:00", "2026-06-04T10:00:00-04:00"
        ])

    def test_duplicate_event_ids_are_rejected(self):
        frame = self.fixture()
        frame.loc[1, "event_id"] = "a"
        with self.assertRaises(ValueError):
            build_template(frame)

    def test_missing_chart_reference_or_timestamp_is_rejected(self):
        with self.assertRaises(ValueError):
            build_template(pd.DataFrame({"event_id": ["a"]}))
        frame = self.fixture()
        frame.loc[0, "candidate_timestamp"] = ""
        with self.assertRaisesRegex(ValueError, "timestamp"):
            build_template(frame)


if __name__ == "__main__":
    unittest.main()
