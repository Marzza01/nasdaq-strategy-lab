import unittest,json
from fede_validation_intake461 import fixture,inspect,build,PUBLIC
class IntakeTests(unittest.TestCase):
    def setUp(self):
        self.q=fixture();self.i=dict(files=[dict(file="old",sha256="e"*64,start="2026-12-01T00:00:00+00:00",end="2027-01-04T12:00:00+00:00")])
    def test_boundary_and_no_certification(self):
        r=inspect(self.q,self.i);self.assertTrue(r["metadata_screen_clear"]);self.assertFalse(r["holdout_certified"])
    def test_overlap_different_file(self):
        self.q["data"]["start"]="2027-01-04T11:59:59+00:00"
        r=inspect(self.q,self.i);self.assertIn("previously_exposed_time_envelope",r["blockers"]);self.assertEqual(r["exact_file_matches"],[])
    def test_same_hash_disjoint(self):
        self.q["data"]["file_sha256"]="e"*64
        self.assertIn("previously_exposed_file_identity",inspect(self.q,self.i)["blockers"])
    def test_freeze_and_missing(self):
        self.q["protocol"]["frozen_at"]=self.q["data"]["first_access_at"];self.q["data"]["permission_ref"]=None
        r=inspect(self.q,self.i);self.assertIn("freeze_not_before_first_access",r["blockers"]);self.assertIn("missing_data_permission_ref",r["blockers"])
    def test_unknown_clock(self):
        self.q["data"]["clock_basis"]="unknown"
        self.assertIn("clock_basis_unresolved",inspect(self.q,self.i)["blockers"])
    def test_report(self):
        r=build();self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")));self.assertEqual(r["inventory"]["untouched_holdout_windows"],0)
