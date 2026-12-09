import json
import unittest
from datetime import datetime,timedelta,timezone
from fede_2026_model_review_contract import review,build,PUBLIC,MODELS,SHARED,SPECIFIC

CUT=datetime(2026,11,10,1,15,tzinfo=timezone.utc) # 20:15 NY previous day

def a(value,when=CUT):
    return {"value":value,"available_at":when,"evidence_ref":"synthetic-test-fixture"}

def case(model="M1",seconds=60):
    return dict(decision=CUT,opportunities={k:a("available" if k==model else "no_entry") for k in MODELS},
        trade_taken=a(False),day_suitable=a(True),trigger_seconds=seconds,coverage=a("complete_reconciled"),
        conditions={model:{k:a("confirmed") for k in SHARED+SPECIFIC[model]}})

class ModelReviewContractTests(unittest.TestCase):
    def test_all_models_manual_only(self):
        for m in MODELS:
            r=review(**case(m,30 if m=="M3" else 60))
            self.assertEqual(r["status"],"manual_case_review_ready")
            self.assertEqual(r["candidate_for_review"],m)
            self.assertEqual(r["blockers"],[])
            self.assertEqual(r["source_window"],"asia_pm_2000_2130")
            self.assertEqual(r["ny_calendar_date"],"2026-11-09")
            for field in ("execution_authorized","trade_signal","backtest_trade","live_order"):
                self.assertFalse(r[field])

    def test_unresolved_and_missed(self):
        q=case("M3")
        q["opportunities"]["M1"]=None
        r=review(**q)
        self.assertIsNone(r["candidate_for_review"])
        self.assertIn("opportunity_review_unresolved",r["blockers"])
        q["opportunities"]["M1"]=a("missed")
        r=review(**q)
        self.assertIn("eligibility_after_missed_unresolved",r["blockers"])
        self.assertEqual(r["candidate_for_review"],"M3")

    def test_shared_and_specific_require_manual_evidence(self):
        for m in MODELS:
            q=case(m)
            q["conditions"][m].pop(SPECIFIC[m][0])
            self.assertIn("review_condition_unresolved",review(**q)["blockers"])
            q["conditions"][m][SPECIFIC[m][0]]=a("rejected")
            self.assertIn("review_condition_rejected",review(**q)["blockers"])
        q=case("M2")
        # Opening manipulation is not a universal M2 prerequisite.
        self.assertNotIn("opening_manipulation",review(**q)["condition_states"]["M2"])

    def test_coverage_budget_and_day(self):
        for state in (None,a("unavailable"),a("incomplete"),a("complete_unreconciled")):
            q=case("M3",30);q["coverage"]=state
            self.assertIn("trigger_data_not_reconciled",review(**q)["blockers"])
        q=case();q["trade_taken"]=a(True)
        self.assertIn("session_budget_consumed",review(**q)["blockers"])
        q=case();q["day_suitable"]=a(False)
        self.assertIn("unsuitable_day",review(**q)["blockers"])

    def test_multiple_available(self):
        q=case();q["opportunities"]["M2"]=a("available")
        self.assertIn("multiple_available_models_need_selection",review(**q)["blockers"])
        self.assertIn("selection_conflicts_with_source_order",review(**q,same_clock_selection=a("M2"))["blockers"])
        self.assertEqual(review(**q,same_clock_selection=a("M1"))["status"],"manual_case_review_ready")

    def test_future_evidence_and_shape(self):
        q=case();q["coverage"]=a("complete_reconciled",CUT+timedelta(seconds=1))
        with self.assertRaisesRegex(ValueError,"Future evidence"): review(**q)
        q=case();q["trade_taken"]=a(0)
        with self.assertRaises(ValueError): review(**q)
        q=case();q["coverage"]["evidence_ref"]=""
        with self.assertRaises(ValueError): review(**q)

    def test_preparation_legacy_and_boundary(self):
        for cut in (datetime(2026,11,10,0,45,tzinfo=timezone.utc),
                    datetime(2026,11,10,2,30,tzinfo=timezone.utc),
                    datetime(2026,11,10,13,30,tzinfo=timezone.utc)):
            q=case();q["decision"]=cut
            for k in ("trade_taken","day_suitable","coverage"):q[k]["available_at"]=cut
            for group in (q["opportunities"],q["conditions"]["M1"]):
                for v in group.values():v["available_at"]=cut
            self.assertIn("outside_source_operating_window",review(**q)["blockers"])

    def test_archive_no_promotion(self):
        r=build()
        self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual(r["dates"],132)
        self.assertEqual(r["counts"],{"inversions":2573,"abstain_or_review":2573,
            "blocker_session_trade_status_unresolved":2573,"blocker_day_conditions_unresolved":2573,
            "blocker_trigger_data_not_reconciled":2573,"blocker_opportunity_review_unresolved":2573})
        self.assertEqual((r["signals"],r["backtest_trades"]),(0,0))
