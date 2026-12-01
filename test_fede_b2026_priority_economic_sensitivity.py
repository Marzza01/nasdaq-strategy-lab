import unittest
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
import pandas as pd
from fede_b2026_bracket_replay import Bar
from fede_b2026_priority_economic_sensitivity import evaluate, summarize

class EconomicSensitivityTest(unittest.TestCase):
    def fixture(self):
        t = datetime(2026, 6, 3, 10, 59, tzinfo=ZoneInfo("America/New_York"))
        row = dict(event_id="e", sweep_group_id="g", trading_date="2026-06-03",
                   is_primary_review_variant=True, sweep_and_ifvg_same_window=True,
                   direction="long", ifvg_available_at_et=t.isoformat(),
                   next_minute_open_assumption=100,
                   original_fvg_creation_bar_extreme_stop_proxy=95,
                   ifvg_inversion_bar_extreme_stop_proxy=96,
                   primary_target_price=105, nearest_2x2_target_price=105,
                   nearest_1x1_target_price=float("nan"))
        return row, [Bar(t,100,106,99,104)]
    def test_cost_and_missing_target(self):
        row,bars=self.fixture()
        f=pd.DataFrame(evaluate(row,bars))
        self.assertEqual(len(f),12)
        self.assertEqual((f.status=="unavailable_target").sum(),4)
        self.assertEqual(set(f[f.cost_scenario=="base_hypothesis"].net_usd.dropna()),{7.0})
        self.assertEqual(set(f[f.cost_scenario=="stress_hypothesis"].net_usd.dropna()),{5.0})
        self.assertFalse(f.live_authorized.any())
    def test_duplicate_and_alternative(self):
        row,bars=self.fixture()
        a=evaluate(row,bars)
        alt=dict(row,event_id="alt",is_primary_review_variant=False)
        self.assertEqual(summarize(pd.DataFrame(a+evaluate(alt,bars))),summarize(pd.DataFrame(a)))
        with self.assertRaises(ValueError):
            summarize(pd.DataFrame(a+a))
    def test_wrong_open(self):
        row,bars=self.fixture()
        row["next_minute_open_assumption"]=99
        with self.assertRaises(ValueError):
            evaluate(row,bars)

if __name__=="__main__":
    unittest.main()

