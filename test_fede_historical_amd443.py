import unittest,json
from datetime import datetime,timezone,timedelta
from fede_historical_amd443 import compare,documentary,build,PUBLIC,MIN
from fede_structure_liquidity_poi_tool import inventory
class AMDTests(unittest.TestCase):
    def setUp(self):
        self.a=datetime(2026,11,10,11,tzinfo=timezone.utc)
        self.bars=[dict(timestamp=self.a+i*MIN,open=o,high=h,low=l,close=c) for i,(o,h,l,c) in enumerate([
            (100,101,99,100),(100,102,99,101),(101,101,99,100),
            (100,101,98,100),(100,101,99,100),(100,103,100,103)])]
    def r(self,**kwargs):
        q=dict(bars=self.bars,cut=self.a+6*MIN,range_start=self.a,range_end=self.a+3*MIN,side=1)
        return compare(**dict(q,**kwargs))
    def test_source(self):
        self.assertEqual(len(documentary()["anchors"]),4)
    def test_sweep_reclaim_distribution(self):
        r=self.r();o=r["observations"]
        self.assertEqual(o["first_strict_sweep"],(self.a+4*MIN).isoformat())
        self.assertTrue(o["same_completed_minute_sweep_reclaim"])
        self.assertEqual(o["opposite_close_after_reclaim"],(self.a+6*MIN).isoformat())
        self.assertIsNone(r["phase_selected"])
        self.assertFalse(r["execution_authorized"])
    def test_prefix_and_missing(self):
        r=self.r(bars=self.bars[:4],cut=self.a+4*MIN)
        self.assertIsNone(r["observations"]["opposite_close_after_reclaim"])
        with self.assertRaises(ValueError):self.r(cut=self.a+4*MIN)
        with self.assertRaises(ValueError):self.r(bars=self.bars[:2]+self.bars[3:])
        with self.assertRaises(ValueError):self.r(trigger_reference_id="foreign")
    def test_opposite_before_reclaim(self):
        r=self.r(side=-1)
        self.assertIsNone(r["observations"]["opposite_close_after_reclaim"])
    def test_real(self):
        r=build();self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual(r["minutes"],255)
        self.assertFalse(r["source_model_certified"])
