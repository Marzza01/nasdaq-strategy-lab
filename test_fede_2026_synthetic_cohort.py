import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from datetime import timedelta
from copy import deepcopy
from concurrent.futures import ThreadPoolExecutor
from fede_2026_synthetic_cohort import process
from fede_2026_synthetic_pipeline import prepare,path_digest
from fede_2026_bound_context_review import context_identity,budget_binding
from fede_2026_risk_position_review import review_plan
from fede_b2026_bracket_replay import Bar
from test_fede_2026_synthetic_pipeline import fixture
from test_fede_2026_session_budget_review import prior_cov

def case(session="NY_AM",mode="one_each_session",offset=0,oid="a",side=1):
    a=fixture(session=session,side=side);q=a["context_packet"];ctx=q["context"];l=q["ledger_inputs"]
    cut=ctx["as_of"]+timedelta(minutes=offset)
    ctx.update(as_of=cut,opportunity_id=oid);l["as_of"]=cut
    l["budget_plan"]["value"]=mode
    if mode=="one_daily":l["prior_execution_coverage"]=prior_cov(l)
    for e in l["events"]:e["opportunity_id"]=oid
    for c in l["coverage"]:c["end"]=c["known_at"]=cut
    _,h=context_identity(ctx)
    q["budget_scope"]=budget_binding(context=ctx,ledger_inputs=l,known_at=cut,evidence_ref="synthetic",all_account_instruments=True)
    for v in list(q["conditions"].values())+[q["trigger_coverage"]]:v.update(context_sha256=h,available_at=cut)
    a["plan"].update(context_sha256=h,known_at=cut)
    r=review_plan(context_packet=q,plan=a["plan"])
    a["target"].update(context_sha256=h,risk_plan_sha256=r["risk_plan_sha256"],known_at=cut)
    p=prepare(context_packet=q,plan=a["plan"],target=a["target"])
    a["frozen_sha256"]=p["frozen_sha256"]
    a["bars"]=a["bars"][offset:]
    a["path_binding"].update(frozen_sha256=p["frozen_sha256"],path_sha256=path_digest(a["bars"]))
    return a

class CohortTests(unittest.TestCase):
    def setUp(self):
        self.tmp=TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.db=Path(self.tmp.name)/"synthetic.sqlite"
    def run_case(self,a,cohort="unit"):return process(self.db,cohort_id=cohort,**a)
    def test_persistent_session_budget(self):
        a=case();r=self.run_case(a);self.assertTrue(r["synthetic_slot_consumed"])
        r=self.run_case(case(offset=1,oid="b"));self.assertEqual(r["status"],"synthetic_budget_blocked")
        self.assertIsNone(r["numerical_result"])
        self.assertFalse(r["execution_authorized"])
    def test_two_sessions(self):
        self.assertTrue(self.run_case(case())["synthetic_slot_consumed"])
        self.assertTrue(self.run_case(case("ASIA_PM"))["synthetic_slot_consumed"])
    def test_daily_mode(self):
        self.assertTrue(self.run_case(case(mode="one_daily"))["synthetic_slot_consumed"])
        self.assertEqual(self.run_case(case("ASIA_PM","one_daily"))["status"],"synthetic_budget_blocked")
    def test_no_fill_leaves_slot(self):
        a=case();b=a["bars"][0];a["bars"][0]=Bar(b.start,100.25,101,99,100)
        a["path_binding"]["path_sha256"]=path_digest(a["bars"])
        self.assertEqual(self.run_case(a)["status"],"synthetic_no_fill")
        self.assertTrue(self.run_case(case(offset=1,oid="b"))["synthetic_slot_consumed"])
    def test_idempotent_and_mutation(self):
        a=case();self.run_case(a)
        self.assertTrue(self.run_case(a)["idempotent_replay"])
        a["path_binding"]["evidence_ref"]="different"
        with self.assertRaisesRegex(ValueError,"changed"):self.run_case(a)
    def test_out_of_order_and_mode(self):
        self.run_case(case(offset=1))
        with self.assertRaisesRegex(ValueError,"Chronological"):self.run_case(case(oid="b"))
        with self.assertRaisesRegex(ValueError,"mode"):self.run_case(case("ASIA_PM","one_daily"))
    def test_cohort_isolation(self):
        a=case();self.assertTrue(self.run_case(a,"a")["synthetic_slot_consumed"])
        self.assertTrue(self.run_case(a,"b")["synthetic_slot_consumed"])
    def test_concurrent_idempotency(self):
        a=case()
        with ThreadPoolExecutor(max_workers=2) as e:
            rs=list(e.map(lambda _:self.run_case(deepcopy(a)),range(2)))
        self.assertEqual(sum(r["idempotent_replay"] for r in rs),1)
    def test_invalid_path_rolls_back(self):
        a=case();a["path_binding"]["path_sha256"]="invalid"
        with self.assertRaisesRegex(ValueError,"hash"):self.run_case(a)
        self.assertTrue(self.run_case(case())["synthetic_slot_consumed"])
    def test_same_clock_not_arbitrarily_selected(self):
        self.run_case(case())
        with self.assertRaisesRegex(ValueError,"Chronological"):self.run_case(case(oid="b"))
    def test_blocked_path_still_validated(self):
        self.run_case(case());a=case(offset=1,oid="b");a["path_binding"]["feed_id"]="other"
        with self.assertRaisesRegex(ValueError,"identity"):self.run_case(a)
        self.assertEqual(self.run_case(case(offset=1,oid="b"))["status"],"synthetic_budget_blocked")
    def test_historical_not_persisted(self):
        a=case();a["path_binding"]["kind"]="historical"
        self.assertEqual(self.run_case(a)["status"],"abstain_or_review")
        self.assertFalse(self.db.exists())
    def test_schema_failure_rolls_back_and_closes(self):
        from unittest.mock import patch
        from fede_2026_synthetic_cohort import initialize
        import sqlite3
        def fail(db):
            initialize(db)
            raise RuntimeError("synthetic schema failure")
        with patch("fede_2026_synthetic_cohort.initialize",side_effect=fail):
            with self.assertRaisesRegex(RuntimeError,"schema failure"):self.run_case(case())
        from contextlib import closing
        with closing(sqlite3.connect(self.db)) as db:
            self.assertEqual(db.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall(),[])
        self.db.unlink()
        self.assertTrue(self.run_case(case())["synthetic_slot_consumed"])
