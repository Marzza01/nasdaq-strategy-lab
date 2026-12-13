import unittest,json
from datetime import date,timedelta
from fede_historical_quarters442 import schedule,compare,documentary,build,PUBLIC,MIN
class QuarterTests(unittest.TestCase):
    def setUp(self):
        self.d=date(2026,11,10);self.w=schedule(self.d)["NY_AM"];a=self.w[0]
        self.b=[dict(timestamp=a+i*MIN,open=100,high=101,low=99,close=100) for i in range(181)]
        self.b[90].update(open=101,high=102,close=100)
        self.b[-1].update(open=100,high=103,low=98,close=102)
    def test_source_and_clock(self):
        self.assertTrue(documentary()["optional_confluence"])
        self.assertEqual([t.hour for t in self.w],[11,12,14,15,17])
        with self.assertRaises(ValueError):schedule(date(2026,11,1))
    def test_causal_context(self):
        r=compare(bars=self.b,cut=self.w[2]+MIN,day=self.d)["sessions"]["NY_AM"]
        self.assertEqual([q["state"] for q in r["quarters"]],["complete","complete","forming","not_started"])
        self.assertEqual(r["true_open"]["close_offset_ticks"],4)
        self.assertEqual(r["true_open"]["historical_context"],"sell_context")
        self.assertTrue(r["quarters"][2]["prior_complete_range_observation"]["strict_low_wick"])
        self.assertIsNone(r["pattern_selected"])
        p=compare(bars=self.b[:90],cut=self.w[1],day=self.d)
        self.assertFalse(p["sessions"]["NY_AM"]["true_open"]["observed_exact_q2_open"])
        with self.assertRaises(ValueError):compare(bars=self.b,cut=self.w[1],day=self.d)
    def test_missing_open_and_partial_range(self):
        r=compare(bars=self.b[:90]+self.b[91:],cut=self.w[2]+MIN,day=self.d)["sessions"]["NY_AM"]
        self.assertFalse(r["true_open"]["observed_exact_q2_open"])
        self.assertEqual(r["quarters"][1]["state"],"incomplete_coverage")
        self.assertIsNone(r["quarters"][2]["prior_complete_range_observation"])
    def test_real_archive(self):
        r=build();self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual(r["observed_minutes"],255);self.assertFalse(r["source_model_certified"])
