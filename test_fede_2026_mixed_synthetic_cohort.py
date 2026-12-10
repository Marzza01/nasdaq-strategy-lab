import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from contextlib import closing
from copy import deepcopy
from concurrent.futures import ThreadPoolExecutor
import sqlite3
from fede_2026_synthetic_cohort import process,process_m3
from fede_2026_synthetic_pipeline import _prepare_for_cadence,path_digest
from fede_2026_bound_context_review import context_identity,budget_binding
from fede_2026_risk_position_review import review_plan
from fede_b2026_bracket_replay import Bar
from test_fede_2026_synthetic_cohort import case as minute_case
from test_fede_2026_m3_synthetic_bridge import case as native_case,refreeze
from test_fede_2026_session_budget_review import prior_cov

def native(session="NY_AM",mode="one_each_session",oid="native",side=1):
    a=native_case(side,session);q=a["context_packet"];ctx=q["context"];l=q["ledger_inputs"];cut=ctx["as_of"]
    ctx["opportunity_id"]=oid;l["budget_plan"]["value"]=mode
    if mode=="one_daily":l["prior_execution_coverage"]=prior_cov(l)
    for e in l["events"]:e["opportunity_id"]=oid
    _,h=context_identity(ctx)
    q["budget_scope"]=budget_binding(context=ctx,ledger_inputs=l,known_at=cut,evidence_ref="synthetic",all_account_instruments=True)
    for v in list(q["conditions"].values())+[q["trigger_coverage"]]:v["context_sha256"]=h
    a["plan"]["context_sha256"]=h
    r=review_plan(context_packet=q,plan=a["plan"])
    a["target"].update(context_sha256=h,risk_plan_sha256=r["risk_plan_sha256"])
    base=_prepare_for_cadence(**{k:a[k] for k in ("context_packet","plan","target")},seconds=30)
    a["management"]["base_frozen_sha256"]=base["frozen_sha256"]
    a["trigger"]["context_sha256"]=h;refreeze(a);return a

class MixedCohortTests(unittest.TestCase):
    def setUp(self):
        t=TemporaryDirectory();self.addCleanup(t.cleanup);self.db=Path(t.name)/"synthetic.sqlite"
    def m(self,a):return process(self.db,cohort_id="mixed",**a)
    def n(self,a):return process_m3(self.db,cohort_id="mixed",**a)
    def test_minute_then_native_blocked(self):
        self.assertTrue(self.m(minute_case())["synthetic_slot_consumed"])
        r=self.n(native());self.assertEqual(r["status"],"synthetic_budget_blocked")
        self.assertFalse(r["source_trigger_adjudicated"]);self.assertIsNone(r["numerical_result"])
        self.assertTrue(self.n(native())["idempotent_replay"])
    def test_native_then_minute_blocked(self):
        r=self.n(native());self.assertTrue(r["synthetic_slot_consumed"])
        self.assertEqual(r["numerical_result"]["net_usd_exact"],"-5/2")
        self.assertEqual(self.m(minute_case(offset=1,oid="later"))["status"],"synthetic_budget_blocked")
    def test_daily_and_session_modes_across_routes(self):
        self.assertTrue(self.m(minute_case(mode="one_daily"))["synthetic_slot_consumed"])
        self.assertEqual(self.n(native("ASIA_PM","one_daily"))["status"],"synthetic_budget_blocked")
        self.db=self.db.with_name("other.sqlite")
        self.assertTrue(self.n(native())["synthetic_slot_consumed"])
        self.assertTrue(self.m(minute_case("ASIA_PM"))["synthetic_slot_consumed"])
    def test_native_no_fill_does_not_consume(self):
        a=native();b=a["bars"][0];a["bars"][0]=Bar(b.start,100.25,101,99,100)
        a["path_binding"]["path_sha256"]=path_digest(a["bars"])
        self.assertEqual(self.n(a)["status"],"synthetic_no_fill")
        self.assertTrue(self.m(minute_case(offset=1,oid="later"))["synthetic_slot_consumed"])
    def test_native_duplicate_and_mutation(self):
        a=native();r=self.n(a);self.assertTrue(r["persistent_synthetic_record"])
        self.assertTrue(self.n(a)["idempotent_replay"])
        a["path_binding"]["evidence_ref"]="changed"
        with self.assertRaisesRegex(ValueError,"changed"):self.n(a)
    def test_invalid_native_path_even_when_budget_consumed(self):
        self.m(minute_case());a=native();a["bars"].pop();a["path_binding"]["path_sha256"]=path_digest(a["bars"])
        with self.assertRaisesRegex(ValueError,"coverage"):self.n(a)
        self.assertEqual(self.n(native())["status"],"synthetic_budget_blocked")
    def test_historical_and_unresolved_not_persisted(self):
        a=native();a["path_binding"]["kind"]="historical"
        self.assertEqual(self.n(a)["status"],"abstain_or_review");self.assertFalse(self.db.exists())
        a=native();a["trigger"]["formation_index"]=0;refreeze(a)
        self.assertEqual(self.n(a)["status"],"abstain_or_review");self.assertFalse(self.db.exists())
    def test_native_concurrent_duplicate(self):
        a=native()
        with ThreadPoolExecutor(max_workers=2) as e:r=list(e.map(lambda _:self.n(deepcopy(a)),range(2)))
        self.assertEqual(sum(x["idempotent_replay"] for x in r),1)
        with closing(sqlite3.connect(self.db)) as db:
            self.assertEqual(db.execute("SELECT count(*),sum(consumed) FROM synthetic_results").fetchone(),(1,1))
    def test_chronology_and_shared_opportunity_id(self):
        self.n(native())
        with self.assertRaisesRegex(ValueError,"Chronological"):self.m(minute_case())
        with self.assertRaisesRegex(ValueError,"Opportunity"):self.m(minute_case(offset=1,oid="native"))
    def test_m2_shares_native_slot(self):
        from test_fede_2026_synthetic_pipeline import fixture
        self.assertTrue(self.m(fixture("M2"))["synthetic_slot_consumed"])
        self.assertEqual(self.n(native())["status"],"synthetic_budget_blocked")
    def test_native_prior_unresolved_not_persisted(self):
        a=native();q=a["context_packet"];ctx=q["context"];l=q["ledger_inputs"];cut=ctx["as_of"]
        prior={**l["events"][0],"opportunity_id":"prior-m1","model":"M1"}
        l["events"].insert(0,prior)
        q["budget_scope"]=budget_binding(context=ctx,ledger_inputs=l,known_at=cut,evidence_ref="synthetic",all_account_instruments=True)
        base=_prepare_for_cadence(**{k:a[k] for k in ("context_packet","plan","target")},seconds=30)
        a["management"]["base_frozen_sha256"]=base["frozen_sha256"];refreeze(a)
        r=self.n(a);self.assertEqual(r["status"],"abstain_or_review")
        self.assertFalse(self.db.exists());self.assertIsNone(r["numerical_result"])
