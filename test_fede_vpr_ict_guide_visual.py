import json,unittest
from fede_vpr_ict_guide_visual import build,summarize,ROOT,CLIP,FRAMES,PARENT,PUBLIC

class GuideVisualTests(unittest.TestCase):
    def test_exact_report_and_scope(self):
        r=build();self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual(len(r["frame_hashes"]),7)
        self.assertTrue(r["illustration"]["source_explicitly_outside_own_session"])
        self.assertNotEqual(r["illustration"]["drawing_entry"],r["illustration"]["visible_price_after_second_bearish_candle"])
        self.assertEqual(r["illustration"]["drawing_targets"],["4511.8","4485.9"])
    def test_no_semantic_or_execution_promotion(self):
        r=build()
        for k in ("common_geometry_certified","opposing_fvg_triplets_certified","exact_spoken_term_verified","semantic_equivalence_confirmed","source_detector_authorized"):
            self.assertFalse(r["comparison"][k])
        self.assertFalse(r["execution_authorized"]);self.assertEqual(r["source_assertions_added"],0)
    def test_identity_and_parent_guard(self):
        cap=next((ROOT/"Fede/Source_Library/IFVG_Playlist_2024").glob("jtJpwD6B2G4*.vtt")).read_bytes()
        p=json.loads(PARENT.read_text(encoding="utf-8"))
        with self.assertRaises(ValueError):summarize(cap,"bad",FRAMES,p)
        p["vpr_bpr_context"]["semantic_equivalence_confirmed"]=True
        with self.assertRaises(ValueError):summarize(cap,CLIP,FRAMES,p)
