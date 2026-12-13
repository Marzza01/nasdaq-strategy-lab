import unittest,json
from copy import deepcopy
from fede_august_management_market453 import review,fixture,build,PUBLIC,MIN
class MarketManagementTests(unittest.TestCase):
    def test_boundaries_and_dual_touch(self):
        r=review(**fixture())
        self.assertEqual(r["boundary_minutes"],3)
        self.assertEqual(r["both_stop_and_target_minutes"],1)
        self.assertEqual(r["observations"][2]["active_stop_ticks"],400)
        self.assertFalse(r["intrabar_order_resolved"])
        self.assertEqual(r["claim_range_conflicts"],[])
    def test_price_outside_range(self):
        q=fixture();q["position_request"]["exit_fills"][0]["price"]=90
        r=review(**q);self.assertEqual(r["claim_range_conflicts"],["exit_fill_1"])
    def test_request_not_ack(self):
        q=fixture();del q["position_request"]["events"]["amendment_acknowledged"]
        r=review(**q);self.assertEqual(r["observations"][2]["active_stop_ticks"],380)
        self.assertEqual(r["boundary_minutes"],2)
    def test_incomplete_prefix(self):
        q=fixture();q["bars"]=q["bars"][:-1]
        with self.assertRaises(ValueError):review(**q)
    def test_replay(self):
        r=build();self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        for x in r["original_example_market_only"].values():
            self.assertIsNotNone(x["intermediate_first_completed_minute"])
            self.assertGreater(x["final_first_completed_minute"],x["intermediate_first_completed_minute"])
            self.assertIsNone(x["actual_stop_amendment"])
