import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parent
REPORT = ROOT / "reports" / "fede_unicorn_breaker_primary_review_2026-12-04.json"
DOC = ROOT / "FEDE_UNICORN_BREAKER_PRIMARY_REVIEW_2026-12-04.md"


class FedeUnicornBreakerPrimaryReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(REPORT.read_text(encoding="utf-8"))
        cls.doc = DOC.read_text(encoding="utf-8")

    def test_primary_source_identity_and_caption_hash(self):
        source = self.data["source"]
        self.assertEqual(source["video_id"], "o--7Hb4dloA")
        self.assertEqual(source["upload_date"], "2024-06-09")
        self.assertEqual(source["duration_seconds"], 460)
        self.assertEqual(source["caption_track"], "es-orig")
        self.assertEqual(source["cue_count"], 500)
        self.assertEqual(
            source["sha256"],
            "1768db1e3ce87d873761c58fdbc967954836ec697a2ce3a11926879683576e8c",
        )

    def test_breaker_partial_definition_is_primary_supported(self):
        findings = {item["topic"]: item for item in self.data["primary_findings"]}
        breaker = findings["Partial Breaker definition"]["finding"]
        self.assertIn("previously broke structure", breaker)
        self.assertIn("rejects", breaker)
        self.assertIn("00:05:19-00:05:38", findings["Partial Breaker definition"]["timestamp"])

    def test_not_every_fvg_overlap_is_a_relevant_breaker(self):
        finding = next(x for x in self.data["primary_findings"] if x["topic"] == "Breaker relevance")
        normalized = " ".join(finding["finding"].split())
        self.assertIn("not to use just any Breaker Block", normalized)
        self.assertIn("coincide with an FVG", normalized)

    def test_unicorn_entry_sequence_is_documented(self):
        finding = next(x for x in self.data["primary_findings"] if x["topic"] == "Breaker plus FVG entry sequence")
        self.assertIn("lower timeframes", finding["finding"])
        self.assertIn("single gap", finding["finding"])
        self.assertIn("liquidity", finding["finding"])

    def test_bootcamp_crosschecks_keep_breaker_as_distinct_poi(self):
        cross=self.data["cross_source_poi_role"]
        self.assertEqual(cross["day31"]["video_id"],"8-gG13AyuSA")
        self.assertEqual(cross["day38"]["video_id"],"VYPi2B-B7aw")
        self.assertEqual(cross["day44"]["video_id"],"2AX0Qx054CQ")
        self.assertIn("distinct HTF POI category",cross["conclusion"])
        self.assertIn("does not define Breaker formation",cross["day44"]["finding"])

    def test_full_lifecycle_gaps_remain_open(self):
        open_items = " ".join(self.data["unresolved_breaker_lifecycle"])
        for term in ("close-versus-wick", "Exact zone boundary", "Retest depth", "Invalidation"):
            self.assertIn(term.lower(), open_items.lower())
        self.assertIn("Keep the detector disabled until", self.data["implementation_decision"])

    def test_smt_is_discretionary_and_no_trades_are_generated(self):
        smt = next(x for x in self.data["primary_findings"] if x["topic"] == "SMT management")
        self.assertIn("strong SMT", smt["finding"])
        self.assertIn("not a quantified threshold", smt["finding"])
        self.assertEqual(self.data["trade_signals"], 0)
        self.assertEqual(self.data["backtest_trades"], 0)
        self.assertEqual(self.data["live_orders"], 0)

    def test_report_keeps_auto_caption_and_version_limits(self):
        self.assertIn("auto-captions", self.doc)
        self.assertIn("Full lifecycle remains open", self.doc)
        self.assertIn("Historical 2024 source only", self.doc)
        self.assertEqual(len(self.data["visual_review"]["frames_reviewed"]), 6)
        self.assertIn("exact zone boundaries", self.data["visual_review"]["conclusion"])
        self.assertIn("Do not enable a detector yet", self.doc)


if __name__ == "__main__":
    unittest.main()
