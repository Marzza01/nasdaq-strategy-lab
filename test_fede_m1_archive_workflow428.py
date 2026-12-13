import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from fede_m1_archive_workflow428 import workflow
from fede_2026_bound_context_review import digest
class WorkflowTests(unittest.TestCase):
    def test_exposed_session_end_to_end(self):
        with TemporaryDirectory() as d:
            dest=Path(d)/"replay"
            r=workflow("2026-09-24","NY_AM",dest)
            self.assertEqual(r["observer_bars"],420)
            self.assertTrue(r["revalidated_after_reopen"])
            self.assertGreater(len(r["cases"]),0)
            self.assertEqual(r["counts"]["saved_reviews"],len(r["cases"]))
            self.assertEqual(r["workflow_sha256"],digest({k:v for k,v in r.items() if k!="workflow_sha256"}))
            self.assertTrue((dest/"first_source_checklist.json").is_file())
            self.assertFalse(r["source_model_certified"])
            for c in r["cases"]:self.assertFalse(all(v=="confirmed" for v in c["source_conditions"].values()))
            with self.assertRaises(FileExistsError):workflow("2026-09-24","NY_AM",dest)
