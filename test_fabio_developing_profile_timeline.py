import unittest
import json
import pandas as pd
from fabio_developing_profile_timeline import timeline, OUTPUT
from fabio_layered_context import OUT


class DevelopingTimelineTests(unittest.TestCase):
    def fixture(self):
        return pd.DataFrame(dict(ts=pd.date_range("2026-11-09 14:30",periods=16,freq="min",tz="UTC"),
            price=[100+i*.25 for i in range(16)],volume=[3]*16,bid_sz=[1]*16,
            ask_sz=[2]*16,trade_count=[1]*16,symbol=["NQZ6"]*16))

    def test_prefix_invariance(self):
        raw=self.fixture()
        full=timeline(raw,"2026-11-09T14:45:00Z")
        first=timeline(raw,"2026-11-09T14:40:00Z")
        pd.testing.assert_frame_equal(first,full.iloc[:2].reset_index(drop=True))
        self.assertEqual(full.session_volume.tolist(),[15,30,45])
        self.assertEqual(full.session_delta.tolist(),[5,10,15])
        self.assertFalse(full.eligible_for_trade_signal.any())

    def test_gap_and_partial_rejected(self):
        with self.assertRaisesRegex(ValueError,"coverage"):
            timeline(self.fixture().drop(3),"2026-11-09T14:45:00Z")
        with self.assertRaisesRegex(ValueError,"boundary"):
            timeline(self.fixture(),"2026-11-09T14:42:00Z")

    def test_es_profile_measurement_is_supported_without_changing_strategy_scope(self):
        raw=self.fixture()
        raw["symbol"]="ESZ6"
        rows=timeline(raw,"2026-11-09T14:45:00Z")
        self.assertEqual(rows.symbol.unique().tolist(),["ESZ6"])
        self.assertEqual(len(rows),3)
        self.assertTrue((rows.manual_bias=="").all())
        self.assertTrue((rows.manual_regime=="").all())
        self.assertFalse(rows.eligible_for_trade_signal.any())

    def test_mixed_index_contracts_are_rejected(self):
        raw=self.fixture()
        raw.loc[raw.index[-2],"symbol"]="ESZ6"
        with self.assertRaisesRegex(ValueError,"single NQ or ES index contract"):
            timeline(raw,"2026-11-09T14:45:00Z")

    def test_real_timeline_matches_independent_snapshot(self):
        rows=pd.read_csv(OUTPUT,keep_default_na=False)
        snap=json.loads(OUT.read_text(encoding="utf-8"))["direction"]["developing_cash_profile"]
        row=rows.loc[rows.decision_et.str.contains("T10:00:00")].iloc[0]
        for k in ("volume","delta","poc","val","vah","vwap"):
            self.assertAlmostEqual(row["session_"+k],snap[k])
        self.assertEqual(len(rows),78)
        self.assertTrue((rows.manual_bias=="").all())
        self.assertTrue((rows.manual_regime=="").all())
        self.assertFalse(rows.eligible_for_trade_signal.any())
