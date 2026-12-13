import unittest,json
from datetime import timedelta
from fede_october_reference_freshness456 import review,fixture,build,PUBLIC,inspect
from fede_october_bound_management412 import review as legacy,geometry
from test_fede_october_bound_management412 import stamp,START,tape
class FreshnessTests(unittest.TestCase):
    def test_intact_and_crossed(self):
        a=review(fixture());b=review(fixture(True))
        self.assertEqual(a["crossing_diagnostics"],0)
        self.assertEqual(b["crossing_diagnostics"],1)
        self.assertEqual(b["reviews"][0]["confirmation"]["base_15s"]["first_strict_close"],stamp(210))
        self.assertEqual(b["reviews"][0]["confirmation"]["native"]["first_strict_close"],stamp(210))
        self.assertFalse(b["execution_authorized"])
    def test_legacy_unchanged(self):
        q=fixture(True);a=legacy(q);r=review(q)
        self.assertEqual(a["review_sha256"],r["parent_review_sha256"])
        self.assertEqual(legacy(q),a)
    def test_protected_crossing(self):
        t=tape();s=dict(kind="protected_reference",cadence_seconds=15,break_pivot_bar=stamp(45),protected_pivot_bar=stamp(120),width=1)
        z=geometry(t,START+timedelta(seconds=226),1,s)
        t["bars"].append(dict(timestamp=stamp(240),open_ticks=124,high_ticks=126,low_ticks=89,close_ticks=123))
        t["cut"]=stamp(255)
        r=inspect(t,START+timedelta(seconds=255),1,z,stamp(226))
        self.assertEqual(r["base_15s"]["first_strict_wick"],stamp(255))
        self.assertIsNone(r["base_15s"]["first_strict_close"])
        self.assertFalse(r["source_invalidation_certified"])
    def test_incomplete_native_bucket(self):
        q=fixture(True);q["management"]["events"][-1].update(at=stamp(209),known_at=stamp(209))
        r=review(q)["reviews"][0]["confirmation"]
        self.assertFalse(r["crossing_observed"])
        self.assertTrue(r["native"]["partial_bucket_excluded"])
    def test_report(self):
        self.assertEqual(build(),json.loads(PUBLIC.read_text(encoding="utf-8")))
