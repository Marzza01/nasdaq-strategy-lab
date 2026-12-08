import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parent
REPORT = ROOT / "reports" / "fede_vpr_bpr_terminology_review_2026-12-04.json"
DOC = ROOT / "FEDE_VPR_BPR_TERMINOLOGY_REVIEW_2026-12-04.md"


class FedeVprBprTerminologyReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(REPORT.read_text(encoding="utf-8"))
        cls.doc = DOC.read_text(encoding="utf-8")

    def test_vpr_is_repeated_across_primary_sources(self):
        self.assertEqual(len(self.data["vpr_occurrences"]), 5)
        ids = {x["video_id"] for x in self.data["vpr_occurrences"]}
        self.assertIn("rg6Pk9doyAU", ids)
        self.assertIn("jtJpwD6B2G4", ids)
        self.assertIn("KNJv6YVXxOI", ids)

    def test_bpr_is_separately_captioned(self):
        bpr = self.data["bpr_occurrence"]
        self.assertEqual(bpr["video_id"], "8S2r0eqPt4g")
        self.assertIn("VPR", bpr["finding"])
        self.assertIn("BPR", bpr["finding"])

    def test_reject_block_is_kept_separate(self):
        reject = self.data["related_reject_block"]
        self.assertEqual(reject["video_id"], "Fn3ag4ZCtv8")
        self.assertIn("not evidence", reject["boundary"])

    def test_expansions_and_geometry_remain_unresolved(self):
        unresolved = " ".join(self.data["unresolved"])
        self.assertIn("Expansion of VPR", unresolved)
        self.assertIn("Exact VPR geometry", unresolved)
        self.assertIn("Expansion and exact geometry of BPR", unresolved)

    def test_no_detector_or_conflation_is_allowed(self):
        decision = self.data["implementation_decision"]
        self.assertIn("separate unresolved labels", decision)
        self.assertIn("do not build detectors", decision)

    def test_report_rejects_single_caption_error_interpretation(self):
        self.assertIn("not an isolated caption artifact", self.doc)
        self.assertIn("Do not equate VPR with BPR", self.doc)


if __name__ == "__main__":
    unittest.main()
