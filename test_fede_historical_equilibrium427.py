import unittest
from copy import deepcopy
from datetime import timedelta
from fede_historical_equilibrium427 import source_rule,compare
from fede_october_path_context425 import historical
from fede_structure_liquidity_poi_tool import inventory
class EquilibriumTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b,cls.cut=historical()
        cls.p=inventory(bars=cls.b,cut=cls.cut,timeframes=(1,),widths=(1,))["payload"]
    def request(self,side):
        lows=[x for x in self.p["liquidity"] if x["side"]==-1]
        highs=[x for x in self.p["liquidity"] if x["side"]==1]
        l,h=next((l,h) for l in lows for h in highs if l["price"]<h["price"] and l["bar_start"]!=h["bar_start"] and (l["bar_start"]<h["bar_start"])==(side==1))
        z=next(x for x in self.p["poi"] if x["side"]==side)
        return dict(bars=self.b,cut=self.cut,side=side,timeframe=1,width=1,low_id=l["reference_id"],high_id=h["reference_id"],poi_id=z["reference_id"])
    def test_source(self):
        r=source_rule();self.assertEqual(r["midpoint_fraction"],"1/2");self.assertFalse(r["mandatory"]);self.assertIsNone(r["universal_swing_selector"])
    def test_bound_historical_prefix(self):
        for side in (1,-1):
            q=self.request(side);r=compare(**q)
            self.assertEqual(r["favorable_half"],"discount" if side==1 else "premium")
            self.assertEqual(r["prefix_sha256"],self.p["prefix_sha256"])
            self.assertLessEqual(r["available_at"],r["cut"]);self.assertFalse(r["automatic_entry_gate"])
            self.assertTrue(r["poi_same_direction"])
    def test_invalid_and_future(self):
        q=self.request(1)
        for change in (dict(low_id=q["high_id"]),dict(poi_id="foreign"),dict(side=-1),dict(cut=self.cut+timedelta(minutes=1))):
            with self.assertRaises(ValueError):compare(**dict(q,**change))
