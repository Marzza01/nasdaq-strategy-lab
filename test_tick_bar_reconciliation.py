import unittest
import pandas as pd
from tick_bar_reconciliation import aggregate_ticks, reconcile

class TickBarReconciliationTests(unittest.TestCase):
    def fixture(self):
        ticks = pd.DataFrame([
            {'ts':'2026-11-09T14:30:00.1Z','price':100.0,'volume':2,'trade_count':1},
            {'ts':'2026-11-09T14:30:10Z','price':100.25,'volume':3,'trade_count':1},
            {'ts':'2026-11-09T14:31:00Z','price':99.75,'volume':4,'trade_count':2},
        ])
        return ticks, aggregate_ticks(ticks)

    def test_exact_ohlcv_and_trade_count_reconciliation(self):
        ticks,bars=self.fixture()
        result=reconcile(ticks,bars)
        self.assertEqual(result['status'],'pass')
        self.assertEqual(result['reconstructed_minutes'],2)
        self.assertTrue(all(v==0 for v in result['field_mismatches'].values()))

    def test_detects_wrong_close_and_volume(self):
        ticks,bars=self.fixture()
        bars.loc[0,'close']=101.0;bars.loc[1,'volume']=99
        result=reconcile(ticks,bars)
        self.assertEqual(result['status'],'fail')
        self.assertEqual(result['field_mismatches']['close'],1)
        self.assertEqual(result['field_mismatches']['volume'],1)

    def test_detects_missing_and_extra_minutes(self):
        ticks,bars=self.fixture()
        altered=pd.concat([bars.iloc[:1],pd.DataFrame([{'ts':pd.Timestamp('2026-11-09T14:32:00Z'),'open':1,'high':1,'low':1,'close':1,'volume':1,'trade_count':1}])],ignore_index=True)
        result=reconcile(ticks,altered)
        self.assertEqual(result['missing_bars'],1)
        self.assertEqual(result['extra_bars'],1)
        self.assertEqual(result['status'],'fail')

    def test_rejects_duplicate_bars(self):
        ticks,bars=self.fixture()
        with self.assertRaisesRegex(ValueError,'duplicate'):
            reconcile(ticks,pd.concat([bars,bars.iloc[[0]]],ignore_index=True))

    def test_rejects_unordered_ticks(self):
        ticks,bars=self.fixture()
        with self.assertRaisesRegex(ValueError,'not ordered'):
            aggregate_ticks(ticks.iloc[::-1])

if __name__=='__main__': unittest.main()
