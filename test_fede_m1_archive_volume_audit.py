import json
import unittest
import numpy as np
import pandas as pd
from fede_m1_archive_volume_audit import paired,summarize,PUBLIC

class VolumeAuditTests(unittest.TestCase):
    def test_diagnostics(self):
        r=summarize(np.array([0,3,-3,0,7],dtype=np.int64))
        self.assertEqual(r["mismatches"],3)
        self.assertEqual(r["absolute_difference"],13)
        self.assertEqual(r["signed_difference"],7)
        self.assertEqual(r["differing_minutes_with_opposite_adjacent_equal_delta"],2)
    def test_exact_clock_and_prices(self):
        want=pd.date_range("2026-11-09T12:30:00Z",periods=3,freq="min")
        a=pd.DataFrame(dict(open=[100]*3,high=[101]*3,low=[99]*3,close=[100]*3,volume=[1,2,3]),index=want)
        b=a.copy();b.index=b.index.as_unit("ns");b["volume"]=[1,1,3]
        self.assertEqual(paired(a,b,want).tolist(),[0,1,0])
        bad=b.copy();bad.index=bad.index+pd.Timedelta(seconds=1)
        with self.assertRaises(ValueError):paired(a,bad,want)
        bad=b.copy();bad["close"]=bad["close"].astype(float);bad.loc[bad.index[0],"close"]=100.25
        with self.assertRaises(ValueError):paired(a,bad,want)
        bad=b.copy();bad["volume"]=[1,1.5,3]
        with self.assertRaises(ValueError):paired(a,bad,want)
    def test_report(self):
        r=json.loads(PUBLIC.read_text(encoding="utf-8"))
        self.assertEqual(r["windows"],51)
        self.assertEqual(r["totals"]["mismatches"],13)
        self.assertEqual(r["totals"]["signed_difference"],67)
        self.assertEqual(r["totals"]["negative"],0)
        self.assertEqual(r["tick_sample"]["ticks_vs_10s"]["mismatches"],0)
        self.assertEqual(r["tick_sample"]["ticks_vs_1m"]["signed_difference"],7)
        self.assertEqual(r["discrepant_windows_without_tick_evidence"],9)
        self.assertFalse(r["cause_confirmed"])
        self.assertFalse(r["execution_authorized"])
