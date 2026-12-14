import csv
import importlib.util
import subprocess
import tempfile
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("planner", Path(__file__).resolve().parents[2] / "scripts/plan_python_migration_batch.py")
PLANNER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PLANNER)


class MigrationPlannerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.git("init", "-q")
        self.write("safe.py", "from math import sqrt\ndef f(x): return sqrt(x)\n")
        self.write("unsafe.py", "from pathlib import Path\nROOT=Path(__file__).parent\n")
        self.write("test_safe.py", "from safe import f\n")
        self.write("docs/guide.md", "Use safe.py, not unsafe_extra.py.\n")
        self.write("untracked.py", "not tracked\n")
        self.rows = []
        for path in ("safe.py", "unsafe.py", "test_safe.py"):
            self.rows.append(dict(current_path=path, blob_sha=PLANNER.blob_sha((self.root/path).read_bytes()), domain="shared", proposed_destination=("tests/shared/" if path.startswith("test_") else PLANNER.PACKAGE+"core/")+path))
        self.save_map()
        self.git("add", "safe.py", "unsafe.py", "test_safe.py", "docs")
        self.commit()

    def git(self, *args):
        return PLANNER.git(self.root, *args)

    def commit(self):
        self.git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid", "commit", "-qm", "fixture")

    def write(self, path, text):
        file = self.root/path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text, encoding="utf-8")

    def save_map(self):
        path = self.root/PLANNER.MAP
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(self.rows[0]))
            writer.writeheader()
            writer.writerows(self.rows)

    def test_shortlist_and_literal_references(self):
        result = PLANNER.plan(self.root)
        self.assertEqual(result["tracked_root_python"], 3)
        self.assertEqual([r["source"] for r in result["shortlist"]], ["safe.py"])
        self.assertEqual(result["shortlist"][0]["reference_files"], ["docs/guide.md", "test_safe.py"])
        self.assertFalse(result["migration_authorized"])
        self.assertIn("path_cli_or_dynamic_reference", result["all_candidates"][1]["blockers"])

    def test_dirty_checkout_is_rejected(self):
        self.write("safe.py", "changed\n")
        with self.assertRaisesRegex(ValueError, "clean"):
            PLANNER.plan(self.root)

    def test_incomplete_map_is_rejected(self):
        self.rows.pop()
        self.save_map()
        self.git("add", PLANNER.MAP)
        self.commit()
        with self.assertRaisesRegex(ValueError, "does not match"):
            PLANNER.plan(self.root)

    def test_destination_collision_and_blob_mismatch(self):
        self.write(self.rows[0]["proposed_destination"], "occupied")
        self.rows[1]["blob_sha"] = "0"*40
        self.save_map()
        self.git("add", PLANNER.MAP)
        self.commit()
        results = PLANNER.plan(self.root)["all_candidates"]
        self.assertIn("destination_conflict", results[0]["blockers"])
        self.assertIn("source_blob_mismatch", results[1]["blockers"])

    def test_unreadable_reference_blocks_shortlist(self):
        path = self.root/"docs/binary.md"
        path.write_bytes(b"\xff\xfe\xff")
        self.git("add", "docs/binary.md")
        self.commit()
        result = PLANNER.plan(self.root)
        self.assertEqual(result["unreadable_text_files"], ["docs/binary.md"])
        self.assertEqual(result["shortlist"], [])

    def test_casefold_and_parent_file_conflicts(self):
        self.write(PLANNER.PACKAGE+"core/SAFE.PY", "occupied")
        self.rows[1]["proposed_destination"] = PLANNER.PACKAGE+"blocked/unsafe.py"
        self.write(PLANNER.PACKAGE+"blocked", "not a directory")
        self.save_map()
        self.git("add", "src", PLANNER.MAP)
        self.commit()
        results = PLANNER.plan(self.root)["all_candidates"]
        self.assertTrue(all("destination_conflict" in row["blockers"] for row in results))

    def test_bad_destination_rejected(self):
        self.rows[0]["proposed_destination"] = PLANNER.PACKAGE+"../safe.py"
        self.save_map()
        self.git("add", PLANNER.MAP)
        self.commit()
        with self.assertRaisesRegex(ValueError, "Unsafe destination"):
            PLANNER.plan(self.root)


if __name__ == "__main__":
    unittest.main()
