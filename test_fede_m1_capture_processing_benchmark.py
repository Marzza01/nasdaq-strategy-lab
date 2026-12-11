import json
import unittest
from fede_m1_capture_processing_benchmark import stats,select,PUBLIC

class ProcessingBenchmarkTests(unittest.TestCase):
    def test_stats(self):
        r=stats([30,5,1,2])
        self.assertEqual(r["samples"],4)
        self.assertEqual(r["median_seconds"],3.5)
        self.assertEqual(r["max_seconds"],30)
        self.assertEqual(r["over_30s"],1)
        self.assertEqual(r["over_5s"],2)
        with self.assertRaises(ValueError):stats([])
    def test_select(self):
        self.assertEqual(select([(1,4),(2,1),(3,4),(4,1)]),[1,3,4])
        self.assertEqual(select([(1,4),(2,1)]),[1,2])
        with self.assertRaises(ValueError):select([])
    def test_report_scope(self):
        r=json.loads(PUBLIC.read_text(encoding="utf-8"))
        self.assertEqual(r["durable_ingest"]["samples"],420)
        self.assertEqual(r["total_candidate_cuts"],22)
        self.assertEqual(r["selected_sequences"],[242,406])
        self.assertEqual({(x["nominal_days"],x["seq"]) for x in r["measurements"]},{(5,242),(5,406),(20,242),(20,406)})
        for x in r["measurements"]:
            self.assertGreater(x["timings"]["expanded"]["serialized_bytes"],x["timings"]["summary"]["serialized_bytes"])
            self.assertEqual(len(x["legacy_projection_sha256"]),64)
        for k in ("full_throughput_certified","execution_authorized","live_feed_connected","demo_connected","source_adjudicated"):
            self.assertFalse(r[k])
