import json
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parent
REPORT=ROOT/"reports"/"fede_extended_bootcamp_caption_audit_2026-12-03.json"
DOC=ROOT/"FEDE_HISTORICAL_BOOTCAMP_METHODS_2026-12-03.md"


class TestFedeExtendedBootcampCaptionAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=json.loads(REPORT.read_text(encoding="utf-8"))
        cls.doc=DOC.read_text(encoding="utf-8")

    def test_50_of_50_bootcamp_lessons_are_timestamped_and_indexed(self):
        self.assertEqual(self.data["captioned_bootcamp_lessons"],50)
        self.assertEqual(self.data["bootcamp_total_lessons"],50)
        self.assertEqual(self.data["coverage_ratio"],1.0)
        self.assertEqual(self.data["total_caption_cues"],65814)
        self.assertTrue(self.data["all_expected_sources_available"])
        self.assertGreater(self.data["keyword_totals"]["tradingview"],0)
        self.assertGreater(self.data["keyword_totals"]["position_size"],0)
        self.assertGreater(self.data["keyword_totals"]["broker_platform"],0)
        archive=self.data["source_archive"]
        self.assertEqual(archive["caption_vtt_count"],50)
        self.assertEqual(archive["member_count"],50)
        self.assertEqual(archive["sha256"],"2ce712fd7cfa721d8bb26782b0bbe7132b0d8821708ddcde93b46c1423c488cb")
        self.assertEqual(len(archive["sha256"]),64)
        self.assertEqual(archive["integrity"],"verified")

    def test_key_methodology_lessons_are_included(self):
        days={x["lesson_day"] for x in self.data["sources"]}
        self.assertEqual(days,set(range(1,51)))

    def test_breaker_hits_are_not_misrepresented_as_a_lifecycle_rule(self):
        self.assertGreater(self.data["keyword_totals"]["breaker"],0)
        self.assertIn("no primary lesson defines the formation",self.doc.lower())
        self.assertIn("Breaker detector remains disabled",self.doc)
        review=json.loads((ROOT/"reports"/"fede_bootcamp_complete_50_lesson_review_2026-12-03.json").read_text(encoding="utf-8"))
        breaker=review["breaker_primary_evidence"]
        self.assertEqual(breaker["lessons"],[31,38,44])
        self.assertEqual([x["lesson_day"] for x in breaker["timestamped_mentions"]],[31,38,44])
        self.assertIn("POI category",breaker["confirmed"])
        self.assertIn("No primary caption defines",breaker["unresolved"])

    def test_complete_review_covers_new_lessons_and_version_conflicts(self):
        review=json.loads((ROOT/"reports"/"fede_bootcamp_complete_50_lesson_review_2026-12-03.json").read_text(encoding="utf-8"))
        self.assertEqual(review["coverage"]["newly_recovered_lessons"],19)
        self.assertEqual(review["coverage"]["total_caption_cues"],65814)
        self.assertIn(35,review["newly_recovered_days"])
        self.assertIn("Keep every version separate",review["version_conflicts"]["decision"])

    def test_historical_rules_are_separated_from_definitive_2026_strategy(self):
        self.assertIn("Version conflict",self.doc)
        self.assertIn("do not merge",self.doc.lower())

    def test_raw_caption_text_is_not_embedded_in_the_manifest(self):
        self.assertTrue(all(not x["raw_caption_text_committed"] for x in self.data["sources"]))
        self.assertTrue(any("Raw caption text remains" in x for x in self.data["limitations"]))


if __name__=="__main__":
    unittest.main()
