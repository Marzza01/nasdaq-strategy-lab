from __future__ import annotations

import csv
import importlib.util
import tempfile
import unittest
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
AUDITOR_PATH = REPOSITORY_ROOT / "scripts" / "audit_python_dependencies.py"
SPEC = importlib.util.spec_from_file_location("audit_python_dependencies", AUDITOR_PATH)
if SPEC is None or SPEC.loader is None:
    raise RuntimeError(f"Unable to load dependency auditor at {AUDITOR_PATH}")
AUDITOR = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(AUDITOR)


class PythonDependencyAuditTests(unittest.TestCase):
    def test_syntax_error_inventory_row_matches_header_width(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory) / "repository"
            root.mkdir()
            (root / "broken_module.py").write_text(
                "def broken(:\n    pass\n",
                encoding="utf-8",
            )
            output = root / "audit_output"

            summary = AUDITOR.audit(root, output)

            self.assertEqual(summary["python_files"], 1)
            self.assertEqual(summary["syntax_errors"], 1)
            with (output / "python_file_inventory.csv").open(
                encoding="utf-8-sig",
                newline="",
            ) as stream:
                rows = list(csv.reader(stream))

            self.assertEqual(len(rows), 2)
            self.assertEqual(len(rows[1]), len(rows[0]))
            self.assertEqual(rows[1][0], "broken_module.py")
            self.assertEqual(rows[1][-1], "syntax_error")


if __name__ == "__main__":
    unittest.main()
