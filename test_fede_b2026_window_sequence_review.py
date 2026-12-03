import json
import unittest
import pandas as pd
from types import SimpleNamespace
from fede_b2026_window_sequence_review import OUT, earlier_candidates, window_history
import test_fede_b2026_chart_review_v2 as chart_tests


class WindowSequenceReviewTests(unittest.TestCase):
    def test_prior_archive_excludes_simultaneous_and_future(self):
        event = SimpleNamespace(trading_date="2026-10-07", window="ny_am_0930_1100")
        rows = []
        for i, time in enumerate(["09:29","09:30","09:31","10:05","10:06"]):
            rows.append(dict(event_id=str(i), trading_date=event.trading_date, window=event.window,
                ifvg_available_at=f"2026-10-07T{time}:00-04:00", candidate_timeframe_minutes=1,
                level_name="prev_day_high",level_price=100,sweep_available_at="",inversion_close=99,
                visual_review_priority="standard_review"))
        selected=earlier_candidates(pd.DataFrame(rows), event,
            pd.Timestamp("2026-10-07T09:30:00-04:00"),pd.Timestamp("2026-10-07T10:05:00-04:00"))
        self.assertEqual([x["event_id"] for x in selected],["1","2"])

    def fixture(self):
        event, _, chronology = chart_tests.ChartReviewV2Tests().fixture()
        bars = pd.DataFrame({"timestamp_local":pd.date_range("2026-06-03 09:30",periods=13,freq="min",tz="America/New_York"),
                            "close":event.inversion_close})
        return event, bars, chronology

    def test_history_includes_open_and_excludes_decision_start(self):
        event, bars, chrono = self.fixture()
        start, cutoff, chosen=window_history(bars,event,chrono)
        self.assertEqual(len(chosen),12)
        self.assertEqual(chosen.timestamp_local.iloc[0],start)
        self.assertLess(chosen.timestamp_local.iloc[-1],cutoff)

    def test_gap_rejected(self):
        event, bars, chrono = self.fixture()
        with self.assertRaisesRegex(ValueError,"incomplete"):
            window_history(bars.drop(3),event,chrono)

    def test_generated_archive_preserves_earlier_standard_candidate(self):
        rows=json.loads((OUT/"evidence.json").read_text(encoding="utf-8"))
        self.assertEqual(len(rows),7)
        sep=[r for r in rows if r["event_id"].startswith("2026-09-25")]
        self.assertEqual([len(r["earlier_archived_candidates"]) for r in sep],[1,2])
        self.assertEqual(sep[0]["earlier_archived_candidates"][0]["ifvg_available_at"],"2026-09-25T09:31:00-04:00")
        self.assertTrue(all(not r["eligible_for_backtest"] and not r["eligible_for_trade_signal"] for r in rows))
        self.assertEqual((OUT/"index.html").read_text(encoding="utf-8").count("<article>"),6)

    def test_charts_exist_and_only_primary_embedded(self):
        import re
        page=(OUT/"index.html").read_text(encoding="utf-8")
        self.assertNotIn("2026-09-25_ny_am_0930_1100_prev_day_high_15m_64.svg",page)
        for name in re.findall(r'<img src="([^"]+)"',page):
            self.assertTrue((OUT/name).is_file())
