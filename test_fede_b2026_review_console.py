import csv
import tempfile
import unittest
from pathlib import Path

from fede_b2026_review_console import FIELDS, SCHEMA, build_console_html, load_template


class FedeB2026ReviewConsoleTests(unittest.TestCase):
    def test_real_template_has_seven_unique_events_and_24_blank_fields(self):
        rows, headers = load_template()
        self.assertEqual(len(rows), 7)
        self.assertEqual(len({row["event_id"] for row in rows}), 7)
        self.assertEqual(len(FIELDS), 24)
        self.assertTrue(all(not (row.get(field) or "").strip() for row in rows for field in FIELDS))
        self.assertIn("review_status", headers)

    def test_console_embeds_every_case_and_chart(self):
        rows, headers = load_template()
        html = build_console_html(rows, headers)
        self.assertEqual(html.count('class="case"'), 7)
        self.assertEqual(html.count('class="chart"'), 7)
        for row in rows:
            self.assertIn(row["event_id"], html)
        self.assertIn(SCHEMA, html)

    def test_console_contains_all_manual_fields_without_prefilled_decisions(self):
        rows, headers = load_template()
        page = build_console_html(rows, headers)
        for field in FIELDS:
            self.assertIn('data-field="' + field + '"', page)
        self.assertIn("— Sin decidir —", page)
        self.assertIn("No se generan etiquetas automáticas", page)

    def test_console_uses_relative_svg_paths(self):
        rows, headers = load_template()
        page = build_console_html(rows, headers)
        self.assertIn("../fede_b2026_chart_review_v2/", page)
        self.assertNotIn('src="C:\\\\Users', page)

    def test_missing_chart_fails_closed(self):
        rows, headers = load_template()
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaises(FileNotFoundError):
                build_console_html(rows, headers, root=Path(temp), output_dir=Path(temp) / "out")

    def test_duplicate_event_ids_are_rejected(self):
        rows, headers = load_template()
        rows[1]["event_id"] = rows[0]["event_id"]
        with self.assertRaisesRegex(ValueError, "unique"):
            build_console_html(rows, headers)

    def test_embedded_json_escapes_html_script_delimiters(self):
        rows, headers = load_template()
        rows[0]["reviewer_notes"] = "</script><script>alert(1)</script>"
        page = build_console_html(rows, headers)
        self.assertNotIn("</script><script>alert(1)</script>", page)
        self.assertIn("\\u003c/script\\u003e", page)


if __name__ == "__main__":
    unittest.main()
