import unittest,json
from fede_structure_delivery_comparison457 import review,fixture,build,PUBLIC
class StructureDeliveryTests(unittest.TestCase):
    def test_distinct_clocks(self):
        r=review(**fixture())
        self.assertEqual(r["structure"]["observed_at"],"2026-10-09T13:33:30+00:00")
        self.assertEqual(r["delivery_comparisons"]["last_opposite_close"]["strict_close"],"2026-10-09T13:32:30+00:00")
        self.assertEqual(r["delivery_comparisons"]["first_opposite_open"]["relation_to_structural_close"],"before")
        self.assertIsNone(r["source_cisd_selected"])
    def test_declared_context(self):
        q=fixture();self.assertEqual(review(**q)["context_label"],"declared_continuation_context")
        q["context"]["prior_trend"]=-1
        self.assertEqual(review(**q)["context_label"],"declared_reversal_context")
        q["context"]["reference_scope"]="internal"
        r=review(**q);self.assertEqual(r["context_label"],"declared_internal_context_not_external_mss")
        self.assertIsNone(r["source_mss_selected"])
    def test_future_context(self):
        q=fixture();q["context"]["known_at"]=q["tape"]["cut"]
        with self.assertRaisesRegex(ValueError,"Context unavailable"):review(**q)
    def test_later_crossing_preserves_observation(self):
        q=fixture();t=q["tape"];t["bars"].append(dict(timestamp=t["cut"],open_ticks=124,high_ticks=126,low_ticks=89,close_ticks=123))
        t["cut"]="2026-10-09T13:34:15+00:00"
        r=review(**q)
        self.assertTrue(r["reference_lifecycle"]["crossing_observed"])
        self.assertIsNone(r["reference_lifecycle"]["base_15s"]["first_strict_close"])
    def test_report(self):
        self.assertEqual(build(),json.loads(PUBLIC.read_text(encoding="utf-8")))
