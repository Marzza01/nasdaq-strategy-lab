import unittest,json
from fede_historical_visual_scope import build,summarize,CLIPS,FRAMES,CAPS,PUBLIC
from fede_vpr_bpr_caption_inventory import build_inventory

class HistoricalScopeTests(unittest.TestCase):
    def test_report(self):
        r=build();self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual(len(r["frame_hashes"]),13)
        self.assertEqual(r["ifvg_context"]["visible_timeframe_minutes"],5)
        self.assertTrue(r["ifvg_context"]["mss_reference_distinct"])
    def test_scope(self):
        r=build();self.assertTrue(r["vpr_bpr_context"]["same_zone_context_supported"])
        self.assertFalse(r["vpr_bpr_context"]["semantic_equivalence_confirmed"])
        self.assertFalse(r["ifvg_context"]["wick_only_entry_confirmed"])
        self.assertFalse(r["execution_authorized"])
    def test_identity_and_promotion_guards(self):
        i=build_inventory()
        with self.assertRaises(ValueError):summarize(CLIPS,{},CAPS,i)
        i["semantic_equivalence_confirmed"]=True
        with self.assertRaises(ValueError):summarize(CLIPS,FRAMES,CAPS,i)
