import unittest
import pandas as pd
from fabio_executed_footprint import build
class FootprintTest(unittest.TestCase):
    def fixture(self):
        return pd.DataFrame(dict(ts=pd.to_datetime(["2026-11-09T14:30:01Z","2026-11-09T14:30:02Z","2026-11-09T14:31:01Z"]),price=[100.,100.25,100.5],volume=[2,3,4],bid_sz=[2,0,1],ask_sz=[0,3,3],trade_count=[1,1,1],symbol=["NQZ6"]*3))
    def test_conservation_cvd_vwap(self):
        fp,b=build(self.fixture(),1)
        self.assertEqual(fp.volume.sum(),9)
        self.assertEqual(b.cvd.tolist(),[1,3])
        self.assertEqual(b.open.tolist(),[100.0,100.5])
        self.assertEqual(b.close.tolist(),[100.25,100.5])
        self.assertEqual(b.buy_delta_peak_price.iloc[0],100.25)
        self.assertEqual(b.buy_delta_peak.iloc[0],3)
        self.assertEqual(b.sell_delta_peak_price.iloc[0],100.0)
        self.assertEqual(b.sell_delta_peak.iloc[0],-2)
        self.assertAlmostEqual(b.vwap.iloc[-1],(200+300.75+402)/9)
    def test_prefix_causality(self):
        x=self.fixture()
        f1,b1=build(x.iloc[:2],1)
        f2,b2=build(x,1)
        pd.testing.assert_frame_equal(f1,f2.iloc[:len(f1)].reset_index(drop=True))
        pd.testing.assert_frame_equal(b1,b2.iloc[:len(b1)].reset_index(drop=True))
    def test_unsigned_input(self):
        x=self.fixture()
        for c in ("bid_sz","ask_sz","volume","trade_count"): x[c]=x[c].astype("uint32")
        f,b=build(x,1)
        self.assertEqual(f.delta.tolist(),[-2,3,2])
        self.assertEqual(b.cvd.tolist(),[1,3])
        self.assertEqual(b.open.tolist(),[100.0,100.5])
        self.assertEqual(b.close.tolist(),[100.25,100.5])
        self.assertEqual(b.buy_delta_peak_price.iloc[0],100.25)
        self.assertEqual(b.buy_delta_peak.iloc[0],3)
        self.assertEqual(b.sell_delta_peak_price.iloc[0],100.0)
        self.assertEqual(b.sell_delta_peak.iloc[0],-2)
    def test_invalid_side_volume(self):
        x=self.fixture(); x.loc[0,"ask_sz"]=1
        with self.assertRaises(ValueError): build(x,1)


