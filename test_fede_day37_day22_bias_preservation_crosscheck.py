import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
AUDIT = ROOT / "reports" / "fede_extended_bootcamp_caption_audit_2026-12-03.json"
ANSWERS = ROOT / "reports" / "methodology_source_review_partial_answers_2026-12-03.json"
REPORT = ROOT / "FEDE_DAY37_DAY22_BIAS_PRESERVATION_CROSSCHECK_2026-12-05.md"


class FedeBiasPreservationCrosscheckTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.audit = json.loads(AUDIT.read_text(encoding="utf-8"))
        cls.answers = json.loads(ANSWERS.read_text(encoding="utf-8"))
        cls.report = REPORT.read_text(encoding="utf-8")

    def test_caption_source_ids_and_hashes(self):
        expected = {9:("Quiebre de Estructuras","SuJNZM2pzmI"),22:("Daily Bias","pF3-VLd0Tgg"),37:("","nc1xNRpbQqk")}
        for day,(title,video_id) in expected.items():
            src = next(x for x in self.audit["sources"] if x["lesson_day"] == day)
            self.assertEqual(src["video_id"],video_id)
            if title:self.assertEqual(src["title"],title)
            vtt = ROOT / "reports" / "_source_caption_temp" / f"{video_id}.es.vtt"
            self.assertEqual(hashlib.sha256(vtt.read_bytes()).hexdigest(),src["sha256"])

    def test_day37_split_bias_requires_more_confirmation(self):
        self.assertIn("4H has broken structure down but fails to make a new lower low",self.report)
        self.assertIn("5m CISD",self.report)
        self.assertIn("will not descend",self.report)
        self.assertIn("declines the trade",self.report)

    def test_day37_later_trade_is_limited_and_separate(self):
        self.assertIn("limited to the first swing high",self.report)
        self.assertIn("Neither is a universal split-bias algorithm",self.report)

    def test_day22_sweep_does_not_automatically_flip_daily_bias(self):
        self.assertIn("broader trend is still described as bullish",self.report)
        self.assertIn("answer no",self.report)

    def test_day9_close_displacement_is_historical(self):
        self.assertIn("close completely beyond the relevant high/low",self.report)
        self.assertIn("not a definitive-2026 universal rule",self.report)

    def test_f01_05_remains_partial_and_not_signal_eligible(self):
        answer = next(x for x in self.answers["answers"] if x["id"] == "F01-05")
        self.assertEqual(answer["review_status"],"partial")
        self.assertFalse(answer["original_audio_verified"])
        self.assertFalse(answer["source_matched_replay_verified"])
        self.assertFalse(answer["eligible_for_trade_signal"])
        self.assertEqual(answer["day37_day22_day9_bias_crosscheck"]["version_scope"],"historical 2025; not a definitive-2026 universal Daily Bias formula")


if __name__ == "__main__":
    unittest.main()
