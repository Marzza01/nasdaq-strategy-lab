import unittest,json
from copy import deepcopy
from fede_m2_sequence416 import case,review,build,PUBLIC
class SequenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.q=case("MNQ");cls.r=review(**cls.q)
    def test_exact_case(self):
        a=self.r["chronology"]
        self.assertEqual(a["contact_vs_wick"],"same_completed_bar")
        self.assertEqual(a["contact_vs_close"],"before")
        self.assertTrue(self.r["objectives"]["strict_order"])
        self.assertEqual(self.r["manual_review"]["opportunities"]["M1"],"unresolved")
        self.assertIsNone(self.r["manual_review"]["candidate_for_review"])
    def test_prefix(self):
        a=review(**case("MNQ",166))
        self.assertIsNone(a["chronology"]["close"])
        self.assertIsNotNone(self.r["chronology"]["close"])
        self.assertFalse(a["execution_authorized"])
    def test_precedence(self):
        q=deepcopy(self.q)
        def assertion(v):return dict(value=v,available_at=q["cut"],evidence_ref="synthetic reviewer")
        q["context"].update(opportunities=dict(M1=assertion("no_entry"),M2=assertion("available"),M3=None),trade_taken=assertion(False),day_suitable=assertion(True),coverage=assertion("complete_reconciled"))
        a=review(**q)
        self.assertEqual(a["manual_review"]["candidate_for_review"],"M2")
        self.assertIn("review_condition_unresolved",a["manual_review"]["blockers"])
        q["context"]["opportunities"]["M1"]=assertion("missed")
        self.assertIn("eligibility_after_missed_unresolved",review(**q)["manual_review"]["blockers"])
        q["context"]["trade_taken"]=assertion(True)
        self.assertIsNone(review(**q)["manual_review"]["candidate_for_review"])
    def test_future_reference(self):
        q=deepcopy(self.q);q["selection"]["trigger_bar"]=q["cut"]
        with self.assertRaises(ValueError):review(**q)
    def test_report(self):
        self.assertEqual(build(),json.loads(PUBLIC.read_text(encoding="utf-8")))

    def test_separate_geometry_and_manual_gates(self):
        q=case("MNQ",166)
        from fede_2026_model_review_contract import SHARED,SPECIFIC
        def assertion(v):return dict(value=v,available_at=q["cut"],evidence_ref="synthetic reviewer")
        q["context"].update(opportunities=dict(M1=assertion("no_entry"),M2=assertion("available"),M3=None),trade_taken=assertion(False),day_suitable=assertion(True),coverage=assertion("complete_reconciled"),conditions={"M2":{k:assertion("confirmed") for k in SHARED+SPECIFIC["M2"]}})
        r=review(**q)
        self.assertEqual(r["manual_review"]["candidate_for_review"],"M2")
        self.assertIn("strict_close_comparator_unobserved",r["geometry_review"]["blockers"])
        self.assertFalse(r["geometry_review"]["comparison_ready"])
        self.assertFalse(r["execution_authorized"])
    def test_path_and_target_reach(self):
        r=self.r
        self.assertIsNone(r["objectives"]["final_first_reach"])
        self.assertIsNone(r["objectives"]["intermediate_first_reach"])
        self.assertIsNone(r["geometry_review"]["source_path_selector"])
        self.assertTrue(r["geometry_review"]["path_comparisons"]["after_expansion"]["selected_trigger_included"])
    def test_cli_roundtrip(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        import subprocess,sys
        with TemporaryDirectory() as d:
            p=Path(d)/"request.json";out=Path(d)/"review.json"
            p.write_text(json.dumps(self.q,default=lambda x:x.isoformat()),encoding="utf-8")
            cmd=[sys.executable,"fede_m2_sequence416.py","--request",str(p),"--output",str(out)]
            subprocess.run(cmd,check=True,capture_output=True)
            self.assertEqual(json.loads(out.read_text(encoding="utf-8")),self.r)
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
