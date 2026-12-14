from __future__ import annotations

import csv
import importlib.util
import tempfile
import unittest
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
AUDITOR_PATH = REPOSITORY_ROOT / "scripts" / "audit_report_references.py"
SPEC = importlib.util.spec_from_file_location("audit_report_references", AUDITOR_PATH)
if SPEC is None or SPEC.loader is None:
    raise RuntimeError(f"Unable to load report reference auditor at {AUDITOR_PATH}")
AUDITOR = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(AUDITOR)


class ReportReferenceAuditTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary_directory.cleanup)
        self.root = Path(self.temporary_directory.name) / "repository"
        self.root.mkdir()
        (self.root / "reports" / "nested").mkdir(parents=True)
        (self.root / "src").mkdir()
        (self.root / "docs").mkdir()
        (self.root / "reports" / "input.csv").write_text("x\n1\n", encoding="utf-8")
        (self.root / "reports" / "output.csv").write_text("x\n2\n", encoding="utf-8")
        (self.root / "reports" / "nested" / "result.json").write_text(
            '{"ok": true}\n', encoding="utf-8"
        )
        self.output = self.root / "reports" / "repository_reorganization" / "references.csv"

    def run_audit(self) -> tuple[dict, list[dict[str, str]]]:
        summary = AUDITOR.audit(self.root, self.output)
        with self.output.open(encoding="utf-8-sig", newline="") as stream:
            rows = list(csv.DictReader(stream))
        return summary, rows

    def test_python_read_and_write_calls_are_classified(self) -> None:
        (self.root / "src" / "runner.py").write_text(
            "import pandas as pd\n"
            "pd.read_csv('reports/input.csv')\n"
            "pd.DataFrame().to_csv('reports/output.csv', index=False)\n"
            "Path('reports/output.csv').write_text('x')\n"
            "with open('reports/output.csv', 'w', encoding='utf-8') as stream:\n"
            "    stream.write('x')\n",
            encoding="utf-8",
        )

        summary, rows = self.run_audit()

        relevant = [
            row for row in rows
            if row["source_path"] == "src/runner.py"
            and row["reference_kind"] == "exact_path"
        ]
        operations = {
            (row["report_path"], row["operation"]) for row in relevant
        }
        self.assertIn(("reports/input.csv", "read"), operations)
        self.assertIn(("reports/output.csv", "write"), operations)
        self.assertEqual(summary["python_parse_errors"], 0)

    def test_markdown_exact_and_basename_references_are_found(self) -> None:
        (self.root / "docs" / "guide.md").write_text(
            "See reports/nested/result.json and result.json for the output.\n",
            encoding="utf-8",
        )

        _, rows = self.run_audit()

        matches = [
            row for row in rows
            if row["source_path"] == "docs/guide.md"
            and row["report_path"] == "reports/nested/result.json"
        ]
        self.assertEqual({row["reference_kind"] for row in matches}, {"exact_path", "basename"})

    def test_python_docstring_basename_references_use_actual_line(self) -> None:
        (self.root / "src" / "documentation.py").write_text(
            '"""Generated evidence\nresult.json\n"""\n',
            encoding="utf-8",
        )

        _, rows = self.run_audit()

        matches = [
            row for row in rows
            if row["source_path"] == "src/documentation.py"
            and row["reference_kind"] == "basename"
        ]
        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0]["line"], "2")
        self.assertEqual(matches[0]["report_path"], "reports/nested/result.json")

    def test_duplicate_basenames_are_low_confidence_candidates(self) -> None
        (self.root / "reports" / "other").mkdir()
        (self.root / "reports" / "other" / "result.json").write_text(
            '{"other": true}\n', encoding="utf-8"
        )
        (self.root / "docs" / "ambiguous.md").write_text(
            "The result.json file is referenced here.\n", encoding="utf-8"
        )

        _, rows = self.run_audit()

        matches = [
            row for row in rows
            if row["source_path"] == "docs/ambiguous.md"
            and row["reference_kind"] == "basename"
        ]
        self.assertEqual(
            {row["report_path"] for row in matches},
            {"reports/nested/result.json", "reports/other/result.json"},
        )
        self.assertTrue(all(row["confidence"] == "low" for row in matches))

    def test_dynamic_reports_directory_is_not_claimed_as_a_specific_report(self) -> None:
        (self.root / "src" / "dynamic.py").write_text(
            "from pathlib import Path\n"
            "output = Path('reports') / f'{model}_summary.csv'\n"
            "template = f'reports/{model}_summary.csv'\n",
            encoding="utf-8",
        )

        _, rows = self.run_audit()

        candidates = [
            row for row in rows
            if row["source_path"] == "src/dynamic.py"
            and row["reference_kind"] in {
                "reports_directory_only", "dynamic_path_template"
            }
        ]
        self.assertEqual(
            {row["reference_kind"] for row in candidates},
            {"reports_directory_only", "dynamic_path_template"},
        )
        self.assertTrue(all(row["report_path"] == "" for row in candidates))
        self.assertTrue(all(row["confidence"] == "low" for row in candidates))

    def test_syntax_error_files_still_receive_textual_reference_scan(self) -> None:
        (self.root / "src" / "broken.py").write_text(
            "def broken(:\n    # reports/input.csv\n",
            encoding="utf-8",
        )

        summary, rows = self.run_audit()

        self.assertEqual(summary["python_parse_errors"], 1)
        self.assertTrue(any(
            row["source_path"] == "src/broken.py"
            and row["report_path"] == "reports/input.csv"
            and row["reference_kind"] == "exact_path"
            for row in rows
        ))

    def test_report_output_csv_is_not_added_to_its_own_inventory(self) -> None:
        first = AUDITOR.audit(self.root, self.output)
        second = AUDITOR.audit(self.root, self.output)
        self.assertEqual(first["report_files_indexed"], 3)
        self.assertEqual(second["report_files_indexed"], 3)

    def test_html_relative_links_resolve_from_the_dashboard_directory(self) -> None:
        dashboard = self.root / "reports" / "review"
        dashboard.mkdir()
        (dashboard / "index.html").write_text(
            '<img src="../nested/result.json"><a href="variant.html">variant</a>''<a href="/reports/input.csv">root path</a>\n',
            encoding="utf-8",
        )
        (dashboard / "variant.html").write_text(
            "<p>variant</p>\n", encoding="utf-8"
        )

        _, rows = self.run_audit()

        matches = [
            row for row in rows
            if row["source_path"] == "reports/review/index.html"
            and row["reference_kind"] == "relative_path"
        ]
        self.assertEqual(
            {row["report_path"] for row in matches},
            {
                "reports/nested/result.json",
                "reports/review/variant.html",
                "reports/input.csv",
            },
        )
        self.assertTrue(all(row["source_type"] == "html" for row in matches))
        self.assertTrue(all(row["operation"] == "read" for row in matches))

    def test_markdown_relative_links_resolve_from_the_document_directory(self) -> None:
        (self.root / "docs" / "guide.md").write_text(
            "[report](../reports/nested/result.json)\n",
            encoding="utf-8",
        )

        _, rows = self.run_audit()

        self.assertTrue(any(
            row["source_path"] == "docs/guide.md"
            and row["reference_kind"] == "relative_path"
            and row["report_path"] == "reports/nested/result.json"
            and row["source_type"] == "markdown"
            for row in rows
        ))

    def test_javascript_fetch_and_css_url_references_are_resolved(self) -> None:
        dashboard = self.root / "reports" / "review"
        dashboard.mkdir()
        (dashboard / "app.js").write_text(
            'fetch("../nested/result.json");\n', encoding="utf-8"
        )
        (dashboard / "style.css").write_text(
            'background-image: url("../nested/result.json");\n',
            encoding="utf-8",
        )

        _, rows = self.run_audit()

        self.assertTrue(any(
            row["source_path"] == "reports/review/app.js"
            and row["reference_kind"] == "relative_path"
            and row["report_path"] == "reports/nested/result.json"
            and row["source_type"] == "javascript"
            for row in rows
        ))
        self.assertTrue(any(
            row["source_path"] == "reports/review/style.css"
            and row["reference_kind"] == "relative_path"
            and row["report_path"] == "reports/nested/result.json"
            and row["source_type"] == "css"
            for row in rows
        ))

    def test_missing_relative_report_links_are_recorded_as_unresolved(self) -> None:
        dashboard = self.root / "reports" / "review"
        dashboard.mkdir()
        (dashboard / "index.html").write_text(
            '<img src="../missing/chart.svg">\n', encoding="utf-8"
        )

        _, rows = self.run_audit()

        self.assertTrue(any(
            row["source_path"] == "reports/review/index.html"
            and row["reference_kind"] == "unresolved_relative_path"
            and row["report_path"] == "reports/missing/chart.svg"
            and row["confidence"] == "low"
            for row in rows
        ))

    def test_external_and_fragment_links_are_not_report_file_dependencies(self) -> None:
        dashboard = self.root / "reports" / "review"
        dashboard.mkdir()
        (dashboard / "index.html").write_text(
            '<a href="https://example.com/report.csv">external</a>'
            '<a href="#case-1">fragment</a>'
            '<img src="data:image/svg+xml;base64,AAAA">\n',
            encoding="utf-8",
        )

        _, rows = self.run_audit()

        self.assertFalse(any(
            row["source_path"] == "reports/review/index.html"
            and row["reference_kind"] in {"relative_path", "unresolved_relative_path"}
            for row in rows
        ))

    def test_report_outputs_and_inventory_catalogs_are_not_scanned_as_consumers(self) -> None:
        (self.root / "reports" / "self_reference.json").write_text(
            '{"path": "reports/input.csv"}\n', encoding="utf-8"
        )
        catalog = self.root / "docs" / "REPORT_FULL_INVENTORY_TEST.csv"
        catalog.write_text(
            "path\nreports/input.csv\n", encoding="utf-8"
        )

        _, rows = self.run_audit()

        scanned_paths = {row["source_path"] for row in rows}
        self.assertNotIn("reports/self_reference.json", scanned_paths)
        self.assertNotIn("docs/REPORT_FULL_INVENTORY_TEST.csv", scanned_paths)


if __name__ == "__main__":
    unittest.main()
