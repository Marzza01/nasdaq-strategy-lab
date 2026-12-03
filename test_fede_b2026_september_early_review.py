import unittest
import json
from types import SimpleNamespace
import pandas as pd
from fede_b2026_september_early_review import OUT, verify_inversion


class SeptemberEarlyReviewTests(unittest.TestCase):
    def fixture(self):
        times=pd.date_range("2026-09-25 09:00",periods=5,freq="min",tz="America/New_York")
        prices=[(99,100,98,99),(101,103,101,102),(104,105,103,104),
                (104,105,99,101),(101,102,98,99)]
        bars=[dict(timestamp=t,open=o,high=h,low=l,close=c) for t,(o,h,l,c) in zip(times,prices)]
        event=SimpleNamespace(ifvg_created_index=2,ifvg_inverted_index=4,
                              structural_ifvg_direction=-1,fvg_lower=100.,fvg_upper=103.,inversion_close=99.)
        return bars,event

    def test_wick_does_not_invert_before_strict_close(self):
        bars,event=self.fixture()
        self.assertEqual(verify_inversion(bars,event).inverted_index,4)

    def test_manifest_inversion_mismatch_rejected(self):
        bars,event=self.fixture()
        event.fvg_upper=104.
        with self.assertRaisesRegex(ValueError,"mismatch"):
            verify_inversion(bars,event)

    def test_archive_is_causal_and_unadjudicated(self):
        row=json.loads((OUT/"evidence.json").read_text(encoding="utf-8"))
        self.assertEqual(row["age_minutes"],479)
        self.assertEqual(row["decision"],"2026-09-25T09:31:00-04:00")
        self.assertEqual(row["targets"]["1"],row["targets"]["2"])
        self.assertEqual(row["targets"]["2"][0]["target_proxy_price"],30767.25)
        self.assertTrue(all(x[3]==x[5]==0 for x in row["nearest_target_paths"]["2"].values()))
        self.assertFalse(row["eligible_for_trade_signal"])
        self.assertFalse(row["eligible_for_backtest"])
        self.assertTrue((OUT/"at_0931.svg").is_file())
