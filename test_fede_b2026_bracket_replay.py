import unittest
from datetime import datetime,timedelta
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from fede_b2026_bracket_replay import Bar, Bracket, replay_bracket, readiness

class BracketReplayTests(unittest.TestCase):
    def setUp(self):
        self.t=datetime.fromisoformat("2026-11-09T10:58:00-05:00")
        self.p=Bracket(self.t,1,98,102,1,1.0)
        self.b=[Bar(self.t,100,101,99,100),Bar(self.t+timedelta(minutes=1),100,103,99,102)]

    def test_target_costs_and_timestamps(self):
        r=replay_bracket(self.p,self.b)
        self.assertEqual(r["reason"],"target")
        self.assertEqual(r["entry_price"],100.25)
        self.assertEqual(r["exit_price"],101.75)
        self.assertEqual(r["net_usd"],2.0)
        self.assertEqual(r["exit_bar_start"],self.b[1].start.isoformat())

    def test_same_bar_stop_first(self):
        b=[replace(self.b[0],high=103,low=97),self.b[1]]
        r=replay_bracket(self.p,b)
        self.assertTrue(r["ambiguous_stop_target"])
        self.assertEqual(r["reason"],"stop")
        self.assertEqual(r["net_usd"],-6)

    def test_stop_gap_not_filled_at_better_stop_price(self):
        b=[self.b[0],replace(self.b[1],open=97,low=96,high=103)]
        r=replay_bracket(self.p,b)
        self.assertEqual(r["reason"],"stop_gap")
        self.assertEqual(r["exit_price"],96.75)

    def test_target_gap_no_improvement(self):
        b=[self.b[0],replace(self.b[1],open=103,high=104)]
        self.assertEqual(replay_bracket(self.p,b)["exit_price"],101.75)

    def test_short(self):
        p=replace(self.p,side=-1,stop=102,target=98)
        b=[self.b[0],Bar(self.b[1].start,100,101,97,98)]
        self.assertEqual(replay_bracket(p,b)["net_usd"],2)

    def test_window_close(self):
        b=[self.b[0],replace(self.b[1],high=101,close=100)]
        self.assertEqual(replay_bracket(self.p,b)["reason"],"window_close")

    def test_gap_at_entry_rejects_instead_of_moving_stop(self):
        self.assertEqual(replay_bracket(replace(self.p,stop=100),self.b)["status"],
                         "not_filled_invalid_bracket_at_open")

    def test_missing_or_prior_bar_rejected(self):
        for b in ([self.b[1]],self.b[:1],[replace(self.b[0],start=self.t-timedelta(minutes=1)),self.b[1]]):
            with self.assertRaises(ValueError): replay_bracket(self.p,b)

    def test_bad_inputs(self):
        for p in (replace(self.p,stop=98.1),replace(self.p,side=0),
                  replace(self.p,slippage_ticks_per_side=-1),replace(self.p,commission_round_trip_usd=float("nan"))):
            with self.assertRaises(ValueError): replay_bracket(p,self.b)

    def test_absent_review_blocks(self):
        with TemporaryDirectory() as tmp:
            p=Path(tmp)/"absent.csv"
            r=readiness(p)
            self.assertEqual(r["status"],"blocked_missing_review")
            self.assertFalse(r["historical_replay_executed"])

if __name__=="__main__":unittest.main()
