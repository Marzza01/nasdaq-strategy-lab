import unittest
import pandas as pd
from fabio_anchored_profiles import prepare,anchored_profile,tape_seconds
class AnchorTests(unittest.TestCase):
    def fixture(self):
        return prepare(pd.DataFrame(dict(ts=pd.to_datetime(["2026-11-09T14:30:00Z","2026-11-09T14:30:01Z","2026-11-09T14:31:00Z"]),price=[100.,100.5,100.25],volume=[2,3,9],bid_sz=[2,0,9],ask_sz=[0,3,0],trade_count=[1,1,1],symbol=["NQZ6"]*3)))
    def test_closed_anchor_excludes_future(self):
        x=self.fixture()
        a,b="2026-11-09T14:30:00Z","2026-11-09T14:31:00Z"
        p,s=anchored_profile(x,a,b,b)
        self.assertEqual(s["volume"],5); self.assertEqual(s["delta"],1)
        self.assertEqual(s["poc"],100.5)
        self.assertEqual(s["buy_delta_peak_price"],100.5)
        self.assertEqual(s["buy_delta_peak"],3)
        self.assertEqual(s["sell_delta_peak_price"],100.0)
        self.assertEqual(s["sell_delta_peak"],-2)
        pd.testing.assert_frame_equal(p,anchored_profile(x.iloc[:2],a,b,b)[0])
        self.assertTrue(p.loc[p.price==100.25,"local_volume_minimum"].item())
    def test_future_anchor_rejected(self):
        with self.assertRaises(ValueError):
            anchored_profile(self.fixture(),"2026-11-09T14:30:00Z","2026-11-09T14:32:00Z","2026-11-09T14:31:00Z")
    def test_tape_signed(self):
        t=tape_seconds(self.fixture())
        self.assertEqual(t.delta.tolist(),[-2,3,-9])
        self.assertEqual(t.volume.sum(),14)

