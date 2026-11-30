import csv
import tempfile
import unittest
from pathlib import Path

from openpyxl import load_workbook

from fede_b2026_review_schema import CHOICES, FIELDS
from fede_liquidity_cycle_priority_workbook import build_workbook, export_workbook


class PriorityWorkbookTests(unittest.TestCase):
    def _fixture(self, root: Path):
        queue = root / "reports" / "fede_liquidity_cycle_review_queue"
        charts = queue / "charts"
        charts.mkdir(parents=True)
        (charts / "a.svg").write_text("<svg/>", encoding="utf-8")
        (charts / "b.svg").write_text("<svg/>", encoding="utf-8")
        template = queue / "template.csv"
        triage = queue / "triage.csv"
        headers = [
            "event_id", "trading_date", "window", "priority_bucket",
            "candidate_rank_in_window", "candidate_timestamp", "queue_event_id",
            "chart_path", "sweep_level_name", "sweep_level_price",
            "sweep_direction", "candidate_timeframe_minutes", "timeframe_variant_count",
            "candidate_target_name_proxy", "candidate_target_price_proxy",
            "candidate_target_distance_points_proxy", "minutes_sweep_to_ifvg_inversion",
            "minutes_ifvg_created_before_sweep", "fvg_path_count_geometry",
            "fvg_path_count_untouched_proxy", *FIELDS,
        ]
        rows = [
            {
                "event_id": "2026-11-02|ny_am_0930_1100|LQ-a",
                "trading_date": "2026-11-02", "window": "ny_am_0930_1100",
                "priority_bucket": "first_candidate", "candidate_rank_in_window": "1",
                "candidate_timestamp": "2026-11-02T09:40:00-05:00",
                "queue_event_id": "LQ-a", "chart_path": "reports/fede_liquidity_cycle_review_queue/charts/a.svg",
                "sweep_level_name": "prev_day_high", "sweep_level_price": "100",
                "sweep_direction": "bearish", "candidate_timeframe_minutes": "1",
                "timeframe_variant_count": "2", "candidate_target_name_proxy": "prev_day_low",
                "candidate_target_price_proxy": "90", "candidate_target_distance_points_proxy": "10",
                "minutes_sweep_to_ifvg_inversion": "5", "minutes_ifvg_created_before_sweep": "0",
                "fvg_path_count_geometry": "3", "fvg_path_count_untouched_proxy": "1",
                **{field: "" for field in FIELDS},
            },
            {
                "event_id": "2026-11-03|asia_0800_0930|LQ-b",
                "trading_date": "2026-11-03", "window": "asia_0800_0930",
                "priority_bucket": "first_candidate_tie", "candidate_rank_in_window": "1",
                "candidate_timestamp": "2026-11-03T08:10:00-05:00",
                "queue_event_id": "LQ-b", "chart_path": "reports/fede_liquidity_cycle_review_queue/charts/b.svg",
                "sweep_level_name": "prev_day_low", "sweep_level_price": "80",
                "sweep_direction": "bullish", "candidate_timeframe_minutes": "5",
                "timeframe_variant_count": "1", "candidate_target_name_proxy": "prev_day_high",
                "candidate_target_price_proxy": "90", "candidate_target_distance_points_proxy": "10",
                "minutes_sweep_to_ifvg_inversion": "7", "minutes_ifvg_created_before_sweep": "2",
                "fvg_path_count_geometry": "1", "fvg_path_count_untouched_proxy": "1",
                **{field: "" for field in FIELDS},
            },
            {
                "event_id": "2026-11-03|asia_0800_0930|LQ-later",
                "trading_date": "2026-11-03", "window": "asia_0800_0930",
                "priority_bucket": "later_candidate", "candidate_rank_in_window": "2",
                "candidate_timestamp": "2026-11-03T08:20:00-05:00",
                "queue_event_id": "LQ-later", "chart_path": "reports/fede_liquidity_cycle_review_queue/charts/b.svg",
                "sweep_level_name": "prev_day_low", "sweep_level_price": "80",
                "sweep_direction": "bullish", "candidate_timeframe_minutes": "1",
                "timeframe_variant_count": "1", "candidate_target_name_proxy": "prev_day_high",
                "candidate_target_price_proxy": "90", "candidate_target_distance_points_proxy": "10",
                "minutes_sweep_to_ifvg_inversion": "7", "minutes_ifvg_created_before_sweep": "2",
                "fvg_path_count_geometry": "1", "fvg_path_count_untouched_proxy": "1",
                **{field: "" for field in FIELDS},
            },
        ]
        with template.open("w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=headers)
            writer.writeheader()
            writer.writerows(rows)
        triage_headers = [
            "event_id", "review_tier", "single_total_fvg_timeframes",
            "single_untouched_fvg_timeframes", "single_not_fully_filled_fvg_timeframes",
        ]
        with triage.open("w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=triage_headers)
            writer.writeheader()
            for row in rows[:2]:
                writer.writerow({
                    "event_id": row["queue_event_id"], "review_tier": "01_test",
                    "single_total_fvg_timeframes": "5",
                    "single_untouched_fvg_timeframes": "1,5",
                    "single_not_fully_filled_fvg_timeframes": "",
                })
        return template, triage, queue / "workbook.xlsx", queue / "submitted.csv"

    def test_build_selects_first_and_tied_candidates_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            template, triage, output, _ = self._fixture(root)
            result = build_workbook(template, triage, output, root, 2, 2, 1)
            wb = load_workbook(output)
            ws = wb["Prioridad 122"]
            self.assertEqual(ws.max_row, 3)
            self.assertEqual(result["selected_candidates"], 2)
            self.assertEqual(result["date_window_groups"], 2)
            self.assertEqual(result["exact_time_tie_groups"], 1)
            self.assertEqual(result["manual_fields_all_blank"], True)
            self.assertGreater(len(ws.data_validations.dataValidation), 0)
            self.assertTrue(ws["X2"].hyperlink.target.endswith("a.svg"))

    def test_export_keeps_all_template_columns_and_only_annotated_rows(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            template, triage, output, exported = self._fixture(root)
            build_workbook(template, triage, output, root, 2, 2, 1)
            wb = load_workbook(output)
            ws = wb["Prioridad 122"]
            headers = [c.value for c in ws[1]]
            status_col = headers.index("review_status") + 1
            notes_col = headers.index("reviewer_notes") + 1
            ws.cell(2, status_col).value = "adjudicated_invalid"
            ws.cell(2, headers.index("opportunity_model") + 1).value = "no_trade"
            ws.cell(2, notes_col).value = "Evidencia visual documentada."
            ws.cell(2, headers.index("no_trade_reason") + 1).value = "No cumple contexto."
            ws.cell(2, headers.index("source_video_timestamp") + 1).value = "2026 video 08:10"
            ws.cell(2, headers.index("reviewer_confidence") + 1).value = "high"
            wb.save(output)
            result = export_workbook(output, template, exported)
            rows, exported_headers = self._read(exported)
            self.assertEqual(result["rows_exported_with_annotations"], 1)
            self.assertEqual(len(rows), 1)
            self.assertIn("single_clear_fvg_on_path", exported_headers)
            self.assertEqual(rows[0]["review_status"], "adjudicated_invalid")
            self.assertEqual(rows[0]["candidate_timestamp"], "2026-11-02T09:40:00-05:00")

    def test_export_rejects_modified_immutable_timestamp(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            template, triage, output, exported = self._fixture(root)
            build_workbook(template, triage, output, root, 2, 2, 1)
            wb = load_workbook(output)
            ws = wb["Prioridad 122"]
            headers = [c.value for c in ws[1]]
            ws.cell(2, headers.index("candidate_timestamp") + 1).value = "2026-11-02T09:41:00-05:00"
            wb.save(output)
            with self.assertRaises(ValueError):
                export_workbook(output, template, exported)

    def _read(self, path):
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            return list(csv.DictReader(handle)), next(csv.reader([path.read_text(encoding="utf-8-sig").splitlines()[0]]))


if __name__ == "__main__":
    unittest.main()
