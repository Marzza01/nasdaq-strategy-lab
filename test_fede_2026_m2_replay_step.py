import unittest,json
from fede_2026_m2_replay_step import build,summarize,local_compare,PUBLIC,PARENT,INTAKE,FRAME_HASHES,CAPTION_SHA
from datetime import datetime,timedelta
from fede_2026_source_schedule import NY

class ReplayStepTests(unittest.TestCase):
    def test_report_matches(self):
        r=build();self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual(r["first_sample_with_added_candle_seconds"],1071.5)
        self.assertTrue(r["drawing_precedes_added_candle"])
    def test_distinct_local_comparators(self):
        r=build();a,b=r["local_comparators"]["NQ"],r["local_comparators"]["MNQ"]
        self.assertEqual((a["first_wick_below_edge_ticks"],b["first_wick_below_edge_ticks"]),(2,10))
        self.assertEqual((a["next_close_below_edge_ticks"],b["next_close_below_edge_ticks"]),(1,2))
        self.assertEqual(a["strict_close_available"],"09:47")
    def test_screen_uncertainty_and_no_promotion(self):
        r=build();self.assertFalse(r["next_body_crossing_robust_to_combined_screen_tolerance"])
        self.assertEqual(r["screen_differences_px"]["drawing_entry_minus_first_wick"],0)
        for k in ("source_first_accepted_trigger","source_first_rejected_trigger","source_actual_execution"):
            self.assertIsNone(r[k])
        self.assertFalse(r["universal_ifvg_rule_confirmed"]);self.assertFalse(r["execution_authorized"])
    def test_identity_and_parent_changes_rejected(self):
        a=json.loads(PARENT.read_text(encoding="utf-8-sig"));b=json.loads(INTAKE.read_text(encoding="utf-8-sig"));r=build()
        with self.assertRaises(ValueError):summarize(a,b,FRAME_HASHES,"bad",r["local_comparators"])
        a["source_rule_confirmed"]=True
        with self.assertRaises(ValueError):summarize(a,b,FRAME_HASHES,CAPTION_SHA,r["local_comparators"])
    def test_wrong_date_and_noncontiguous_rejected(self):
        start=datetime(2026,8,19,9,42,tzinfo=NY)
        bars=[{"timestamp":start+timedelta(minutes=i),"high":100,"low":99,"close":100} for i in range(5)]
        with self.assertRaises(ValueError):local_compare(bars)
        bars[1]["timestamp"]+=timedelta(seconds=30)
        with self.assertRaises(ValueError):local_compare(bars)
