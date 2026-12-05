import json
import unittest
import pandas as pd
from fede_htf_swing_review import swings, OUT


class HTFSwingReviewTests(unittest.TestCase):
    def fixture(self):
        ix=pd.date_range("2026-10-07 09:00",periods=5,freq="15min",tz="America/New_York")
        return pd.DataFrame(dict(high=[102,105,103,106,104],low=[98,99,97,100,99]),index=ix)

    def test_confirmation_requires_right_bar_close(self):
        b=self.fixture()
        self.assertEqual(swings(b,15,1,b.index[2])["high"],[])
        r=swings(b,15,1,b.index[3])
        self.assertEqual(r["high"][0]["price"],105)
        self.assertEqual(r["high"][0]["available_et"],b.index[3].isoformat())

    def test_width_one_matches_strict_2024_adjacent_candle_example(self):
        ix=pd.date_range("2026-10-07 09:00",periods=3,freq="15min",tz="America/New_York")
        b=pd.DataFrame({"high":[104,105,103],"low":[99,98,100]},index=ix)
        r=swings(b,15,1,ix[2]+pd.Timedelta(minutes=15))
        self.assertEqual(r["high"][0]["price"],105)
        self.assertEqual(r["low"][0]["price"],98)
        self.assertEqual(r["high"][0]["available_et"],(ix[2]+pd.Timedelta(minutes=15)).isoformat())
        self.assertEqual(set(r["high"][0]),{"price","pivot_et","available_et"})

    def test_equal_adjacent_extreme_does_not_qualify_as_2024_swing(self):
        ix=pd.date_range("2026-10-07 09:00",periods=3,freq="15min",tz="America/New_York")
        b=pd.DataFrame({"high":[104,105,105],"low":[99,98,98]},index=ix)
        r=swings(b,15,1,ix[2]+pd.Timedelta(minutes=15))
        self.assertEqual(r["high"],[])
        self.assertEqual(r["low"],[])

    def test_gap_cannot_confirm_pivot(self):
        b=self.fixture().iloc[:3].copy()
        b.index=pd.DatetimeIndex([b.index[0],b.index[1],b.index[2]+pd.Timedelta(hours=1)])
        self.assertEqual(swings(b,15,1,b.index[-1]+pd.Timedelta(minutes=15))["high"],[])

    def test_prefix_invariant(self):
        b=self.fixture()
        self.assertEqual(swings(b,15,1,b.index[3]),swings(b.iloc[:3],15,1,b.index[3]))

    def test_archive_has_no_future_and_no_bias(self):
        rows=json.loads(OUT.read_text(encoding="utf-8"))
        self.assertEqual(len(rows),42)
        self.assertEqual(len({r["sweep_group_id"] for r in rows}),6)
        for r in rows:
            for label,cut in [("pre_penetration","pre_penetration_cutoff"),("at_decision","decision_cutoff")]:
                for pivots in r[label].values():
                    for p in pivots:
                        self.assertLessEqual(pd.Timestamp(p["available_et"]),pd.Timestamp(r[cut]))
            self.assertIsNone(r["external_swing"])
            self.assertIsNone(r["daily_bias"])
            self.assertFalse(r["eligible_for_trade_signal"])
