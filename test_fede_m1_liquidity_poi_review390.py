import unittest
from copy import deepcopy
from fede_m1_liquidity_poi_review390 import build,read,PUBLIC,OBS,validate_observations
class Liquidity390Tests(unittest.TestCase):
    def test_exact_report(self):
        r=build()
        self.assertEqual(r,read(PUBLIC))
        self.assertEqual((r["frame_count"],r["distinct_market_dates"],r["schematic_count"]),(12,2,1))
        self.assertFalse(r["source_poi_ranking_confirmed"])
    def test_reject_invented_reference(self):
        rows=deepcopy(OBS);rows[1]["source_poi_id"]="assumed"
        with self.assertRaises(ValueError):validate_observations(rows)
    def test_reject_schematic_date_or_missing_frame(self):
        rows=deepcopy(OBS);rows[0]["market_date"]="2026-08-21"
        with self.assertRaises(ValueError):validate_observations(rows)
        rows=deepcopy(OBS);rows[1]["frame_seconds"].pop()
        with self.assertRaises(ValueError):validate_observations(rows)
