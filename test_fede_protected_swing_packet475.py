import unittest,json,csv,io
from pathlib import Path
from fede_protected_swing_packet475 import build,PUBLIC,CANDIDATES,CASES
from fede_local_journal_store import digest
class PacketTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r,cls.c,cls.s=build()
    def test_source_visual_anchors(self):
        v=self.r["source_visual_review"]
        self.assertEqual(v["frames_reviewed"],6)
        self.assertEqual(v["frame_total"],18)
        self.assertTrue(v["internal_external_distinction_supported"])
        self.assertTrue(v["causal_1h_break_can_coexist_with_bearish_4h_context_supported"])
        self.assertFalse(v["audio_independently_verified"])
        self.assertFalse(v["definitive_2026_promotion"])
    def test_exact_case_join(self):
        b=self.r["candidate_bridge"]
        self.assertEqual(b["manual_cases"],6)
        self.assertEqual(b["joined_candidate_records"],127)
        self.assertEqual(b["excluded_adjacent_candidate_records"],24)
        self.assertEqual(sum(b["candidate_records_by_tf_width"].values()),127)
        self.assertEqual(len(self.r["candidate_bridge"]["cases"]),6)
    def test_no_auto_selection(self):
        self.assertFalse(self.r["candidate_bridge"]["candidate_scope_assigned"])
        self.assertFalse(self.r["candidate_bridge"]["source_swing_selected"])
        self.assertFalse(self.r["protected_high_low_adjudicated"] if "protected_high_low_adjudicated" in self.r else self.r["candidate_bridge"]["protected_high_low_adjudicated"])
        self.assertEqual(self.r["manual_swing_selections"],0)
        self.assertEqual(self.r["trade_signals"],0)
        self.assertEqual(self.r["backtest_trades"],0)
    def test_csv_integrity(self):
        self.assertEqual(__import__("hashlib").sha256(self.c).hexdigest(),self.r["candidate_bridge"]["candidate_csv_sha256"])
        self.assertEqual(__import__("hashlib").sha256(self.s).hexdigest(),self.r["candidate_bridge"]["case_csv_sha256"])
        rows=list(csv.DictReader(io.StringIO(self.c.decode("utf-8"))))
        self.assertEqual(len(rows),127)
        self.assertTrue(all(x["candidate_scope"]=="unassigned" and x["source_swing_selected"]=="False" for x in rows))
    def test_report_determinism(self):
        self.assertEqual(digest(self.r),digest(json.loads(PUBLIC.read_text(encoding="utf-8"))))
        self.assertEqual(self.c,CANDIDATES.read_bytes())
        self.assertEqual(self.s,CASES.read_bytes())
