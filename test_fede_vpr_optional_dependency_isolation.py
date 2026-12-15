"""Regression: unresolved historical VPR sources and optional BPR geometry
are not runtime prerequisites of normal M1/M2 objective-path review.
This is a technical isolation test, not source-semantic exclusion.
"""
import subprocess
import sys
import unittest
from pathlib import Path

class BlockerIsolationTests(unittest.TestCase):
    def test_ordinary_reviews_without_optional_vpr_bpr_modules(self):
        script = r"""
import importlib.abc, sys, unittest
blocked = {"fede_bpr_geometry_review", "fede_vpr_bpr_terminology_review",
           "fede_vpr_bpr_caption_inventory", "fede_vpr_cross_source",
           "fede_vpr_pixel_geometry", "fede_vpr_scope_audit"}
assert not (blocked & set(sys.modules))
class Deny(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        if fullname in blocked:
            raise ModuleNotFoundError("Optional historical dependency deliberately absent: " + fullname)
sys.meta_path.insert(0, Deny())
import fede_b2026_execution_spec
import fede_2026_model_review_contract
import fede_m1_objective_path_attachment
import fede_m2_objective_path_attachment
import fede_block_geometry_tool
names = [
    "test_fede_m1_objective_path_attachment.ObjectivePathAttachmentTests.test_exact_binding_and_legacy_unchanged",
    "test_fede_m2_objective_path_attachment.M2PathAttachmentTests.test_exact_paths_and_unchanged_sequence",
    "test_fede_historical_target_path_review.HistoricalTargetPathTests.test_exact_destination_and_path_counts",
]
suite = unittest.defaultTestLoader.loadTestsFromNames(names)
r = unittest.TextTestRunner(verbosity=2).run(suite)
assert r.wasSuccessful() and r.testsRun == len(names) and not r.skipped
assert not (blocked & set(sys.modules))
# Explicit optional overlap review must still fail if its comparator is unavailable.
try:
    fede_block_geometry_tool.overlap(output=None,bars=None,first_id=None,second_id=None)
except ModuleNotFoundError as e:
    assert "fede_bpr_geometry_review" in str(e)
else:
    raise AssertionError("Optional comparison did not require its own module")
"""
        run = subprocess.run([sys.executable, "-c", script],
                             cwd=Path(__file__).resolve().parent,
                             capture_output=True, text=True, timeout=90)
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertIn("Ran 3 tests", run.stderr)

if __name__ == "__main__":
    unittest.main()
