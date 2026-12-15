"""Historical Day31 plan acceptance: no conversion to 2026 risk gates."""
import csv,hashlib,io,unittest
from copy import deepcopy
from datetime import timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from fede_day31_plan_review import review,audit_context
from fede_local_journal_store import JournalStore,digest
from test_fede_historical_journal_review import fixture,T

def ctx(t):
    return dict(known_at=t,evidence_ref="fixture",news_exception=None,perfect_setup=None,am_accumulated=None,
        lunch_distribution=None,aligned_bias=True,ifvg=True,cisd=None,news_coverage=True,news_events=[])

class Day31Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.db=JournalStore(Path(self.tmp.name)/"test.db");self.addCleanup(self.db.close)
        self.q=fixture();self.cut=T+timedelta(hours=10)
        self.base=dict(usd="4000",known_at=T-timedelta(hours=1),evidence_ref="fixture",account_scope="synthetic")
        self.cover=dict(all_entries_reported=True,known_at=self.cut,evidence_ref="fixture",account_scope="synthetic")
    def save(self,n=1,risk="20",session="NY_AM",shift=0):
        q=deepcopy(self.q);q["session"]=session;q["as_of"]=self.cut;q["trades"]=[]
        for i in range(n):
            x=deepcopy(self.q["trades"][0]);x["trade_id"]=session+str(i);x["planned_risk_usd"]=risk
            d=timedelta(minutes=shift+5*i);x["order"]["requested_at"]+=d
            for f in [x["entry_fill"],*x["exit_fills"]]:
                f["at"]+=d;f["known_at"]+=d
            q["trades"].append(x)
        if not n:q.update(status="no_trade_reported",reason="no setup")
        return self.db.save(record=q,expected_revision=0)
    def run_review(self,contexts=None):
        return review(store=self.db,day=self.q["day"],as_of=self.cut,risk_base=self.base,coverage=self.cover,contexts=contexts or {})
    def test_original_sources(self):
        p=Path(__file__).parent/"Fede/Bootcamp_50_Lessons/BOOTCAMP_50_LECCIONES_TRANSCRIPCIONES_2026-12-07.zip"
        with ZipFile(p) as z:
            rows=list(csv.DictReader(io.StringIO(z.read("00_INDEX/INDICE_50_LECCIONES.csv").decode("utf-8-sig"))))
            for day,vid,vtt,txt in [
                ("31","8-gG13AyuSA","0228cbf748902a021f2ebe6177e70b177b84732e43802b05b38020bec39e44c1","9882388fbdfc1ab7ac36f168214f943fdad34ea70e799413ecacfdf9e4be7770"),
                ("23","WYHsyIX40XU","2132f54ce2e18dfb6507a735237c43a27937159c005cccadc5756af3bfdd58a3","23ea5ea3b0659197a6be3a4850effd8bb0a2cdc77d19a5d58ee36e219ac49e46")]:
                r=next(r for r in rows if r["day"]==day);self.assertEqual(r["video_id"],vid)
                for k,h in (("vtt_file",vtt),("txt_file",txt)):self.assertEqual(hashlib.sha256(z.read(r[k])).hexdigest(),h)
    def test_two_entries_exact_risk_and_no_2026_transfer(self):
        self.save(2);before=self.db.list_records();r=self.run_review()
        self.assertEqual(r["known_planned_risk_percent"],"1");self.assertEqual(r["daily_risk_status"],"within_limit_on_declared_scope")
        self.assertEqual(r["daily_count_status"],"within_limit_on_declared_scope")
        self.assertTrue(all(t["risk_status"]=="matches_half_percent" for t in r["trades"]))
        self.assertEqual(r["review_sha256"],digest({k:v for k,v in r.items() if k!="review_sha256"}))
        self.assertEqual(before,self.db.list_records());self.assertIsNone(r["actual_trade_count"])
        self.assertFalse(r["applies_to_2026"])
    def test_third_entry_and_excess_risk_cross_session(self):
        self.save(2);self.save(1,"24","NY_PM",240);r=self.run_review()
        self.assertEqual(r["supplied_entry_count"],3);self.assertEqual(r["known_planned_risk_percent"],"8/5")
        self.assertIn("more_than_two_supplied_entries",r["violations"])
        self.assertIn("supplied_planned_risk_exceeds_one_percent",r["violations"])
        self.assertIn("above_half_percent:NY_PM0",r["violations"])
    def test_missing_risk_and_coverage_not_zero(self):
        self.assertEqual(self.run_review()["daily_count_status"],"unresolved")
        self.save(1,None);self.cover["all_entries_reported"]=None;r=self.run_review()
        self.assertEqual(r["missing_risk_entries"],1);self.assertEqual(r["daily_risk_status"],"unresolved")
        self.assertEqual(r["daily_count_status"],"unresolved")
    def test_news_relevance_afternoon_not_blanket_ban(self):
        e=T+timedelta(minutes=1);c=ctx(e)
        news=dict(event_id="FOMC",currency="USD",impact="red",scheduled_at=T+timedelta(hours=4),
            schedule_known_at=T-timedelta(hours=1),release_at=None,release_known_at=None,evidence_ref="fixture",relevant_to_entry=False)
        c["news_events"]=[news];r=audit_context(e,c);self.assertEqual(r["news_status"],"no_conflict_in_declared_news")
        news["relevant_to_entry"]=True;r=audit_context(e,c);self.assertEqual(r["news_status"],"reported_violation")
        news["relevant_to_entry"]=None;self.assertEqual(audit_context(e,c)["news_status"],"unresolved")
        news["relevant_to_entry"]=True;news.update(release_at=e,release_known_at=e+timedelta(seconds=1))
        with self.assertRaises(ValueError):audit_context(e,c)
    def test_exceptions_are_manual(self):
        for t,kind in ((T-timedelta(hours=1),"premarket"),(T+timedelta(hours=1,minutes=30),"lunch")):
            c=ctx(t);r=audit_context(t,c);self.assertEqual(r["window"],kind);self.assertEqual(r["window_status"],"exception_unresolved")
            c.update(am_accumulated=True,lunch_distribution=True,news_exception=True,perfect_setup=True)
            if kind=="premarket":c["news_events"]=[dict(event_id="CPI",currency="USD",impact="red",scheduled_at=t-timedelta(minutes=1),schedule_known_at=t-timedelta(hours=1),release_at=t-timedelta(minutes=1),release_known_at=t-timedelta(minutes=1),evidence_ref="fixture",relevant_to_entry=True)]
            self.assertEqual(audit_context(t,c)["window_status"],"exception_declared_not_certified")
        c=ctx(T);c.update(aligned_bias=False,ifvg=False,cisd=False)
        self.assertEqual(audit_context(T,c)["violations"],["counter_bias_declared","both_ifvg_cisd_absent"])
    def test_coverage_and_news_clocks_do_not_backdate(self):
        self.save();self.cover["known_at"]=self.cut-timedelta(seconds=1)
        r=self.run_review();self.assertFalse(r["declared_complete_scope"])
        self.assertFalse(r["coverage_declared_at_cut"]);self.assertEqual(r["daily_count_status"],"unresolved")
        e=T+timedelta(minutes=1);c=ctx(e-timedelta(seconds=30))
        c["news_events"]=[dict(event_id="late",currency="USD",impact="red",scheduled_at=e,
            schedule_known_at=e-timedelta(seconds=15),release_at=None,release_known_at=None,
            evidence_ref="fixture",relevant_to_entry=True)]
        with self.assertRaisesRegex(ValueError,"schedule known after declared context"):audit_context(e,c)
        c["news_events"][0].update(schedule_known_at=T,release_at=T,release_known_at=e-timedelta(seconds=15))
        with self.assertRaisesRegex(ValueError,"Release not known at declared context"):audit_context(e,c)

    def test_scope_clock_and_no_mutation(self):
        self.save();e=T+timedelta(minutes=1);c=ctx(e)
        r=self.run_review({"NY_AM0":c});self.assertEqual(r["trades"][0]["context"]["window"],"regular_am")
        with self.assertRaises(ValueError):self.run_review({"foreign":c})
        c["known_at"]=e+timedelta(seconds=1)
        with self.assertRaises(ValueError):self.run_review({"NY_AM0":c})
        self.base["known_at"]=e+timedelta(seconds=1)
        with self.assertRaises(ValueError):self.run_review()

if __name__=="__main__":unittest.main()
