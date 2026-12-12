import unittest
import pandas as pd
from fede_october_native_data414 import buckets,regroup15,compare,coverage
class IntakeTests(unittest.TestCase):
    def test_equal_timestamp_order_and_boundary(self):
        a=pd.Timestamp("2026-11-09T14:30:00Z");b=a+pd.Timedelta(seconds=30)
        f=pd.DataFrame(dict(ts=[a,a,a+pd.Timedelta(seconds=15),b],price=[100.,101.,102.,103.],
            volume=[1]*4,bid_sz=[1]*4,ask_sz=[0]*4,trade_count=[1]*4,symbol=["MNQZ6"]*4,exchange=["CME"]*4))
        f['ts']=f.ts.astype('datetime64[ns, UTC]')
        bars=buckets(f,15,a,b)
        self.assertEqual(list(bars.close),[101.,102.])
        self.assertEqual(list(bars.open),[100.,102.])
        self.assertEqual(compare(regroup15(bars,30),buckets(f,30,a,b))["mismatches"],dict.fromkeys(["open","high","low","close","volume","trade_count"],0))
        with self.assertRaises(ValueError):buckets(f,15,a+pd.Timedelta(seconds=1),b)
    def test_missing_not_filled(self):
        a=pd.Timestamp("2026-11-09T14:30:00Z");b=a+pd.Timedelta(seconds=30)
        f=pd.DataFrame(dict(ts=[a],price=[100.],volume=[1],bid_sz=[1],ask_sz=[0],trade_count=[1],symbol=["MNQZ6"],exchange=["CME"]))
        f['ts']=f.ts.astype('datetime64[ns, UTC]')
        bars=buckets(f,15,a,b)
        self.assertEqual(coverage(bars,a,b,15)["missing"],1)
        self.assertEqual(len(regroup15(bars,30)),0)

    def test_actual_sample_reproduction(self):
        import json
        from fede_october_native_data414 import build,PUBLIC
        r=build()
        self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual(r["november_sample"]["coverage_15s"]["present"],300)
        self.assertEqual(r["november_sample"]["observed_trade_rows"],683843)
        for name,value in r["november_sample"].items():
            if "_vs_" in name:
                self.assertEqual(value["left_only"]+value["right_only"],0)
                self.assertTrue(all(n==0 for n in value["mismatches"].values()))
        self.assertFalse(r["october_example"]["native_15s_available"])
        self.assertFalse(r["provider_authenticated"])
