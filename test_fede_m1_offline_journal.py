import unittest,tempfile,sqlite3
from contextlib import closing
from pathlib import Path
from datetime import datetime,timedelta,timezone
from fede_m1_offline_journal import Journal,MODES,V2_MODES,V2_POLICY_SHA256,FLAGS
from fede_m1_offline_bracket import _plan_and_replay,economics
from fede_b2026_bracket_replay import Bar
from fede_2026_source_schedule import NY

CUT=datetime(2026,10,5,9,35,tzinfo=NY)
CONFIG=dict(manifest_sha256="a"*64,baseline_sha256="b"*64,economics=dict(equity_usd="10000",risk_percent="0.5",
    commission_round_trip_usd="1.50",slippage_ticks_per_side=1),budget_mode="one_each_session")
def group(cut,filled=False):
    cut=cut.astimezone(timezone.utc)
    if filled:
        bars=[Bar(cut+timedelta(minutes=i),100,103,99,101) for i in range(85)]
        r=_plan_and_replay(cut=cut,side=1,close_ticks=400,stop_ticks=392,target_ticks=412,
            terms=economics("10000","0.5","1.50",1),bars=bars)
    else:r=dict(status="no_eligible_scenario",**FLAGS)
    choice=dict(policy_sha256=V2_POLICY_SHA256,results=[dict(cut=cut.isoformat(),observer_payload_sha256="c"*64,source_conditions={"x":"unresolved"})])
    return {k:dict(r,spec_sha256=V2_MODES[k],eligibility=choice) for k in MODES}
def append(j,cut,r):
    return j.append(cut=cut,observer_payload_sha256="c"*64,history_sha256="d"*64,results=r)

class JournalTests(unittest.TestCase):
    def test_resume_backup_and_duplicates(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"j.db";b=Path(d)/"backup.db"
            r=group(CUT,True)
            with Journal(p,**CONFIG) as j:
                self.assertTrue(append(j,CUT,r))
                self.assertFalse(append(j,CUT,r))
                with self.assertRaises(ValueError):append(j,CUT,group(CUT))
                snap=j.snapshot()
                j.backup(b)
            with Journal(b,**CONFIG) as j:self.assertEqual(j.snapshot(),snap)
            with Journal(p,**CONFIG) as j:
                later=CUT+timedelta(minutes=1)
                budgets=j.restored_budgets()
                blocked={k:v.step(later,lambda: self.fail("Should block")) for k,v in budgets.items()}
                self.assertTrue(append(j,later,blocked))
                self.assertEqual(j.snapshot()["count"],2)
                with self.assertRaises(ValueError):append(j,later+timedelta(minutes=1),group(later+timedelta(minutes=1)))
    def test_tamper_and_configuration(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"j.db"
            with Journal(p,**CONFIG) as j:append(j,CUT,group(CUT))
            with self.assertRaises(ValueError):Journal(p,**dict(CONFIG,baseline_sha256="e"*64))
            with closing(sqlite3.connect(p)) as db:
                with db:db.execute("UPDATE decisions SET row_hash='wrong'")
            with self.assertRaises(ValueError):Journal(p,**CONFIG)
    def test_atomic_rejection(self):
        with tempfile.TemporaryDirectory() as d:
            with Journal(Path(d)/"j.db",**CONFIG) as j:
                r=group(CUT);r["partial_be"]=dict(r["partial_be"],trade_signal=True)
                with self.assertRaises(ValueError):append(j,CUT,r)
                self.assertEqual(j.snapshot()["count"],0)
                with self.assertRaises(ValueError):append(j,CUT,{k:dict(status="budget_consumed",**FLAGS) for k in MODES})
                self.assertEqual(j.snapshot()["count"],0)
