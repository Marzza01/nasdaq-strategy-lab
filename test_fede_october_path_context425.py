import unittest,json
from copy import deepcopy
from datetime import timedelta
from fede_october_path_context425 import build,compare,historical,zone_relation,PUBLIC
class ContextTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r=build();cls.b,cls.cut=historical()
    def test_source_scope(self):
        d=self.r["documentary"]["october_m3"]
        self.assertEqual(d["example_trigger_seconds"],15)
        self.assertTrue(d["august_m3_30s_example_unchanged"])
        self.assertIsNone(d["exact_fibonacci_ratio"])
        self.assertIsNone(d["universal_trigger_seconds"])
    def test_interval_relations_both_directions(self):
        for side in (-1,1):
            entry=100;target=100+side*20
            def z(a,b):return zone_relation(*sorted((100+side*a,100+side*b)),entry,target,side)
            self.assertEqual(z(-2,2),"contains_entry")
            self.assertEqual(z(3,9),"strictly_between")
            self.assertEqual(z(15,25),"contains_target")
            self.assertEqual(z(20,25),"touches_target_at_near_edge")
            self.assertIsNone(z(21,25));self.assertIsNone(z(-5,-1))
    def test_real_prefix_and_counts(self):
        for side in (-1,1):
            a=self.r["scenarios"][str(side)+":100"];b=self.r["scenarios"][str(side)+":400"]
            self.assertEqual(a["prefix_sha256"],b["prefix_sha256"])
            self.assertTrue({z["reference_id"] for z in a["zones"]}<={z["reference_id"] for z in b["zones"]})
            self.assertFalse(b["execution_authorized"]);self.assertIsNone(b["source_path_clear"])
            self.assertEqual(a["range"]["entry_fraction_from_low"],b["range"]["entry_fraction_from_low"])
            self.assertTrue(all(z["available_at"]<=b["cut"] for z in b["zones"]))
    def test_reject_future_or_missing(self):
        q=dict(bars=self.b,cut=self.cut,side=1,target=self.b[-1]["close"]+25,range_start=self.b[0]["timestamp"],range_end=self.b[-1]["timestamp"])
        for patch in (dict(range_end=self.cut),dict(bars=self.b[:3]+self.b[4:]),dict(target=self.b[-1]["close"]-1)):
            with self.assertRaises(ValueError):compare(**dict(q,**patch))
    def test_reproduce(self):self.assertEqual(self.r,json.loads(PUBLIC.read_text(encoding="utf-8")))
