import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ANSWERS = ROOT / "reports" / "methodology_source_review_partial_answers_2026-12-03.json"
TRACKER = ROOT / "reports" / "methodology_task_tracker_2026-12-03.json"
DAY22 = ROOT / "FEDE_DAY22_DAILY_BIAS_DESCRIPT_TRANSCRIPT_CROSSCHECK_2026-12-05.md"
DAY37 = ROOT / "FEDE_DAY37_DESCRIPT_TRANSCRIPT_CROSSCHECK_2026-12-05.md"
PARTIAL = ROOT / "METHODOLOGY_F01_A01_PARTIAL_ANSWERS_2026-12-03.md"
HTF_GATE = ROOT / "fede_2026_htf_alignment.py"

class FedeDay22Day37TranscriptCrosscheckTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.answers = json.loads(ANSWERS.read_text(encoding="utf-8"))
        cls.tracker = json.loads(TRACKER.read_text(encoding="utf-8"))
        cls.day22 = DAY22.read_text(encoding="utf-8")
        cls.day37 = DAY37.read_text(encoding="utf-8")
        cls.partial = PARTIAL.read_text(encoding="utf-8")
        cls.htf_gate = HTF_GATE.read_text(encoding="utf-8")
        cls.answer_by_id = {x["id"]: x for x in cls.answers["answers"]}

    def test_day22_spoken_rule_and_written_note_conflict_are_both_preserved(self):
        self.assertIn("08:10–08:20", self.day22)
        self.assertIn("Daily/4H", self.day22)
        self.assertIn("Weekly-dominance", self.day22)
        self.assertIn("does not erase the inconsistency between spoken guidance and the written notes", self.day22)
        self.assertIn("not human-verbatim audio verification", self.day22)

    def test_day22_answer_is_transcribed_but_not_human_verified_or_final(self):
        a = self.answer_by_id["F01-01"]
        self.assertTrue(a["descript_transcribed"])
        self.assertTrue(a["descript_transcript_reviewed"])
        self.assertFalse(a["audio_human_verified"])
        self.assertEqual(a["review_status"], "partial")
        self.assertFalse(a["eligible_for_trade_signal"])
        self.assertIn("FEDE_DAY22_DAILY_BIAS_DESCRIPT_TRANSCRIPT_CROSSCHECK_2026-12-05.md", a["evidence_reference"])
        self.assertIn("does not erase the inconsistency between spoken guidance and the written notes", self.day22)

    def test_day37_five_points_and_three_pillars_are_version_scoped(self):
        for phrase in ["Daily Bias", "Continuation or retracement", "POI / Equilibrium", "Order Flow"]:
            self.assertIn(phrase, self.day37)
        for phrase in ["Daily, 4H and 1H", "15m and 30m", "5m, 3m and 1m"]:
            self.assertIn(phrase, self.day37)
        self.assertIn("English-language transcript", self.day37)
        self.assertIn("not human-verified", self.day37)
        self.assertIn("historical 2025", self.day37)
        self.assertIn("No automatic Daily Bias", self.day37)

    def test_day37_source_record_stays_partial_and_not_signal_eligible(self):
        a = self.answer_by_id["F01-05"]
        self.assertTrue(a["descript_transcribed"])
        self.assertFalse(a["audio_human_verified"])
        self.assertEqual(a["review_status"], "partial")
        self.assertFalse(a["eligible_for_trade_signal"])
        self.assertIn("5m CISD", a["provisional_answer"])
        self.assertIn("FEDE_DAY37_DESCRIPT_TRANSCRIPT_CROSSCHECK_2026-12-05.md", a["evidence_reference"])

    def test_definitive_2026_gate_does_not_import_historical_daily_bias(self):
        self.assertIn('"daily_bias_pdh_pdl_formula_applied": False', self.htf_gate)
        self.assertIn('scenario in {"M1", "M2"}', self.htf_gate)
        self.assertIn('scenario_rule = "retracement_direction_not_generalized_from_single_example"', self.htf_gate)
        self.assertIn("M3", self.htf_gate)

    def test_only_f01_remains_active_and_f02_is_queued(self):
        f01 = next(x for x in self.tracker["tasks"] if x["id"] == "F01")
        f02 = next(x for x in self.tracker["tasks"] if x["id"] == "F02")
        self.assertEqual(f01["status"], "in_progress")
        self.assertEqual(f02["status"], "pending")
        self.assertEqual(self.tracker["execution_plan"]["active_task_ids"], ["F01"])
        self.assertIn("FEDE_DAY37_DESCRIPT_TRANSCRIPT_CROSSCHECK_2026-12-05.md", f01["evidence"])

    def test_partial_answer_document_retains_both_source_crosschecks(self):
        self.assertIn("Day22 Descript transcript cross-check", self.partial)
        self.assertIn("Day37 Descript transcript cross-check", self.partial)
        self.assertIn("do not encode a universal Weekly/Daily priority rule", self.partial)
        self.assertIn("Do not import these as mandatory definitive-2026 filters", self.partial)

if __name__ == "__main__":
    unittest.main()
