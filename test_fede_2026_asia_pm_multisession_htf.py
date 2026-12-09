import json
import unittest
from datetime import datetime,date,timedelta,timezone
from fede_2026_asia_pm_multisession_htf import build,PUBLIC,history_dates,collect_pivots,state
from fede_2026_asia_pm_prior_htf import start_for

ORIGIN=datetime(2026,8,2,22,tzinfo=timezone.utc)
def bar(i,h):
    return {"timestamp":ORIGIN+timedelta(minutes=i),"open":99,"high":h,"low":98,"close":99}

class MultisessionHTFTests(unittest.TestCase):
    def test_reproducible(self):
        r,days=build()
        self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual(r["counts"],{"dates":132,"dates_with_ten_full_prior_sessions":92,
            "inversions":2573,"any_4h_sufficient":2283,"any_4h_aligned":1213,
            "any_4h_opposed":1147,"4h_both_aligned_and_opposed":319})
        self.assertEqual(r["history_dates_by_count"],{**{str(i):4 for i in range(10)},"10":92})
        self.assertEqual(r["boundary_policy_comparison"]["240m_w1"],
            {"same_state":1582,"different_state":991,"opposite_directions":57,
             "within_insufficient_adjacent_sufficient":133})
        self.assertEqual(r["boundary_policy_comparison"]["240m_w2"],
            {"same_state":539,"different_state":2034,"opposite_directions":0,
             "within_insufficient_adjacent_sufficient":1931})
        for cfg in r["configurations"].values():
            self.assertEqual(sum(v for k,v in cfg.items() if k.startswith("state_") and k!="state_changed_since_open"),2573)
        for day in days:
            d=date.fromisoformat(day["research_date"])
            origin=start_for(d).astimezone(timezone.utc)
            prior=day["prior_full_observed_dates"]
            self.assertEqual(prior,sorted(set(prior)))
            self.assertLessEqual(len(prior),10)
            self.assertTrue(all(x<day["research_date"] for x in prior))
            for x in day["records"]:
                self.assertIsNone(x["model"])
                self.assertIsNone(x["selected_htf"])
                self.assertFalse(x["execution_authorized"])
                self.assertEqual(len(x["snapshots"]),12)
                for cfg in x["snapshots"].values():
                    for phase,cut in (("at_open",120),("at_decision",x["decision"])):
                        z=cfg[phase]
                        for ref in z["refs"]:
                            self.assertLess(datetime.fromisoformat(ref["pivot"]),datetime.fromisoformat(ref["available"]))
                            self.assertLessEqual(datetime.fromisoformat(ref["available"]),origin+timedelta(minutes=cut))
        self.assertFalse(r["calendar_validated"])
        self.assertFalse(r["htf_trend_adjudicated"])
        self.assertFalse(r["raw_prices_published"])
        self.assertEqual((r["signals"],r["backtest_trades"]),(0,0))

    def test_history_stops_at_incomplete(self):
        days=[date(2026,8,3)+timedelta(days=i) for i in range(5)]
        sessions={d:[] for d in days}
        sessions[days[1]]=None
        self.assertEqual(history_dates(days,sessions,4),days[2:4])
        self.assertEqual(history_dates(days,sessions,4,1),days[3:4])
        self.assertEqual(history_dates(days,sessions,2),[])

    def test_cross_session_confirmation_never_backdated(self):
        groups=[[bar(0,100),bar(1,110)],[bar(60,100),bar(61,101)]]
        self.assertEqual(collect_pivots(groups,1,1,"within_session"),[])
        refs=collect_pivots(groups,1,1,"adjacent_observed_buckets")
        high=next(r for r in refs if r["side"]==1)
        self.assertEqual(high["pivot"],ORIGIN+timedelta(minutes=1))
        self.assertEqual(high["available"],ORIGIN+timedelta(minutes=61))
        self.assertEqual(state(refs,ORIGIN+timedelta(minutes=60))["refs"],[])
        self.assertEqual(len(state(refs,ORIGIN+timedelta(minutes=61))["refs"]),1)

    def test_no_partial_bucket_and_unknown_policy(self):
        self.assertEqual(collect_pivots([[bar(i,110 if 2<=i<4 else 100) for i in range(5)]],2,1,"within_session"),[])
        with self.assertRaises(ValueError):
            collect_pivots([],1,1,"invalid")
