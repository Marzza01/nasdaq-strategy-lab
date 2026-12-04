import json,unittest
import pandas as pd
from fede_external_sample_audit import reconcile,OUT

class ExternalSampleTests(unittest.TestCase):
    def test_reconcile_detects_volume_and_price(self):
        t=pd.date_range("2026-04-06",periods=5,freq="min")
        x=pd.DataFrame(dict(timestamp=t,open=[100]*5,high=[101]*5,low=[99]*5,close=[100]*5,volume=[2]*5))
        y=pd.DataFrame(dict(timestamp=t[:1],open=[100],high=[101],low=[99],close=[100],volume=[10]))
        self.assertEqual(reconcile(x,y,5)["mismatched_bars"],0)
        y.loc[0,"volume"]=11
        y.loc[0,"close"]=101
        r=reconcile(x,y,5)
        self.assertEqual(r["mismatched_bars"],1)
        self.assertEqual(r["volume_mismatch_bars"],1)
        self.assertEqual(r["max_abs_difference"]["close"],1)
    def test_archive_is_quarantined(self):
        r=json.loads(OUT.read_text())
        self.assertEqual(sum(x["rows"] for x in r["sessions"].values()),19620)
        self.assertEqual(sum(x["mismatched_bars"] for x in r["reconciliation"] if x["tf"]==5),11)
        for x in r["sessions"].values():
            self.assertEqual(sum(a["complete"] for a in x["sessions"].values()),4)
            self.assertGreater(x["off_tick_grid_fields"],0)
        self.assertTrue(r["quarantined"])
        self.assertFalse(r["raw_ticks"] or r["approved_for_backtest"])
