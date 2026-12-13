import unittest,json
from copy import deepcopy
from fede_historical_turtle_soup445 import review,fixture_requests,daily_levels,build,PUBLIC,MIN
from fede_historical_turtle_soup444 import build as old_build,ROOT
class BindingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.a,cls.b,cls.c=fixture_requests()
    def test_daily_references(self):
        q=self.a;r=review(**q)
        self.assertEqual(r["external"]["kind"],"previous_day_low")
        self.assertEqual(r["target"]["kind"],"previous_day_high")
        self.assertEqual(r["external"]["native_close_status"],"not_evaluated_from_minute_prefix")
        self.assertFalse(r["daily_session_adjacency_authenticated"])
        refs=daily_levels(q["daily"],q["bars"],q["cut"])
        self.assertEqual(len(refs),4)
        x=next(v for v in refs if v["kind"]=="declared_D1_width1_pivot" and v["side"]==-1)
        r=review(**dict(q,external_id=x["reference_id"]))
        self.assertEqual(r["external"]["kind"],"declared_D1_width1_pivot")
    def test_daily_no_future_or_hidden_interval(self):
        q=deepcopy(self.a);q["daily"]["candles"][-1]["complete"]=False
        with self.assertRaises(ValueError):review(**q)
        q=deepcopy(self.a);q["daily"]["candles"][-1]["known_at"]=q["cut"].isoformat()
        with self.assertRaises(ValueError):review(**q)
        q=deepcopy(self.a);q["daily"]["candles"]=q["daily"]["candles"][:1]
        with self.assertRaises(ValueError):review(**q)
    def test_block_and_breaker(self):
        b=review(**self.b);c=review(**self.c)
        self.assertEqual(b["poi_kind"],"breaker_geometry")
        self.assertEqual(b["poi"]["available_at"],b["block_binding"]["original_native_invalidation"])
        self.assertGreater(b["poi"]["first_contact"],b["poi"]["available_at"])
        self.assertNotEqual(b["poi"]["reference_id"],c["poi"]["reference_id"])
        self.assertFalse(b["block_binding"]["source_label_certified"])
        self.assertFalse(b["source_model_certified"])
        with self.assertRaises(ValueError):review(**dict(self.b,poi=dict(self.b["poi"],reference_id="foreign")))
    def test_original_unchanged(self):
        p=ROOT/"reports/fede_historical_turtle_soup_section444_2026-12-12.json"
        self.assertEqual(old_build(),json.loads(p.read_text(encoding="utf-8")))
    def test_report(self):
        self.assertEqual(build(),json.loads(PUBLIC.read_text(encoding="utf-8")))
