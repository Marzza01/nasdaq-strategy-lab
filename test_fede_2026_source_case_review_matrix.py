import json
import unittest
from fede_2026_source_case_review_matrix import build,PUBLIC,STATUSES,item
from fede_2026_model_review_contract import SHARED,SPECIFIC

class SourceCaseMatrixTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r=build()

    def test_reproduction_and_coverage(self):
        r=self.r
        self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual(r["field_counts"],{"fields":23,"source_example_supported":8,
            "approximate_local_match":9,"unresolved":6})
        for m,c in r["cases"].items():
            self.assertEqual(set(c["fields"]),set(SHARED+SPECIFIC[m]))
            for f in c["fields"].values():
                self.assertIn(f["status"],STATUSES)
                self.assertTrue(f["video_offsets"])
                self.assertTrue(f["remaining_blocker"])
                self.assertIsNone(f["decision_time_assertion"])
                if f["local_market_observation_available_by"]:
                    self.assertLessEqual(f["local_market_observation_available_by"],c["cut"])

    def test_no_retrospective_promotion(self):
        for c in self.r["cases"].values():
            self.assertTrue(c["source_label_is_not_live_adjudication"])
            q=c["contract_result"]
            self.assertEqual(q["status"],"abstain_or_review")
            self.assertIsNone(q["candidate_for_review"])
            self.assertEqual(set(q["opportunities"].values()),{"unresolved"})
            self.assertFalse(q["execution_authorized"])
            self.assertFalse(q["backtest_trade"])
        self.assertEqual((self.r["decision_time_assertions"],self.r["ready_cases"],self.r["signals"],self.r["backtest_trades"]),(0,0,0,0))

    def test_distinct_model_blockers(self):
        c=self.r["cases"]
        self.assertEqual(c["M1"]["fields"]["ifvg_invalidation"]["status"],"unresolved")
        self.assertEqual(c["M2"]["fields"]["ifvg_invalidation"]["status"],"approximate_local_match")
        self.assertIn("budget conflict",c["M2"]["session_review"]["note"])
        self.assertEqual(c["M3"]["data_review"],"original_30s_unavailable")
        self.assertEqual(c["M3"]["cut_kind"],"context_cut_not_trigger")
        self.assertEqual(c["M3"]["seconds"],30)
        self.assertTrue(all(x["fields"]["path_clarity"]["status"]=="unresolved" for x in c.values()))

    def test_invalid_evidence_record(self):
        with self.assertRaises(ValueError):item("confirmed","00:00","example","blocker")
        with self.assertRaises(ValueError):item("unresolved","","example","blocker")
