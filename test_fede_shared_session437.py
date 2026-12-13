import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from fede_shared_session437 import workflow
class SharedTests(unittest.TestCase):
    def test_shared_source(self):
        with TemporaryDirectory() as d:
            r=workflow(Path(d)/"case")
            self.assertEqual(r["counts"]["observer_bars"],420)
            self.assertEqual(set(r["cases"]),{"M1","M2","M3"})
            self.assertTrue(r["revalidated_after_reopen"])
            import json
            timeline=json.loads((Path(d)/"case"/"timeline.json").read_text(encoding="utf-8"))
            self.assertEqual(r["timeline_sha256"],timeline["timeline_sha256"])
            self.assertEqual(r["timeline_cutoffs"],3)
            for f in timeline["snapshots"]:
                self.assertEqual(f["model_states"],dict.fromkeys(("M1","M2","M3"),"unresolved"))
                self.assertEqual(f["applicable_budget_status"],"unresolved")
                self.assertFalse(f["comparison_ready"])
            print("COUNTS",r["counts"],"TIMELINE",r["timeline_cutoffs"],flush=True)
            self.assertFalse(r["source_model_certified"])
            self.assertFalse(r["source_conditions_inferred"])
