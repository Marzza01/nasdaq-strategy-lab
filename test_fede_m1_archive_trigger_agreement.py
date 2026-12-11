import json
import unittest
from datetime import datetime,timedelta,timezone
from fede_b2026_bracket_replay import Bar
from fede_m1_archive_trigger_agreement import compare,PUBLIC,KINDS

class ArchiveAgreementTests(unittest.TestCase):
    def setUp(self):
        self.origin=datetime(2026,10,1,11,30,tzinfo=timezone.utc)
        self.step=timedelta(minutes=1)
        self.start=self.origin+120*self.step
        self.end=self.origin+210*self.step
        self.a=[Bar(self.origin+i*self.step,100,101,99,100) for i in range(210)]
        self.a[120]=Bar(self.origin+120*self.step,103,104,102,103)
    def test_equal_and_changed_trigger(self):
        eq=compare(self.a,self.a,self.start,self.end)
        self.assertEqual(eq["ohlc_mismatch_minutes"],0)
        for k in KINDS:
            q=eq["by_trigger"][k]
            self.assertGreater(q["same_geometry"],0)
            self.assertEqual(q["same_geometry"],q["archive_1m_count"])
        b=list(self.a)
        b[121]=Bar(b[121].start,103,104,101,102)
        r=compare(self.a,b,self.start,self.end)
        self.assertEqual(r["ohlc_mismatch_minutes"],1)
        for k in KINDS:
            self.assertGreater(r["by_trigger"][k]["only_10s"],0)
            self.assertGreater(r["by_trigger"][k]["only_1m"],0)
    def test_timestamp_guard(self):
        with self.assertRaises(ValueError):compare(self.a,self.a[:-1],self.start,self.end)
        b=list(self.a);b[5]=Bar(b[5].start+self.step,100,101,99,100)
        with self.assertRaises(ValueError):compare(self.a,b,self.start,self.end)
    def test_report_counts(self):
        r=json.loads(PUBLIC.read_text(encoding="utf-8"))
        self.assertEqual(len(r["rows"]),51)
        self.assertEqual(len({x["day"] for x in r["rows"]}),51)
        self.assertEqual(sum(x["ohlc_mismatch_minutes"] for x in r["rows"]),0)
        for k,n in zip(KINDS,(808,779)):
            self.assertEqual(sum(x["by_trigger"][k]["same_geometry"] for x in r["rows"]),n)
            self.assertEqual(sum(x["by_trigger"][k]["only_10s"]+x["by_trigger"][k]["only_1m"] for x in r["rows"]),0)
        self.assertFalse(r["source_adjudicated"])
        self.assertFalse(r["execution_authorized"])
