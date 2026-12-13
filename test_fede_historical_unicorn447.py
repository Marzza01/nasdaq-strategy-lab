import unittest,json
from copy import deepcopy
from fede_historical_unicorn447 import fixture,review,documentary,build,PUBLIC,MIN
from fede_structure_liquidity_poi_tool import inventory
class UnicornTests(unittest.TestCase):
    def test_source(self):
        self.assertEqual(documentary()["narrated_ifvg_minutes"],[1,2])
        self.assertFalse(documentary()["overlapping_zone_sufficient"])
    def test_overlap_and_causal_contact(self):
        r=review(**fixture())
        self.assertEqual(r["overlap_kind"],"positive_width")
        self.assertEqual(r["overlap_width_ticks"],8)
        self.assertGreater(r["first_intersection_contact"],r["joint_available_at"])
        self.assertEqual(r["ifvg_close_vs_joint_contact"],"before")
        self.assertIn("ifvg_close_not_strictly_after_joint_contact",r["diagnostics"])
        self.assertFalse(r["source_model_certified"])
    def test_disjoint(self):
        q=fixture();b=q["turtle_request"];p=inventory(bars=b["bars"],cut=b["cut"])["payload"]
        q["fvg_id"]=next(g["reference_id"] for g in p["poi"] if g["side"]==1 and g["lower"]>94)
        r=review(**q)
        self.assertEqual(r["overlap_kind"],"disjoint")
        self.assertIsNone(r["first_intersection_contact"])
    def test_wrong_or_future(self):
        q=fixture()
        with self.assertRaises(ValueError):review(**dict(q,fvg_id="foreign"))
        with self.assertRaises(ValueError):review(**dict(q,fvg_id=q["turtle_request"]["trigger_id"]))
        q["turtle_request"]["cut"]-=MIN
        with self.assertRaises(ValueError):review(**q)
    def test_report(self):
        self.assertEqual(build(),json.loads(PUBLIC.read_text(encoding="utf-8")))
