import unittest
import pandas as pd
from fabio_event_dependence_audit import select_non_overlapping_events,_series_stats,_group_summary

class FabioEventDependenceAuditTests(unittest.TestCase):
    def test_nonoverlap_selection_respects_horizon_and_keeps_order(self):
        frame=pd.DataFrame({"event_time":pd.to_datetime([
            "2026-11-09T14:30:00-05:00","2026-11-09T14:33:00-05:00",
            "2026-11-09T14:35:00-05:00","2026-11-09T14:40:00-05:00",
            "2026-11-09T14:50:00-05:00"],utc=True),"id":[1,2,3,4,5]})
        selected=select_non_overlapping_events(frame,5)
        self.assertEqual(selected.id.tolist(),[1,3,4,5])

    def test_nonoverlap_empty_and_invalid_horizon(self):
        self.assertTrue(select_non_overlapping_events(pd.DataFrame(),5).empty)
        with self.assertRaisesRegex(ValueError,"positive integer"):
            select_non_overlapping_events(pd.DataFrame(),0)

    def test_robust_stats_include_median_and_trimmed_mean(self):
        result=_series_stats(pd.Series([1,2,3,4,100]))
        self.assertEqual(result["n"],5)
        self.assertEqual(result["median"],3)
        self.assertEqual(result["q10"],1.4)
        self.assertEqual(result["q90"],61.6)
        self.assertLess(result["trimmed_mean_10pct"],result["mean"])

    def test_group_summary_drops_missing_outcomes_and_reports_block_concentration(self):
        frame=pd.DataFrame({
            "timeframe_minutes":[3,3,3,3],
            "horizon_minutes":[5,5,5,5],
            "bucket_end_et":["2026-11-09T09:30:00-05:00","2026-11-09T09:33:00-05:00",
                "2026-11-09T10:00:00-05:00","2026-11-09T10:30:00-05:00"],
            "future_bar_start_et":["2026-11-09T09:34:00-05:00","2026-11-09T09:37:00-05:00",
                "2026-11-09T10:04:00-05:00","2026-11-09T10:34:00-05:00"],
            "outcome_group":["rejected","rejected","rejected","rejected"],
            "return":[1.0,2.0,-1.0,None],"aligned":[1.0,2.0,-1.0,None],
            "available":[True,True,True,False]})
        rows=_group_summary(frame,"test","outcome_group","return","aligned","available")
        self.assertEqual(len(rows),1)
        self.assertEqual(rows[0]["events_in_source"],4)
        self.assertEqual(rows[0]["events_with_outcome"],3)
        self.assertEqual(rows[0]["independent_nonoverlap_events"],2)
        self.assertEqual(rows[0]["active_30m_blocks"],2)
        self.assertAlmostEqual(rows[0]["largest_30m_block_share"],2/3,places=3)

    def test_extreme_minute_window_is_excluded_only_from_sensitivity_metrics(self):
        frame=pd.DataFrame({
            "timeframe_minutes":[3,3,3],"horizon_minutes":[5,5,5],
            "bucket_end_et":["2026-11-09T09:30:00-05:00","2026-11-09T09:33:00-05:00",
                "2026-11-09T09:36:00-05:00"],
            "future_bar_start_et":["2026-11-09T09:34:00-05:00","2026-11-09T09:38:00-05:00",
                "2026-11-09T09:41:00-05:00"],
            "outcome_group":["rejected"]*3,"return":[1.0,20.0,30.0],
            "aligned":[1.0,20.0,30.0],"available":[True]*3})
        shock=(pd.Timestamp("2026-11-09T09:37:00-05:00"),)
        row=_group_summary(frame,"test","outcome_group","return","aligned","available",shock)[0]
        self.assertEqual(row["events_overlapping_extreme_minute"],2)
        self.assertEqual(row["events_after_extreme_window_exclusion"],1)
        self.assertEqual(row["primary_mean_excluding_extreme_window"],1.0)
        self.assertEqual(row["primary_mean"],17.0)

    def test_group_summary_rejects_naive_timestamps(self):
        frame=pd.DataFrame({
            "timeframe_minutes":[3],"horizon_minutes":[1],"bucket_end_et":["2026-11-09 09:30:00"],
            "future_bar_start_et":["2026-11-09 09:30:00"],"outcome_group":["x"],"return":[1.0],"aligned":[1.0],"available":[True]})
        with self.assertRaisesRegex(ValueError,"timezone-aware"):
            _group_summary(frame,"test","outcome_group","return","aligned","available")

if __name__=="__main__":unittest.main()
