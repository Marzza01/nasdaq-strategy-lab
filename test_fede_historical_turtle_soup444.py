import unittest
from copy import deepcopy
from fede_historical_turtle_soup444 import fixture,review,documentary,MIN
class TurtleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.q=fixture()
    def test_source(self):self.assertTrue(documentary()["ifvg_alignment_preference"])
    def test_bound_geometry(self):
        r=review(**self.q);self.assertEqual(r["external"]["timeframe"],60)
        self.assertEqual(r["external"]["sweep_vs_reclaim"],"same_completed_minute")
        self.assertIsNone(r["external"]["first_native_close_breach"])
        self.assertIsNotNone(r["poi"]["first_contact_at_or_after_sweep"])
        self.assertIsNotNone(r["trigger"]["close"])
        self.assertTrue(r["target"]["untouched_under_completed_prefix"])
        self.assertFalse(r["source_model_certified"])
    def test_no_future(self):
        q=deepcopy(self.q);q["cut"]-=MIN
        with self.assertRaises(ValueError):review(**q)
        for k in ("external_id","poi_id","trigger_id","target_id"):
            with self.assertRaises(ValueError):review(**dict(self.q,**{k:"foreign"}))
    def test_optional_ifvg_and_target(self):
        r=review(**dict(self.q,trigger_id=None,target_id=None))
        self.assertIsNone(r["trigger"]);self.assertIsNone(r["target"])
