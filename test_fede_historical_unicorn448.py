import unittest,json
from fede_historical_unicorn448 import fixture,review,build,PUBLIC,MIN
from fede_historical_unicorn447 import build as legacy, PUBLIC as OLD
from fede_structure_liquidity_poi_tool import inventory
class TwoMinuteTests(unittest.TestCase):
    def test_native_clock(self):
        q=fixture();r=review(**q);t=r["trigger"]
        self.assertEqual(t["first_minute_close"],"2026-01-06T03:05:00+00:00")
        self.assertEqual(t["first_native_close"],"2026-01-06T03:06:00+00:00")
        self.assertEqual(t["native_close_vs_joint_contact"],"before")
        self.assertIn("two_minute_native_close_not_strictly_after_joint_contact",r["diagnostics"])
        self.assertFalse(r["source_model_certified"])
    def test_partial_native_bucket(self):
        q=fixture();t=q["turtle_request"];bars=t["bars"][:185];cut=bars[-1]["timestamp"]+MIN
        p=inventory(bars=bars,cut=cut,timeframes=(2,))["payload"]
        z=next(z for z in p["poi"] if z["reference_id"]==q["trigger_2m_id"])
        self.assertIsNotNone(z["first_minute_close_beyond_at"])
        self.assertIsNone(z["first_native_close_beyond_at"])
        self.assertEqual(p["configurations"][0]["complete_bars"],92)
    def test_explicit_opt_in_and_identity(self):
        q=fixture();t=q["turtle_request"]
        p=inventory(bars=t["bars"],cut=t["cut"])["payload"]
        self.assertNotIn(2,{x["timeframe"] for x in p["configurations"]})
        with self.assertRaises(ValueError):review(**dict(q,trigger_2m_id="foreign"))
        with self.assertRaises(ValueError):review(**dict(q,turtle_request=dict(t,trigger_id=q["trigger_2m_id"])))
        with self.assertRaises(ValueError):review(**dict(q,turtle_request=dict(t,cut=t["cut"]-MIN)))
    def test_legacy_report(self):
        self.assertEqual(legacy(),json.loads(OLD.read_text(encoding="utf-8")))
    def test_report(self):
        r=build();self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual(r["market_geometry"]["complete_two_minute_bars"],120)
