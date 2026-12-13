import unittest,json
import numpy as np
import pandas as pd
from fede_ifvg_tick_clock472 import crossing,relation,build,PUBLIC
class TickClockTests(unittest.TestCase):
    def test_strict_and_half_open(self):
        t=pd.Timestamp("2026-11-09T14:30:00Z")
        ns=t.value;ts=np.array([ns,ns+1,ns+2,ns+3],dtype="int64");px=np.array([100,101,102,103])
        self.assertEqual(crossing(ts,px,t,t+pd.Timedelta(nanoseconds=3),1,202),ns+2)
        self.assertIsNone(crossing(ts,px,t,t+pd.Timedelta(nanoseconds=2),1,202))
        self.assertEqual(crossing(ts,px,t,t+pd.Timedelta(nanoseconds=4),1,201),ns+1)
        self.assertEqual(relation(ns,ns),"equal_timestamp_unresolved")
    def test_report(self):
        r=build();self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        m=r["market"];self.assertEqual(m["reconciled_15s_bars"],240);self.assertEqual(len(m["events"]),97)
        self.assertTrue(all(e["first_threshold_to_close_ns"]>0 for e in m["events"]))
        self.assertEqual(sum(m["pair_order_counts"].values()),m["same_clock_pairs"])
        self.assertFalse(m["source_clock_authenticated"]);self.assertIsNone(m["source_acceptance_time"])
