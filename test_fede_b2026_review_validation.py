import unittest
from pathlib import Path
import tempfile

from fede_b2026_review_validation import validate_rows


class FedeB2026ReviewValidationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / "a.svg").write_text("<svg/>", encoding="utf-8")
        (self.root / "b.svg").write_text("<svg/>", encoding="utf-8")
        self.template = [
            {"event_id": "a", "chart_path": "a.svg"},
            {"event_id": "b", "chart_path": "b.svg"},
        ]
        self.rows = [
            {"event_id": "a", "chart_path": "a.svg", "review_status": "pending"},
            {"event_id": "b", "chart_path": "b.svg", "review_status": "pending"},
        ]

    def tearDown(self):
        self.temp.cleanup()

    def test_blank_template_is_incomplete_and_backtest_blocked(self):
        result = validate_rows(self.rows, self.template, self.root)
        self.assertEqual(result["status"], "incomplete")
        self.assertEqual(result["pending_or_unresolved"], 2)
        self.assertEqual(result["backtest_gate"], "blocked")

    def test_valid_and_invalid_adjudications_pass_review_gate(self):
        self.rows[0].update({
            "review_status": "adjudicated_valid",
            "source_video_timestamp": "00:12:30",
            "reviewer_confidence": "high",
            "reviewer_notes": "Evidencia visible y fuente primaria contrastada.",
            "opportunity_model": "manipulation",
            "entry_trigger": "Cierre de cuerpo por encima del IFVG",
            "stop_reference": "Extremo del sweep",
            "take_profit_rule": "Siguiente liquidez externa confirmada",
        })
        self.rows[1].update({
            "review_status": "adjudicated_invalid",
            "source_video_timestamp": "00:18:10",
            "reviewer_confidence": "medium",
            "reviewer_notes": "No se confirma la secuencia del setup.",
        })
        result = validate_rows(self.rows, self.template, self.root)
        self.assertEqual(result["status"], "complete")
        self.assertEqual(result["adjudicated"], 2)
        self.assertEqual(result["backtest_gate"], "pass")

    def test_valid_setup_requires_source_and_executable_definition(self):
        self.rows[0]["review_status"] = "adjudicated_valid"
        result = validate_rows(self.rows, self.template, self.root)
        self.assertEqual(result["status"], "invalid")
        self.assertTrue(any("entry_trigger is required" in error for error in result["errors"]))
        self.assertTrue(any("source_video_timestamp is required" in error for error in result["errors"]))

    def test_no_trade_requires_reason(self):
        self.rows[0].update({
            "review_status": "adjudicated_invalid",
            "source_video_timestamp": "00:10:00",
            "reviewer_confidence": "high",
            "reviewer_notes": "No había setup.",
            "opportunity_model": "no_trade",
        })
        result = validate_rows(self.rows, self.template, self.root)
        self.assertTrue(any("no_trade_reason is required" in error for error in result["errors"]))

    def test_invalid_enum_value_is_rejected(self):
        self.rows[0]["daily_bias"] = "maybe_up"
        result = validate_rows(self.rows, self.template, self.root)
        self.assertTrue(any("invalid daily_bias" in error for error in result["errors"]))

    def test_duplicate_and_missing_events_are_rejected(self):
        self.rows[1]["event_id"] = "a"
        result = validate_rows(self.rows, self.template, self.root)
        self.assertTrue(any("duplicate event_id" in error for error in result["errors"]))
        self.assertTrue(any("event set mismatch" in error for error in result["errors"]))

    def test_chart_mismatch_and_missing_file_are_rejected(self):
        self.rows[0]["chart_path"] = "b.svg"
        self.template[1]["chart_path"] = "missing.svg"
        result = validate_rows(self.rows, self.template, self.root)
        self.assertTrue(any("chart_path differs" in error for error in result["errors"]))
        self.assertTrue(any("chart file is missing" in error for error in result["errors"]))

    def test_unresolved_status_does_not_pass_gate(self):
        self.rows[0]["review_status"] = "needs_source"
        self.rows[1]["review_status"] = "inconclusive"
        result = validate_rows(self.rows, self.template, self.root)
        self.assertEqual(result["status"], "incomplete")
        self.assertEqual(result["backtest_gate"], "blocked")


if __name__ == "__main__":
    unittest.main()
