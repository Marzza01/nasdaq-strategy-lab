import unittest
import pandas as pd
from fede_additional_timeframes import aggregate
class AdditionalTimeframesTest(unittest.TestCase):
    def fixture(self):
        return pd.DataFrame(dict(timestamp_utc=pd.date_range("2026-11-09 14:30",periods=6,freq="min",tz="UTC"),
            trading_date=["2026-11-09"]*6,open=[100,101,102,103,104,105],
            high=[101,102,103,104,105,106],low=[99,100,101,102,103,104],
            close=[101,102,103,104,105,106],volume=[1,2,3,4,5,6]))
    def test_ohlcv_and_time(self):
        x=self.fixture(); y=aggregate(x,3)
        self.assertEqual(y.volume.tolist(),[6,15])
        self.assertEqual(y.open.tolist(),[100,103])
        self.assertEqual(y.close.tolist(),[103,106])
        self.assertTrue(y.complete.all())
        self.assertEqual(y.bucket_end.iloc[0],x.timestamp_utc.iloc[3])
    def test_gap_not_filled(self):
        x=self.fixture().drop(index=1); y=aggregate(x,3)
        self.assertEqual(y.complete.tolist(),[False,True])
        self.assertEqual(y.bar_count.tolist(),[2,3])
    def test_completed_prefix_unchanged(self):
        x=self.fixture()
        pd.testing.assert_frame_equal(aggregate(x.iloc[:3],3),aggregate(x,3).iloc[:1].reset_index(drop=True))

