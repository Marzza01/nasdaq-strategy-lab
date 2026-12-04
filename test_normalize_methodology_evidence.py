import json
import tempfile
import unittest
from pathlib import Path

from normalize_methodology_evidence import normalize


class NormalizeEvidenceTests(unittest.TestCase):
    def test_keeps_files_and_prose_separate_and_is_idempotent(self):
        with tempfile.TemporaryDirectory() as path:
            root = Path(path)
            (root / "a.md").touch()
            (root / "b.py").touch()
            refs = ["a.md; b.py - source notes", "a.md"]
            original = json.dumps({"tasks": [{"id": "F01", "status": "in_progress",
                                               "evidence": refs}]}, indent=2)
            result = normalize(original, root)
            task = json.loads(result)["tasks"][0]
            self.assertEqual(task["evidence"], ["a.md", "b.py"])
            self.assertEqual(task["evidence_notes"], refs[:1])
            self.assertEqual(task["status"], "in_progress")
            self.assertEqual(normalize(result, root), result)

    def test_missing_second_reference_is_not_silently_removed(self):
        with tempfile.TemporaryDirectory() as path:
            root = Path(path)
            (root / "a.md").touch()
            original = json.dumps({"tasks": [{"id": "F01",
                "evidence": ["a.md; missing.py - source notes"]}]}, indent=2)
            with self.assertRaisesRegex(ValueError, "missing evidence file"):
                normalize(original, root)
