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
    def run_audit(self, root: Path) -> tuple[dict[str, int], Path]:
        output = root / "audit_output"
        return AUDITOR.audit(root, output), output

    def test_syntax_error_inventory_row_matches_header_width(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory) / "repository"
            root.mkdir()
            (root / "broken_module.py").write_text(
                "def broken(:\n    pass\n",
                encoding="utf-8",
            )

            summary, output = self.run_audit(root)

            self.assertEqual(summary["python_files"], 1)
            self.assertEqual(summary["syntax_errors"], 1)
            with (output / "python_file_inventory.csv").open(
                encoding="utf-8-sig", newline=""
            ) as stream:
                rows = list(csv.reader(stream))

            self.assertEqual(len(rows), 2)
            self.assertEqual(len(rows[1]), len(rows[0]))
            self.assertEqual(rows[1][0], "broken_module.py")
            self.assertEqual(rows[1][-1], "syntax_error")

    def test_relative_and_root_local_imports_are_recorded(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory) / "repository"
            package = root / "sample_package"
            package.mkdir(parents=True)
            (root / "local_helper.py").write_text("VALUE = 1\n", encoding="utf-8")
            (package / "__init__.py").write_text("", encoding="utf-8")
            (package / "module.py").write_text(
                "from . import sibling\nimport local_helper\n",
                encoding="utf-8",
            )
            (package / "sibling.py").write_text("VALUE = 2\n", encoding="utf-8")

            _, output = self.run_audit(root)

            with (output / "python_import_edges.csv").open(
                encoding="utf-8-sig", newline=""
            ) as stream:
                rows = list(csv.DictReader(stream))

            imported = {row["imported_module"] for row in rows}
            self.assertIn(".", imported)
            self.assertIn(".sibling", imported)
            self.assertIn("local_helper", imported)

    def test_dynamic_import_and_file_loader_patterns_are_recorded(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory) / "repository"
            root.mkdir()
            (root / "loader_sample.py").write_text(
                "import importlib\n"
                "import importlib.util\n"
                "import runpy\n"
                "from importlib import import_module as load_module\n"
                "def load(module_name, file_path):\n"
                "    importlib.import_module(module_name)\n"
                "    load_module(module_name)\n"
                "    importlib.util.spec_from_file_location('plugin', file_path)\n"
                "    runpy.run_path(file_path)\n"
                "    __import__(module_name)\n",
                encoding="utf-8",
            )

            summary, output = self.run_audit(root)

            with (output / "python_dynamic_loading.csv").open(
                encoding="utf-8-sig", newline=""
            ) as stream:
                rows = list(csv.DictReader(stream))

            loaders = {row["loader"] for row in rows}
            self.assertEqual(summary["dynamic_imports"], 5)
            self.assertTrue(
                {"import_module", "spec_from_file_location", "run_path", "__import__"}
                .issubset(loaders)
            )

    def test_path_assumptions_and_working_directory_calls_are_recorded(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory) / "repository"
            root.mkdir()
            (root / "path_sample.py").write_text(
                "import os\n"
                "import sys\n"
                "from pathlib import Path as P\n"
                "from sys import path as module_search_path\n"
                "ROOT = P(__file__).resolve().parent\n"
                "sys.path.insert(0, str(ROOT))\n"
                "module_search_path.append(str(ROOT))\n"
                "os.chdir(ROOT)\n"
                "def read_data():\n"
                "    return open('data/sample.csv', encoding='utf-8')\n",
                encoding="utf-8",
            )

            summary, output = self.run_audit(root)

            with (output / "python_path_references.csv").open(
                encoding="utf-8-sig", newline=""
            ) as stream:
                rows = list(csv.DictReader(stream))

            patterns = {row["pattern"] for row in rows}
            self.assertGreater(summary["path_sensitive_references"], 0)
            self.assertTrue(
                {"__file__", "sys.path", "Path", "resolve", "os.chdir", "open"}
                .issubset(patterns)
            )


    def test_join_calls_record_every_path_component(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory) / "repository"
            root.mkdir()
            (root / "path_join_sample.py").write_text(
                "import os\n"
                "from pathlib import Path\n"
                "def build(root):\n"
                "    return os.path.join(root, 'data', 'MNQ', 'bars.parquet'), "
                "Path(root).joinpath('reports', 'fede', 'review.json')\n",
                encoding="utf-8",
            )

            _, output = self.run_audit(root)

            with (output / "python_path_references.csv").open(
                encoding="utf-8-sig", newline=""
            ) as stream:
                rows = list(csv.DictReader(stream))

            components = {
                (row["pattern"], row["path_expression"])
                for row in rows
                if row["path"] == "path_join_sample.py"
            }
            self.assertTrue({
                ("join", "root"),
                ("join", "'data'"),
                ("join", "'MNQ'"),
                ("join", "'bars.parquet'"),
                ("joinpath", "'reports'"),
                ("joinpath", "'fede'"),
                ("joinpath", "'review.json'"),
            }.issubset(components))

    def test_pathlib_division_records_literal_and_dynamic_components(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory) / "repository"
            root.mkdir()
            (root / "path_division_sample.py").write_text(
                "from pathlib import Path\n"
                "def build(instrument):\n"
                "    return Path(__file__).resolve().parent / 'data' / 'MNQ' / f'{instrument}.parquet'\n",
                encoding="utf-8",
            )

            _, output = self.run_audit(root)

            with (output / "python_path_references.csv").open(
                encoding="utf-8-sig", newline=""
            ) as stream:
                rows = list(csv.DictReader(stream))

            components = {
                row["path_expression"]
                for row in rows
                if row["path"] == "path_division_sample.py"
                and row["pattern"] == "path_division"
            }
            self.assertTrue({
                "'data'",
                "'MNQ'",
                "f'{instrument}.parquet'",
            }.issubset(components))

    def test_pathlib_division_follows_simple_path_assignments(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory) / "repository"
            root.mkdir()
            (root / "path_alias_sample.py").write_text(
                "from pathlib import Path\n"
                "ROOT = Path(__file__).resolve().parent\n"
                "DATA_DIR = ROOT / 'data'\n"
                "def build():\n"
                "    return DATA_DIR / 'MNQ' / 'bars.parquet'\n",
                encoding="utf-8",
            )

            _, output = self.run_audit(root)

            with (output / "python_path_references.csv").open(
                encoding="utf-8-sig", newline=""
            ) as stream:
                rows = list(csv.DictReader(stream))

            components = {
                row["path_expression"]
                for row in rows
                if row["path"] == "path_alias_sample.py"
                and row["pattern"] == "path_division"
            }
            self.assertTrue({
                "ROOT",
                "'data'",
                "DATA_DIR",
                "'MNQ'",
                "'bars.parquet'",
            }.issubset(components))

    def test_pathlib_cwd_and_home_assignments_are_followed(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory) / "repository"
            root.mkdir()
            (root / "path_origin_sample.py").write_text(
                "from pathlib import Path\n"
                "ROOT = Path.cwd()\n"
                "HOME = Path.home()\n"
                "def build():\n"
                "    return ROOT / 'reports' / 'daily.json', HOME / '.cache'\n",
                encoding="utf-8",
            )

            _, output = self.run_audit(root)

            with (output / "python_path_references.csv").open(
                encoding="utf-8-sig", newline=""
            ) as stream:
                rows = list(csv.DictReader(stream))

            components = {
                row["path_expression"]
                for row in rows
                if row["path"] == "path_origin_sample.py"
                and row["pattern"] == "path_division"
            }
            self.assertTrue({
                "ROOT",
                "'reports'",
                "'daily.json'",
                "HOME",
                "'.cache'",
            }.issubset(components))

    def test_pathlib_parents_index_follows_repository_root_assignments(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory) / "repository"
            root.mkdir()
            (root / "bootcamp_builder.py").write_text(
                "from pathlib import Path\n"
                "ROOT = Path(__file__).resolve().parents[3]\n"
                "LIB = ROOT / 'Fede' / 'Bootcamp_50_Lessons'\n"
                "SOURCE_ZIP = ROOT.parent / 'fede_caption_sources.zip'\n",
                encoding="utf-8",
            )

            _, output = self.run_audit(root)

            with (output / "python_path_references.csv").open(
                encoding="utf-8-sig", newline=""
            ) as stream:
                rows = list(csv.DictReader(stream))

            components = {
                row["path_expression"]
                for row in rows
                if row["path"] == "bootcamp_builder.py"
                and row["pattern"] == "path_division"
            }
            self.assertTrue({
                "ROOT",
                "'Fede'",
                "'Bootcamp_50_Lessons'",
                "ROOT.parent",
                "'fede_caption_sources.zip'",
            }.issubset(components))

if __name__ == "__main__":
    unittest.main()
