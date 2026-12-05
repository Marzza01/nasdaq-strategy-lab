
import json
import tempfile
import unittest
from pathlib import Path
from methodology_checkpoint import save

class CheckpointTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "checkpoint.json"

    def tearDown(self):
        self.tmp.cleanup()

    def test_atomic_save_creates_state_and_history(self):
        result = save(self.path, "F01", "source_review", "in_progress", "Continue from existing evidence", ["review.md"], "abc123")
        loaded = json.loads(self.path.read_text(encoding="utf-8"))
        self.assertEqual(result["active_task_id"], "F01")
        self.assertEqual(loaded["selected_trader"], "Fede")
        self.assertEqual(loaded["history"][0]["artifacts"], ["review.md"])
        self.assertEqual(loaded["last_commit"], "abc123")
        self.assertFalse(self.path.with_suffix(".json.tmp").exists())

    def test_saves_append_history_without_losing_prior_checkpoint(self):
        save(self.path, "F01", "source_review", "in_progress", "First", ["a.md"], "abc123")
        result = save(self.path, "F01", "focused_tests", "in_progress", "Second", ["b.py"], "def456")
        self.assertEqual(len(result["history"]), 2)
        self.assertEqual(result["history"][0]["note"], "First")
        self.assertEqual(result["note"], "Second")

    def test_rejects_non_fede_task(self):
        with self.assertRaises(ValueError):
            save(self.path, "A01", "research", "in_progress", "wrong phase", [], "")

    def test_rejects_unknown_status(self):
        with self.assertRaises(ValueError):
            save(self.path, "F01", "research", "running", "bad status", [], "")

if __name__ == "__main__":
    unittest.main()

