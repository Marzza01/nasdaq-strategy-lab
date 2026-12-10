import json,unittest
from fede_vpr_cross_source import build,PUBLIC
class CrossSourceTests(unittest.TestCase):
    def test_exact_report(self):
        r=build();self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual(len(r["frame_hashes"]),19)
    def test_duplicate_market_case_not_independent(self):
        r=build();self.assertEqual(r["reviewed_video_count"],5);self.assertEqual(r["distinct_instrument_date_cases"],4)
        self.assertEqual(r["rows"][2]["market_case"],r["rows"][3]["market_case"])
        self.assertNotEqual(r["rows"][2]["drawing_entry"],r["rows"][3]["drawing_entry"])
    def test_no_unwarranted_promotions(self):
        r=build()
        for k in ("all_caption_occurrence_windows_visually_reviewed","exact_spoken_term_verified","opposing_triplets_certified","semantic_equivalence_confirmed","source_detector_authorized","execution_authorized"):
            self.assertFalse(r[k])
        self.assertEqual(r["source_assertions_added"],0)
