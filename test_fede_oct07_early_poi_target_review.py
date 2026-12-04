import json
import unittest
import pandas as pd
from fede_oct07_early_poi_target_review import build,OUT

class EarlyReviewTests(unittest.TestCase):
    def test_variants_share_poi_but_not_trades(self):
        rows=json.loads(OUT.read_text())
        self.assertEqual([r["variant"]["tf"] for r in rows],[1,2,3])
        for r in rows:
            self.assertEqual(len(r["qualifying_poi_geometry"]),1)
            z=r["qualifying_poi_geometry"][0]
            self.assertEqual((z["lower"],z["upper"],z["prior_touch_minutes"]),(31269,31298.5,35))
            self.assertLess(pd.Timestamp(z["first_later_directional_exit_close_et"]),pd.Timestamp(r["variant"]["available_et"]))
            self.assertFalse(r["eligible_for_backtest"])
            self.assertIsNone(r["manual_model"])
    def test_targets_and_path_do_not_imply_clear_target(self):
        for r in json.loads(OUT.read_text()):
            for t in r["targets"].values():
                self.assertEqual(len(t["levels"]),1)
                self.assertEqual(t["levels"][0]["target_proxy_price"],30356.5)
                self.assertEqual(t["nearest_path"],[0]*6)
            self.assertIsNone(r["manual_target"])
    def test_rejects_future_context(self):
        with self.assertRaises(ValueError):
            build(None,{"start":"2026-10-07T09:30:00-04:00"},dict(trading_date="2026-10-07",window="ny_am_0930_1100",context_available_at="2026-10-07T10:28:00-04:00"))
