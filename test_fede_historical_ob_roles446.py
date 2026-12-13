import unittest,json
from copy import deepcopy
from fede_historical_ob_roles446 import fixture,review,documentary,build,PUBLIC,MIN
from fede_structure_liquidity_poi_tool import inventory
class RoleTests(unittest.TestCase):
    def test_source(self):
        r=documentary();self.assertEqual(len(r["anchors"]),6)
        self.assertFalse(r["inverted_ob_lifecycle_primary_confirmed"])
    def test_roles(self):
        r=review(**fixture())
        self.assertLess(r["extreme"]["available_at"],r["decisional"]["available_at"])
        self.assertIsNotNone(r["decisional"]["fvg"])
        self.assertIsNone(r["decisional"]["mitigation_certified"])
        self.assertFalse(r["source_model_certified"])
    def test_bad_selection(self):
        q=fixture()
        with self.assertRaises(ValueError):review(**dict(q,extreme=q["decisional"],decisional=q["extreme"]))
        with self.assertRaises(ValueError):review(**dict(q,cut=q["cut"]-MIN))
        q["decisional"]["fvg_id"]="unknown"
        with self.assertRaises(ValueError):review(**q)
    def test_explicit_liquidity(self):
        q=fixture();p=inventory(bars=q["bars"],cut=q["cut"])["payload"]
        l=next(r for r in p["liquidity"] if r["side"]==-1 and r["timeframe"]==1)
        q["decisional"]["approach_liquidity_id"]=l["reference_id"]
        r=review(**q);self.assertEqual(r["decisional"]["approach_liquidity"]["reference_id"],l["reference_id"])
        self.assertFalse(r["decisional"]["source_role_certified"])
    def test_report(self):
        self.assertEqual(build(),json.loads(PUBLIC.read_text(encoding="utf-8")))
