import unittest,json
from fede_ifvg_cross_source_exception import build,PUBLIC
class SourceExceptionTests(unittest.TestCase):
    def test_report(self):
        r=build();self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual(r["tracks_hash_checked"],27)
        self.assertEqual(len(r["selected_caption_passages"]),7)
        self.assertEqual(len(r["visual_case"]["relative_frame_hashes"]),6)
    def test_no_promotion(self):
        r=build()
        for k in ("historical_wick_exception_confirmed","universal_2026_rule_confirmed","execution_authorized"):
            self.assertFalse(r[k])
        for k in ("source_selected_gap","first_accepted_trigger","actual_execution"):
            self.assertIsNone(r["visual_case"][k])
