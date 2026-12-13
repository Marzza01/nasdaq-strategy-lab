import unittest,json
from fede_m1_poi_reaction_clock463 import relation,lifecycle_at,episode,build,PUBLIC
class ReactionClockTests(unittest.TestCase):
    def test_same_and_prior(self):
        a="2026-08-17T13:31:00+00:00";b="2026-08-17T13:32:00+00:00";c="2026-08-17T13:33:00+00:00"
        z=dict(first_far_threshold_at=a,first_wick_beyond_at=b,first_minute_close_beyond_at=c,first_native_close_beyond_at=None)
        r=episode(z,dict(first_contact_available_at=a,first_directional_close_outside_at=b),dict(available_at=b),c)
        self.assertEqual(r["reaction_vs_gap_available"],"same_completed_minute")
        self.assertEqual(r["lifecycle_at_contact"]["first_minute_close_beyond_at"],"not_observed_by_cut")
        self.assertEqual(r["lifecycle_at_inversion"]["first_minute_close_beyond_at"],"same_completed_minute")
        self.assertFalse(r["source_reaction_certified"])
    def test_missing_and_future(self):
        a="2026-08-17T13:31:00+00:00";b="2026-08-17T13:32:00+00:00"
        self.assertEqual(relation(None,a),"unobserved")
        with self.assertRaises(ValueError):episode({},dict(first_contact_available_at=b,first_directional_close_outside_at=None),dict(available_at=a),a)
    def test_report(self):
        r=build();self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        for ds in r["results"].values():
            self.assertEqual(ds["17"]["intact_minute_reaction_comparisons"],{"same_completed_minute":2})
            self.assertEqual(ds["20"]["intact_minute_reaction_comparisons"],{"before":4})
