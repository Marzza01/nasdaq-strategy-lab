import unittest,json,hashlib
from pathlib import Path
from fede_protected_swing_data_readiness477 import build,PUBLIC,SNAPSHOT_OUT,HTF_OUT
class DataReadiness477Tests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.r,cls.snap,cls.htf=build()
 def test_all_six_sessions_have_common_1380_minutes(self):
  self.assertEqual(self.r["coverage"]["cases"],6)
  self.assertEqual(self.r["coverage"]["full_1380_minute_common_sessions"],6)
  self.assertEqual(self.r["coverage"]["common_1m_rows_across_target_dates"],8280)
  self.assertTrue(self.r["coverage"]["no_missing_or_irregular_1m_timestamps"])
  self.assertTrue(self.r["coverage"]["raw_symbol_rows_complete_for_all_cases"])
 def test_all_event_cutoffs_use_last_completed_minute(self):
  self.assertEqual(self.r["outputs"]["snapshot_rows"],18)
  import pandas as pd,io
  d=pd.read_csv(io.BytesIO(self.snap))
  self.assertTrue(d["asof_bar_is_last_completed_minute"].all())
  for _,x in d.iterrows():
   self.assertEqual(pd.Timestamp(x["bar_available_at_et"]),pd.Timestamp(x["cutoff_et"]))
   self.assertEqual(pd.Timestamp(x["bar_start_et"])+pd.Timedelta(minutes=1),pd.Timestamp(x["cutoff_et"]))
 def test_raw_nq_es_match_common_and_mnq_is_timestamp_common(self):
  import pandas as pd,io
  d=pd.read_csv(io.BytesIO(self.snap))
  self.assertTrue(d["NQ_raw_matches_common"].all())
  self.assertTrue(d["ES_raw_matches_common"].all())
  self.assertTrue(d["MNQ_timestamp_common"].all())
  self.assertTrue(self.r["coverage"]["raw_symbol_rows_complete_for_all_cases"])
 def test_htf_complete_and_aligned_by_decision(self):
  import pandas as pd,io
  d=pd.read_csv(io.BytesIO(self.htf))
  self.assertEqual(len(d),54)
  self.assertTrue(d["last_completed_bar_available_by_decision"].all())
  self.assertTrue((d["complete_bars"]==d["total_bars"]).all())
  self.assertTrue(self.r["coverage"]["htf_bucket_boundaries_aligned_across_mnq_nq_es"])
  self.assertEqual(self.r["coverage"]["prewindow_context_complete_cases"],6)
 def test_prewindow_context_is_not_methodology_adjudication(self):
  self.assertEqual(self.r["coverage"]["prewindow_methodology_flags_populated"],0)
  self.assertTrue(all(x["prewindow_context_status"]=="complete" for x in self.r["cases"]))
  self.assertTrue(all(x["prewindow_methodology_flags_populated"]==[] for x in self.r["cases"]))
 def test_source_provenance_and_limits(self):
  s=self.r["source"]
  self.assertIn("MultiAlphas",s["provider"])
  self.assertIn("bar start",s["timestamp_convention"])
  self.assertIn("18:00",s["htf_bar_anchor"])
  self.assertEqual(s["expected_full_session_minutes"],1380)
  self.assertTrue(any("aggressor-side" in x for x in s["limitations"]))
 def test_no_smt_or_trade_promotion(self):
  self.assertFalse(self.r["source_selector_certified"])
  self.assertEqual(self.r["protected_swings_selected"],0)
  self.assertEqual(self.r["smt_adjudications"],0)
  self.assertEqual(self.r["trade_signals"],0)
  self.assertEqual(self.r["backtest_trades"],0)
  self.assertEqual(self.r["live_orders"],0)
  self.assertFalse(self.r["raw_price_values_published"])
 def test_output_hashes_and_determinism(self):
  self.assertEqual(hashlib.sha256(self.snap).hexdigest(),self.r["outputs"]["snapshot_csv_sha256"])
  self.assertEqual(hashlib.sha256(self.htf).hexdigest(),self.r["outputs"]["htf_csv_sha256"])
  r=json.loads(PUBLIC.read_text(encoding="utf-8"))
  self.assertEqual(r["section"],477)
  self.assertEqual(r["outputs"]["snapshot_csv_sha256"],self.r["outputs"]["snapshot_csv_sha256"])
if __name__=="__main__":unittest.main()
