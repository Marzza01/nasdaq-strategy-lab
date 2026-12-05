import hashlib
import html
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TRANSCRIPT = ROOT / "FEDE_DEFINITIVE_2026_DESCRIPT_TRANSCRIPT_2026-12-05.md"
CAPTIONS = ROOT / "reports" / "_source_caption_temp" / "IzV6U0RjU7k.es.vtt"
REPORT = ROOT / "FEDE_DEFINITIVE_2026_DAILY_BIAS_COVERAGE_AUDIT_2026-12-05.md"
ANSWERS = ROOT / "reports" / "methodology_source_review_partial_answers_2026-12-03.json"
TRACKER = ROOT / "reports" / "methodology_task_tracker_2026-12-03.json"
HTF_GATE = ROOT / "fede_2026_htf_alignment.py"


def normalized(path):
    raw = path.read_text(encoding="utf-8-sig")
    text = re.sub(r"<[^>]+>", " ", raw)
    return re.sub(r"\s+", " ", html.unescape(text)).casefold()


class Definitive2026DailyBiasCoverageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.transcript = normalized(TRANSCRIPT)
        cls.report = REPORT.read_text(encoding="utf-8")
        cls.answers = json.loads(ANSWERS.read_text(encoding="utf-8"))
        cls.tracker = json.loads(TRACKER.read_text(encoding="utf-8"))
        cls.htf_gate = HTF_GATE.read_text(encoding="utf-8")
        cls.answer_by_id = {x["id"]: x for x in cls.answers["answers"]}

    def test_full_2026_transcript_has_no_explicit_daily_bias_terms(self):
        for term in ["daily bias", "daily", "bias", "diario", "diaria", "1d"]:
            self.assertNotIn(term, self.transcript)

    def test_archived_captions_have_no_explicit_daily_bias_terms(self):
        if not CAPTIONS.is_file():
            self.skipTest("Original caption archive not present in this checkout")
        digest = hashlib.sha256(CAPTIONS.read_bytes()).hexdigest()
        self.assertEqual(digest, "d5257e3c722ceaccc7e99e96bec068e81de9c5af5a0a6cb6ee056f2e974c056e")
        captions = normalized(CAPTIONS)
        for term in ["daily bias", "daily", "bias", "diario", "diaria", "1d"]:
            self.assertNotIn(term, captions)

    def test_source_explicitly_names_one_hour_four_hours_and_fifteen_minutes(self):
        self.assertIn("temporalidades grandes", self.transcript)
        self.assertIn("una hora, de cuatro horas, de quince minutos", self.transcript)
        self.assertIn("[00:13:28]", self.transcript)
        self.assertIn("[00:13:53]", self.transcript)

    def test_coverage_report_limits_the_negative_conclusion_to_this_source(self):
        self.assertIn("not establish a separate Daily Bias formula", self.report)
        self.assertIn("not proof that Fede abandoned Daily Bias", self.report)
        self.assertIn("1H, 4H and 15m", self.report)
        self.assertIn("not human-verbatim", self.report)

    def test_f01_daily_bias_answers_remain_partial_and_not_signal_eligible(self):
        for aid in ["F01-01", "F01-07"]:
            answer = self.answer_by_id[aid]
            self.assertEqual(answer["review_status"], "partial")
            self.assertFalse(answer["eligible_for_trade_signal"])
            self.assertIn("FEDE_DEFINITIVE_2026_DAILY_BIAS_COVERAGE_AUDIT_2026-12-05.md",
                          answer["evidence_reference"])

    def test_definitive_2026_gate_keeps_daily_bias_formula_disabled(self):
        self.assertIn('"daily_bias_pdh_pdl_formula_applied": False', self.htf_gate)

    def test_f01_is_the_only_active_task(self):
        f01 = next(x for x in self.tracker["tasks"] if x["id"] == "F01")
        f02 = next(x for x in self.tracker["tasks"] if x["id"] == "F02")
        self.assertEqual(f01["status"], "in_progress")
        self.assertEqual(f02["status"], "pending")
        self.assertEqual(self.tracker["execution_plan"]["active_task_ids"], ["F01"])


if __name__ == "__main__":
    unittest.main()
