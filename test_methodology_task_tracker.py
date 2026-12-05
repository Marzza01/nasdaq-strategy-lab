import json
import unittest
from pathlib import Path
import pandas as pd
from fede_daily_bias_priority_review import build_review
from fabio_auction_acceptance_review import review

ROOT=Path(__file__).resolve().parent
R=ROOT/"reports"

class TestMethodologyTaskTracker(unittest.TestCase):
    def test_tracker_exact_order(self):
        d=json.loads((R/"methodology_task_tracker_2026-12-03.json").read_text(encoding="utf-8"))
        tasks=d["tasks"]
        self.assertEqual([x["id"] for x in tasks],[f"F{i:02d}" for i in range(1,11)]+[f"A{i:02d}" for i in range(1,11)]+[f"V{i:02d}" for i in range(1,9)])
        plan=d["execution_plan"]
        active=[x["id"] for x in tasks if x["status"]=="in_progress"]
        self.assertEqual(active,plan["active_task_ids"])
        self.assertEqual(plan["max_active_tasks"],1)
        self.assertLessEqual(len(active),plan["max_active_tasks"])
        self.assertTrue(all(x["status"] in {"pending","in_progress","blocked","complete"} for x in tasks))
        if any(t["status"]!="complete" for t in tasks if t["id"] in plan["phase_1"]["task_ids"]):
            self.assertTrue(all(x in plan["phase_1"]["task_ids"] for x in active))
        self.assertEqual(d["execution_plan"]["phase_order"],["Fede","Fabio","Mixto"])
        self.assertIn("all previously recorded evidence",d["execution_plan"]["queued_evidence_policy"])
        self.assertFalse(any("?" in x["task"] for x in tasks))
        for task in tasks:
            for path in task["evidence"]:
                self.assertTrue((ROOT/path).is_file(),path)

    def test_bias_archive_causal(self):
        rows=json.loads((R/"fede_daily_bias_priority_review_2026-12-03.json").read_text())
        self.assertEqual(len(rows),6)
        self.assertEqual(len({r["sweep_group_id"] for r in rows}),6)
        for row in rows:
            self.assertFalse(row["gate"]["eligible_for_candidate_review"])
            self.assertTrue(all(v=="" for v in row["manual_annotations"].values()))
            for tf in row["timeframes"].values():
                self.assertLessEqual(pd.Timestamp(tf["prewindow_end"]),pd.Timestamp(row["prewindow_at"]))
                self.assertLessEqual(pd.Timestamp(tf["decision_end"]),pd.Timestamp(row["decision_at"]))

    def test_bias_rejects_future(self):
        p=pd.read_csv(R/"fede_daily_bias_review_264.csv",keep_default_na=False)
        e=pd.read_csv(R/"fede_b2026_priority_event_time_context_2026-11-30.csv")
        e.loc[0,"tf_15m_entry_bucket_end"]="2099-01-01T10:00:00-05:00"
        with self.assertRaises(ValueError):
            build_review(p,e)

    def test_volume_and_delta_conservation(self):
        r=pd.read_csv(R/"fabio_auction_acceptance_review_2026-12-03.csv",keep_default_na=False)
        self.assertEqual(len(r),77)
        for field in ("volume","delta"):
            self.assertTrue((r[[f"{s}_{field}" for s in ("above","inside_or_at","below")]].sum(axis=1)==r[field]).all())
        self.assertTrue((pd.to_datetime(r.reference_available_et,utc=True)<pd.to_datetime(r.decision_et,utc=True)).all())
        self.assertTrue((r.regime_manual=="").all())
        self.assertTrue((r.acceptance_manual=="").all())
        self.assertFalse(r.eligible_for_trade_signal.any())
