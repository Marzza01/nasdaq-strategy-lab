import unittest
import pandas as pd
from fabio_effort_forward_study import build_event_study, summarize_study, event_counts_by_group

class FabioEffortForwardStudyTests(unittest.TestCase):
 def candles(self):
  return pd.DataFrame([
   {'bucket_end_et':'2026-11-09T09:33:00-05:00','timeframe_minutes':3,'complete_minute_coverage':True,'close':100.0,'delta_direction':1,'price_direction':-1,'aggression_progress_alignment':-1,'aggression_rejected':True,'aggression_without_progress':False},
   {'bucket_end_et':'2026-11-09T09:36:00-05:00','timeframe_minutes':3,'complete_minute_coverage':True,'close':101.0,'delta_direction':-1,'price_direction':-1,'aggression_progress_alignment':1,'aggression_rejected':False,'aggression_without_progress':False},
  ])
 def minutes(self):
  ts=pd.date_range('2026-11-09T14:33:00Z',periods=5,freq='min')
  return pd.DataFrame({'ts':ts,'close':[101.0,101.5,102.0,100.5,100.0]})
 def test_rejected_flow_keeps_delta_and_price_directions_separate(self):
  result=build_event_study(self.candles().iloc[:1],self.minutes(),horizons=(1,))
  row=result.iloc[0]
  self.assertEqual(row.outcome_group,'rejected_aggression')
  self.assertEqual(row.forward_return_points,1.0)
  self.assertEqual(row.return_in_delta_direction_points,1.0)
  self.assertEqual(row.return_in_price_direction_points,-1.0)
 def test_forward_horizon_uses_close_of_first_minute_bar_at_availability(self):
  result=build_event_study(self.candles().iloc[:1],self.minutes(),horizons=(1,3))
  self.assertEqual(result.iloc[0].future_bar_close,101.0)
  self.assertEqual(result.iloc[1].future_bar_close,102.0)
 def test_missing_future_minute_is_explicit(self):
  result=build_event_study(self.candles().iloc[:1],self.minutes().iloc[:1],horizons=(5,))
  self.assertFalse(bool(result.iloc[0].future_bar_available))
  self.assertEqual(result.iloc[0].missing_reason,'missing_future_minute')
 def test_incomplete_orderflow_candles_are_excluded(self):
  c=self.candles();c['complete_minute_coverage']=False
  self.assertTrue(build_event_study(c,self.minutes(),horizons=(1,)).empty)

 def test_duplicate_minute_bars_are_rejected(self):
  minutes=pd.concat([self.minutes(),self.minutes().iloc[[0]]],ignore_index=True)
  with self.assertRaisesRegex(ValueError,'duplicate minute-bar timestamps'):
   build_event_study(self.candles().iloc[:1],minutes,horizons=(1,))


 def test_event_counts_are_unique_candles_not_horizon_rows(self):
  study=build_event_study(self.candles(),self.minutes(),horizons=(1,3,5))
  counts=event_counts_by_group(study)
  self.assertEqual(counts['3']['rejected_aggression'],1)
  self.assertEqual(counts['3']['aligned_progress'],1)
  self.assertEqual(counts['3']['aggression_without_close_progress'],0)

 def test_summary_does_not_treat_events_as_trade_pnl(self):
  study=build_event_study(self.candles(),self.minutes(),horizons=(1,))
  summary=summarize_study(study)
  self.assertIn('mean_return_in_delta_direction_points',summary.columns)
  self.assertEqual(int(summary.events.sum()),2)

if __name__=='__main__':unittest.main()
