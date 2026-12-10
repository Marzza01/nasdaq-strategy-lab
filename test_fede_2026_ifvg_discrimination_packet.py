import copy
import json
import unittest
from pathlib import Path
import fede_2026_ifvg_discrimination_packet as p
from fede_2026_ifvg import IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026

class DiscriminationPacketTests(unittest.TestCase):
    def setUp(self):
        self.g,self.a,self.c=[json.loads((p.REPORTS/n).read_text(encoding="utf-8-sig")) for n in (p.GEOMETRY,p.ANNOTATION,p.CASES)]
    def test_intervals(self):
        r=p.build(self.g,self.a,self.c)
        self.assertEqual([x["interval_seconds"] for x in r["cases"]["M1"]["comparator_rows"]],[120,0])
        self.assertEqual([x["interval_seconds"] for x in r["cases"]["M2"]["comparator_rows"]],[60])
        self.assertIsNone(r["cases"]["M1"]["comparator_rows"][1]["discrimination_interval_start_inclusive"])
    def test_no_source_decisions(self):
        r=p.build(self.g,self.a,self.c)
        self.assertFalse(r["source_rule_confirmed"])
        self.assertFalse(IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026)
        self.assertEqual(r["source_assertions_added"],0)
        self.assertFalse(r["execution_authorized"])
        for m in r["cases"].values():
            self.assertIsNone(m["actual_entry"])
            for row in m["comparator_rows"]: self.assertIsNone(row["source_decision_time_assertion"])
    def test_video_clock_separate(self):
        r=p.build(self.g,self.a,self.c)["cases"]["M2"]
        self.assertEqual(list(r["video_observations_seconds"].values()),[1060,1063,1070,1072])
        self.assertTrue(r["video_clock_is_not_market_clock"])
        self.assertEqual(r["caption_entry_description_window_seconds"],[1072,1074])
    def test_missing_native_m3(self):
        r=p.build(self.g,self.a,self.c)["cases"]["M3"]
        self.assertEqual(r["native_resolution_seconds"],30)
        self.assertEqual(r["comparator_rows"],[])
    def test_reject_source_promotion(self):
        self.a["summary"]["first_accepted_trigger_known"]=True
        with self.assertRaises(ValueError): p.build(self.g,self.a,self.c)
    def test_reject_cross_feed_mismatch(self):
        self.g["symbols"]["MNQ"]["M1"]["triggers"][0]["source_selected"]="x"
        with self.assertRaises(ValueError): p.build(self.g,self.a,self.c)
    def test_reject_reversed_clock(self):
        r=copy.deepcopy(self.g["symbols"]["NQ"]["M1"]["triggers"][0])
        r["first_wick_beyond_available_at"]=r["formation_available_at"]
        with self.assertRaises(ValueError): p.discriminate(r)
    def test_report_reproducible(self):
        self.assertEqual(p.from_reports(),json.loads((p.REPORTS/p.OUTPUT).read_text(encoding="utf-8-sig")))
