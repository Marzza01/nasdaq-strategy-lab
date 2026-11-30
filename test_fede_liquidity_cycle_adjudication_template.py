import csv
import tempfile
import unittest
from pathlib import Path

from fede_b2026_review_schema import FIELDS
from fede_liquidity_cycle_adjudication_template import build_template


class AdjudicationTemplateTests(unittest.TestCase):
    def _fixture(self, root: Path):
        queue_dir = root / "reports" / "fede_liquidity_cycle_review_queue"
        chart_dir = queue_dir / "charts"
        chart_dir.mkdir(parents=True)
        (chart_dir / "a.svg").write_text("<svg/>", encoding="utf-8")
        source = queue_dir / "source.csv"
        triage = queue_dir / "triage.csv"
        headers = [
            "event_id", "trading_date", "window", "priority_bucket",
            "candidate_rank_in_window", "ifvg_available_at", "chart_path",
            *FIELDS,
        ]
        rows = [{
            "event_id": "LQ-a",
            "trading_date": "2026-11-02",
            "window": "ny_am_0930_1100",
            "priority_bucket": "first_candidate",
            "candidate_rank_in_window": "1",
            "ifvg_available_at": "2026-11-02T09:40:00-05:00",
            "chart_path": "charts/a.svg",
            **{field: "" for field in FIELDS},
        }]
        with source.open("w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=headers)
            writer.writeheader()
            writer.writerows(rows)
        triage_headers = [
            "event_id", "review_tier", "review_tier_rank",
            "has_any_single_zone_proxy", "single_total_fvg_timeframes",
            "single_untouched_fvg_timeframes", "single_not_fully_filled_fvg_timeframes",
        ]
        with triage.open("w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=triage_headers)
            writer.writeheader()
            writer.writerow({
                "event_id": "LQ-a", "review_tier": "01_first",
                "review_tier_rank": "1", "has_any_single_zone_proxy": "True",
                "single_total_fvg_timeframes": "5",
                "single_untouched_fvg_timeframes": "1,5",
                "single_not_fully_filled_fvg_timeframes": "",
            })
        return source, triage, queue_dir / "output.csv"

    def test_template_creates_composite_chronological_event_id(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source, triage, output = self._fixture(root)
            summary = build_template(source, triage, output, root, expected_count=1)
            with output.open("r", encoding="utf-8-sig", newline="") as handle:
                row = next(csv.DictReader(handle))
            self.assertEqual(row["event_id"], "2026-11-02|ny_am_0930_1100|LQ-a")
            self.assertEqual(row["queue_event_id"], "LQ-a")
            self.assertEqual(row["candidate_timestamp"], "2026-11-02T09:40:00-05:00")
            self.assertEqual(row["chart_path"], "reports/fede_liquidity_cycle_review_queue/charts/a.svg")
            self.assertEqual(row["review_tier"], "01_first")
            self.assertTrue(all(not row[field] for field in FIELDS))
            self.assertTrue(summary["manual_fields_all_blank"])

    def test_missing_chart_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source, triage, output = self._fixture(root)
            with source.open("r", encoding="utf-8-sig", newline="") as handle:
                rows = list(csv.DictReader(handle))
                headers = list(rows[0])
            rows[0]["chart_path"] = "charts/missing.svg"
            with source.open("w", encoding="utf-8-sig", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=headers)
                writer.writeheader()
                writer.writerows(rows)
            with self.assertRaises(FileNotFoundError):
                build_template(source, triage, output, root, expected_count=1)

    def test_timezone_naive_candidate_timestamp_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source, triage, output = self._fixture(root)
            with source.open("r", encoding="utf-8-sig", newline="") as handle:
                rows = list(csv.DictReader(handle))
                headers = list(rows[0])
            rows[0]["ifvg_available_at"] = "2026-11-02T09:40:00"
            with source.open("w", encoding="utf-8-sig", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=headers)
                writer.writeheader()
                writer.writerows(rows)
            with self.assertRaises(ValueError):
                build_template(source, triage, output, root, expected_count=1)


if __name__ == "__main__":
    unittest.main()
