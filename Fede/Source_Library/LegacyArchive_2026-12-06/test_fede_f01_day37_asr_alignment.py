import hashlib
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPORT = ROOT / "reports/fede_f01_day37_asr_alignment_2026-12-06.json"
VTT = ROOT / "reports/_source_caption_temp/nc1xNRpbQqk.es.vtt"


class Day37AsrAlignmentTests(unittest.TestCase):
    def setUp(self):
        self.report = json.loads(REPORT.read_bytes())

    def test_context_does_not_confirm_spoken_term_or_promote_rule(self):
        self.assertFalse(self.report["human_audio_verified"])
        self.assertEqual(self.report["new_strategy_rules"], 0)
        self.assertTrue(all(row["exact_spoken_term"] is None for row in self.report["observations"]))

    @unittest.skipUnless(VTT.is_file(), "local caption cache not committed")
    def test_hashed_vtt_has_each_cue_start(self):
        raw = VTT.read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(), self.report["spanish_vtt_sha256"])
        starts = {int(h)*3600000 + int(m)*60000 + int(s)*1000 + int(ms)
                  for h, m, s, ms in re.findall(
                      r"^(\d\d):(\d\d):(\d\d)\.(\d{3}) -->", raw.decode("utf-8-sig"), re.M)}
        observations = [row["start_second"] for row in self.report["observations"]]
        controls = [row["spanish_cue_start_second"] for row in self.report["timing"]["checks"]]
        self.assertTrue(all(round(t * 1000) in starts for t in observations + controls))
