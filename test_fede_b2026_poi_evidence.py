import unittest
import pandas as pd

from fede_2026_ifvg import FVG, detect_fvgs
from fede_b2026_poi_evidence import contact_evidence, completed_candles, select_history


class PoiEvidenceTests(unittest.TestCase):
    def setUp(self):
        ix = pd.date_range("2026-06-02 18:00", periods=8, freq="min", tz="America/New_York")
        self.minute = pd.DataFrame(
            [(110,112,108,110),(110,111,108,109),(109,110,106,109),
             (109,110,103,106),(106,108,103,105),(105,109,104,108),
             (108,110,107,109),(109,110,90,91)],
            index=ix,columns=["open","high","low","close"])
        self.minute["trading_date"] = "2026-06-03"
        self.zone = FVG(2,1,100,105,1)
        self.pen = ix[4]
        self.reclaim = ix[5]
        self.cutoff = ix[7]
        self.available = ix[3]

    def measure(self, minute=None, available=None):
        minute = self.minute if minute is None else minute
        available = self.available if available is None else available
        return contact_evidence(self.zone, available, minute, minute, 1,
                                self.pen, self.reclaim, self.cutoff)

    def test_contact_in_penetration_bar_and_later_exit(self):
        r = self.measure()
        self.assertTrue(r["formed_before_penetration_bar"])
        self.assertEqual(r["contact_phase"], "penetration_bar")
        self.assertEqual(r["first_contact_available_et"], self.pen.isoformat())
        self.assertEqual(r["first_later_directional_exit_close_et"], self.minute.index[6].isoformat())
        self.assertFalse(r["prior_far_edge_reached"])

    def test_opposite_close_on_contact_bar_is_recorded(self):
        data = self.minute.copy()
        data.loc[data.index[3],["low","close"]] = [98,99]
        r = self.measure(data)
        self.assertEqual(r["first_opposite_close_from_contact_et"], self.pen.isoformat())
        self.assertTrue(r["first_later_directional_exit_close_et"])

    def test_future_minute_does_not_change_contact(self):
        self.assertEqual(self.measure(), self.measure(self.minute.iloc[:-1]))

    def test_no_contact_before_formation(self):
        self.assertIsNone(self.measure(available=self.minute.index[6]))

    def test_prior_far_edge_and_tf_body_close_are_distinct(self):
        data = self.minute.copy()
        data.loc[data.index[2],["low","close"]] = [99,101]
        r = self.measure(data, data.index[1])
        self.assertTrue(r["prior_far_edge_reached"])
        self.assertFalse(r["prior_tf_body_close_beyond"])
        data.loc[data.index[2],"close"] = 99
        self.assertTrue(self.measure(data, data.index[1])["prior_tf_body_close_beyond"])

    def test_aggregation_excludes_partial_bucket(self):
        bars = completed_candles(self.minute.iloc[:7], 5)
        self.assertEqual(len(bars),1)
        self.assertEqual(bars.iloc[0].low,103)

    def test_current_session_missing_minute_rejected(self):
        with self.assertRaisesRegex(ValueError,"incomplete"):
            select_history(self.minute.drop(self.minute.index[2]),"2026-06-03",self.cutoff)

    def test_session_cutoff_is_exclusive(self):
        data, dates = select_history(self.minute,"2026-06-03",self.cutoff)
        self.assertEqual(len(data),7)
        self.assertEqual(dates,["2026-06-03"])

    def test_aggregation_rejects_missing_duplicate_or_unordered_minutes(self):
        for tf in (5, 15, 60, 240):
            idx = pd.date_range("2026-06-02 18:00", periods=2*tf+2, freq="min", tz="America/New_York")
            frame = pd.DataFrame({"open": 100, "high": 102, "low": 98, "close": 101,
                                  "trading_date": "2026-06-03"}, index=idx)
            cases = {"internal_gap": frame.drop(idx[1]),
                     "tail_gap": frame.drop(idx[-2]),
                     "duplicate": pd.concat([frame.iloc[:1], frame]),
                     "unordered": frame.iloc[[1, 0, *range(2, len(frame))]]}
            for name, candidate in cases.items():
                with self.subTest(timeframe=tf, case=name):
                    with self.assertRaisesRegex(ValueError, "observed minute sequence"):
                        completed_candles(candidate, tf)
            with self.subTest(timeframe=tf, case="valid_partial_tail"):
                self.assertEqual(len(completed_candles(frame, tf)), 2)

    def test_session_history_accepts_equivalent_aware_timezone_representations(self):
        from zoneinfo import ZoneInfo
        for day in ("2026-06-03", "2026-11-10"):
            start = pd.Timestamp(day, tz=ZoneInfo("America/New_York")) - pd.Timedelta(hours=6)
            ix = pd.date_range(start, periods=8, freq="min")
            for index_tz in ("America/New_York", ZoneInfo("America/New_York"), "UTC"):
                frame = pd.DataFrame({"trading_date": day}, index=ix.tz_convert(index_tz))
                for cutoff_tz in ("America/New_York", ZoneInfo("America/New_York"), "UTC"):
                    with self.subTest(day=day, index_tz=str(index_tz), cutoff_tz=str(cutoff_tz)):
                        cutoff = ix[7].tz_convert(cutoff_tz)
                        selected, dates = select_history(frame, day, cutoff)
                        pd.testing.assert_frame_equal(selected, frame.iloc[:7])
                        self.assertEqual(dates, [day])
                        with self.assertRaisesRegex(ValueError, "incomplete"):
                            select_history(frame.drop(frame.index[2]), day, cutoff)
