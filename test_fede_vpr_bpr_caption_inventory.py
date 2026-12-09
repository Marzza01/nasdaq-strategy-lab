import json
import unittest
from fede_vpr_bpr_caption_inventory import build_inventory, REPORT, ROOT

class CaptionInventoryTests(unittest.TestCase):
    def test_reproducible_full_playlist(self):
        data = build_inventory()
        self.assertEqual(data, json.loads(REPORT.read_text(encoding="utf-8")))
        self.assertEqual(data["track_count"], 27)
        self.assertEqual(data["matching_tracks"], 5)
        self.assertEqual(data["matching_cues"], 30)
        self.assertEqual(data["group_counts"], {"VPR":9,"BPR":1,"EXPANSION_TEXT":0})
        self.assertEqual({t["video_id"] for t in data["tracks"] if t["groups"]},
                         {"8S2r0eqPt4g","IENxxlTLcpU","jtJpwD6B2G4","KNJv6YVXxOI","rg6Pk9doyAU"})

    def test_literal_labels_are_not_semantic_rules(self):
        data = build_inventory()
        for key in ("human_audio_verified","semantic_distinction_confirmed","semantic_equivalence_confirmed",
                    "geometry_confirmed","detector_authorized","definitive_2026_rule_confirmed"):
            self.assertFalse(data[key])
        report = json.loads((ROOT/"reports/fede_vpr_bpr_terminology_review_2026-12-04.json").read_text(encoding="utf-8"))
        self.assertFalse(report["semantic_distinction_confirmed"])
        self.assertFalse(report["semantic_equivalence_confirmed"])
        self.assertTrue(all(r["review_status"]=="ASR_CONTENT_REVIEWED" for r in report["vpr_occurrences"]))
        hashes = {t["video_id"]:t["sha256"] for t in data["tracks"]}
        for row in report["vpr_occurrences"]:
            self.assertEqual(row["sha256"],hashes[row["video_id"]])
