import unittest
import pandas as pd
from fabio_orderflow_features import build_orderflow_candles

class FabioOrderflowCausalityTests(unittest.TestCase):
    def base(self):
        return pd.DataFrame([
            {'ts':f'2026-11-09T14:{30+i:02d}:01Z','price':100+i*.25,'volume':5+i,
             'bid_sz':2,'ask_sz':3+i,'trade_count':1,'symbol':'NQZ6'}
            for i in range(6)
        ])

    def test_future_ticks_do_not_rewrite_closed_prior_candles(self):
        earlier=self.base()
        extended=pd.concat([earlier,pd.DataFrame([
            {'ts':f'2026-11-09T14:{36+i:02d}:01Z','price':110+i*.25,'volume':20,
             'bid_sz':1,'ask_sz':19,'trade_count':1,'symbol':'NQZ6'} for i in range(3)
        ])],ignore_index=True)
        a=build_orderflow_candles(earlier,3)
        b=build_orderflow_candles(extended,3)
        cols=['bucket_start_et','open','high','low','close','volume','bid_executed_volume',
              'ask_executed_volume','delta','poc','val','vah','value_area_shift_consensus']
        pd.testing.assert_frame_equal(a[cols].reset_index(drop=True),b[cols].iloc[:len(a)].reset_index(drop=True))

    def test_delta_and_volume_are_conserved_across_aggregated_bars(self):
        raw=self.base();out=build_orderflow_candles(raw,3)
        self.assertEqual(int(out.volume.sum()),int(raw.volume.sum()))
        self.assertEqual(int(out.bid_executed_volume.sum()),int(raw.bid_sz.sum()))
        self.assertEqual(int(out.ask_executed_volume.sum()),int(raw.ask_sz.sum()))
        self.assertEqual(int(out.delta.sum()),int(raw.ask_sz.sum()-raw.bid_sz.sum()))

if __name__=='__main__': unittest.main()
