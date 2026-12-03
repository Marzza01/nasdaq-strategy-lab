import json
import unittest
import pandas as pd
from fabio_layered_context import context, OUT


class LayeredContextTests(unittest.TestCase):
    def fixture(self):
        return pd.DataFrame(dict(ts=pd.date_range("2026-11-09 14:30",periods=11,freq="min",tz="UTC"),
            price=[100+i*.25 for i in range(11)],volume=[3]*11,bid_sz=[1]*11,
            ask_sz=[2]*11,trade_count=[1]*11,symbol=["NQZ6"]*11))

    def run_context(self,x):
        return context(x,"2026-11-09T14:30:00Z","2026-11-09T14:35:00Z","2026-11-09T14:40:00Z")

    def test_future_print_excluded_and_conservation(self):
        raw=self.fixture()
        a=self.run_context(raw)
        self.assertEqual(a,self.run_context(raw.iloc[:-1]))
        self.assertEqual(a["direction"]["developing_cash_profile"]["volume"],30)
        self.assertEqual(a["location"]["explicit_interval_profile"]["volume"],15)
        self.assertEqual(a["aggression"]["executed_volume"],15)
        self.assertEqual(a["aggression"]["executed_delta"],5)

    def test_missing_minute_blocks(self):
        with self.assertRaisesRegex(ValueError,"coverage"):
            self.run_context(self.fixture().drop(3))

    def test_future_anchor_blocks(self):
        with self.assertRaisesRegex(ValueError,"closed intraday"):
            context(self.fixture(),"2026-11-09T14:30:00Z","2026-11-09T14:41:00Z","2026-11-09T14:40:00Z")

    def test_es_not_pooled(self):
        with self.assertRaisesRegex(ValueError,"NQ only"):
            self.run_context(self.fixture().assign(symbol="ESZ6"))

    def test_no_invented_labels(self):
        a=self.run_context(self.fixture())
        self.assertIsNone(a["direction"]["ivb"])
        self.assertIsNone(a["direction"]["daily_bias"])
        self.assertIsNone(a["aggression"]["nasdaq_effort"])
        self.assertIsNone(a["aggression"]["big_trades"])
        self.assertIsNone(a["model"])
        self.assertFalse(a["eligible_for_pnl_backtest"])
        self.assertFalse(a["trade_signal_generated"])

    def test_real_sample_archived(self):
        a=json.loads(OUT.read_text(encoding="utf-8"))
        self.assertEqual(a["symbol"],"NQZ6")
        self.assertEqual(a["direction"]["developing_cash_profile"]["volume"],104312)
        self.assertEqual(a["aggression"]["executed_volume"],12573)
        self.assertEqual(a["aggression"]["executed_delta"],149)
        self.assertIsNone(a["entry"])
