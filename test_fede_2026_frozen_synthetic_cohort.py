import unittest
from copy import deepcopy
from tempfile import TemporaryDirectory
from pathlib import Path
from datetime import timedelta
from fede_2026_frozen_synthetic_cohort import prepare,run,minute_bars
from fede_2026_synthetic_pipeline import path_digest
from fede_2026_opportunity_ledger_review import bounds,clock
from fede_b2026_bracket_replay import Bar
from test_fede_2026_mixed_synthetic_cohort import native
from test_fede_2026_synthetic_cohort import case as minute_case

def tape(a):
    ctx=a["context_packet"]["context"];b=a["prefix"]+a["bars"]
    return dict(day=ctx["day"],session=ctx["session"],feed_id=ctx["feed_id"],instrument="MNQ",
        seconds=30,kind="synthetic_control",bars=b,path_sha256=path_digest(b),evidence_ref="synthetic")

def align(a,t):
    ctx=a["context_packet"]["context"];start,_=bounds(ctx["day"],ctx["session"])
    a["bars"]=minute_bars(t["bars"])[(clock(ctx["as_of"])-start)//timedelta(minutes=1):]
    a["path_binding"]["path_sha256"]=path_digest(a["bars"]);return a

class FrozenCohortTests(unittest.TestCase):
    def setUp(self):
        tmp=TemporaryDirectory();self.addCleanup(tmp.cleanup);self.db=Path(tmp.name)/"synthetic.sqlite"
        self.n=native();self.t=tape(self.n);self.m=align(minute_case(),self.t)
    def execute(self,cases,tapes=None):
        ts=[self.t] if tapes is None else tapes
        _,h,_=prepare(tapes=ts,cases=cases)
        return run(self.db,tapes=ts,cases=cases,manifest_sha256=h)
    def test_chronology_order_independent_and_shared_budget(self):
        r=self.execute([self.n,self.m]);self.assertEqual([x["context"]["model"] for x in r["results"]],["M1","M3"])
        self.assertTrue(r["results"][0]["result"]["synthetic_slot_consumed"])
        self.assertEqual(r["results"][1]["result"]["status"],"synthetic_budget_blocked")
        rr=self.execute([self.m,self.n]);self.assertEqual(r["manifest_sha256"],rr["manifest_sha256"])
        self.assertTrue(all(x["result"]["idempotent_replay"] for x in rr["results"]))
    def test_same_clock_abstains_all_later_cases(self):
        other=align(minute_case(oid="b"),self.t)
        r=self.execute([self.n,other,self.m])
        self.assertEqual([x["result"]["blockers"] for x in r["results"]],[["simultaneous_opportunities_require_adjudication"]]*2+[["earlier_unresolved_cohort_decision"]])
        self.assertFalse(self.db.exists())
    def test_path_mismatch_preflight_no_writes(self):
        a=deepcopy(self.n);b=a["bars"][0];a["bars"][0]=Bar(b.start,100,102,99,100)
        a["path_binding"]["path_sha256"]=path_digest(a["bars"])
        with self.assertRaisesRegex(ValueError,"common tape"):self.execute([self.m,a])
        self.assertFalse(self.db.exists())
    def test_prefix_mismatch(self):
        a=deepcopy(self.n);b=a["prefix"][0];a["prefix"][0]=Bar(b.start,100,102,99,100)
        a["trigger"]["prefix_sha256"]=path_digest(a["prefix"])
        from test_fede_2026_m3_synthetic_bridge import refreeze
        refreeze(a)
        with self.assertRaisesRegex(ValueError,"Prefix differs"):self.execute([a])
    def test_manifest_mutation(self):
        _,h,_=prepare(tapes=[self.t],cases=[self.m,self.n])
        self.n["path_binding"]["evidence_ref"]="changed"
        with self.assertRaisesRegex(ValueError,"Frozen cohort"):run(self.db,tapes=[self.t],cases=[self.m,self.n],manifest_sha256=h)
        self.assertFalse(self.db.exists())
    def test_daily_mode_and_distinct_sessions(self):
        n=native("ASIA_PM");t=tape(n)
        r=self.execute([self.m,n],[self.t,t]);self.assertTrue(all(x["result"]["synthetic_slot_consumed"] for x in r["results"]))
    def test_unresolved_blocks_later(self):
        a=deepcopy(self.n);a["trigger"]["formation_index"]=0
        from test_fede_2026_m3_synthetic_bridge import refreeze
        refreeze(a)
        m=align(minute_case(offset=1,oid="later"),self.t)
        r=self.execute([m,a]);self.assertEqual(r["results"][1]["result"]["blockers"],["earlier_unresolved_cohort_decision"])
        self.assertFalse(self.db.exists())
    def test_wrong_tape_hash_and_historical(self):
        t=deepcopy(self.t);t["path_sha256"]="bad"
        with self.assertRaisesRegex(ValueError,"hash"):self.execute([self.m],[t])
        t=deepcopy(self.t);t["kind"]="historical"
        with self.assertRaisesRegex(ValueError,"synthetic"):self.execute([self.m],[t])
    def test_minute_only_tape_does_not_supply_native(self):
        t=deepcopy(self.t);t["seconds"]=60;t["bars"]=minute_bars(t["bars"]);t["path_sha256"]=path_digest(t["bars"])
        self.assertTrue(self.execute([self.m],[t])["results"][0]["result"]["synthetic_slot_consumed"])
        with self.assertRaisesRegex(ValueError,"Native 30s tape"):self.execute([self.n],[t])
    def test_one_daily_cross_session(self):
        m=align(minute_case(mode="one_daily"),self.t);n=native("ASIA_PM","one_daily");t=tape(n)
        r=self.execute([n,m],[t,self.t]);self.assertTrue(r["results"][0]["result"]["synthetic_slot_consumed"])
        self.assertEqual(r["results"][1]["result"]["status"],"synthetic_budget_blocked")
    def test_managed_minute_and_m3(self):
        from test_fede_2026_managed_synthetic import case
        m=align(case(),self.t)
        r=self.execute([m,self.n]);self.assertTrue(r["results"][0]["result"]["synthetic_slot_consumed"])
        self.assertIn("fills",r["results"][0]["result"]["numerical_result"])
        self.assertEqual(r["results"][1]["result"]["status"],"synthetic_budget_blocked")
    def test_no_fill_then_next_case_on_same_tape(self):
        n=native();t=tape(n);ctx=n["context_packet"]["context"]
        start,_=bounds(ctx["day"],ctx["session"])
        m=align(minute_case(),t);i=(clock(m["context_packet"]["context"]["as_of"])-start)//timedelta(seconds=30)
        # Change the minute entry open, not its subsequent half-minute open.
        b=t["bars"][i];t["bars"][i]=Bar(b.start,100.25,b.high,b.low,b.close)
        t["path_sha256"]=path_digest(t["bars"])
        n["prefix"]=t["bars"][:len(n["prefix"])]
        n["trigger"]["prefix_sha256"]=path_digest(n["prefix"])
        from test_fede_2026_m3_synthetic_bridge import refreeze
        refreeze(n);m=align(m,t)
        r=self.execute([m,n],[t]);self.assertEqual(r["results"][0]["result"]["status"],"synthetic_no_fill")
        self.assertTrue(r["results"][1]["result"]["synthetic_slot_consumed"])
