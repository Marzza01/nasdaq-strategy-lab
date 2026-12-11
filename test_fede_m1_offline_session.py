import unittest
from datetime import datetime,timedelta
from fede_2026_source_schedule import NY
from fede_m1_offline_session import ResearchBudget,FLAGS
from fede_m1_offline_bracket import economics,_plan_and_replay
from fede_b2026_bracket_replay import Bar

AM=datetime(2026,9,16,9,33,tzinfo=NY)
PM=datetime(2026,9,16,20,3,tzinfo=NY)
def simulate(cut,loss):
    end=cut.replace(hour=11,minute=0) if cut.hour<12 else cut.replace(hour=21,minute=30)
    bars=[Bar(cut+timedelta(minutes=i),100,103,98 if loss else 99,101) for i in range((end-cut)//timedelta(minutes=1))]
    return _plan_and_replay(cut=cut,side=1,close_ticks=400,stop_ticks=392,target_ticks=412,
        terms=economics("10000","0.5","1.50",1),bars=bars)
def forbidden():raise AssertionError("Consumed budget invoked simulator")

class ResearchBudgetTests(unittest.TestCase):
    def test_one_daily_win_and_loss(self):
        for loss in (False,True):
            b=ResearchBudget("one_daily")
            r=b.step(AM,lambda:simulate(AM,loss))
            self.assertEqual(r["scenario"]["reason"],"stop" if loss else "target")
            self.assertEqual(b.step(AM+timedelta(minutes=1),forbidden)["status"],"budget_consumed")
            self.assertEqual(b.step(PM,forbidden)["status"],"budget_consumed")
            nxt=AM+timedelta(days=1)
            self.assertEqual(b.step(nxt,lambda:simulate(nxt,False))["status"],"offline_bracket_scenario")
    def test_one_each_session(self):
        b=ResearchBudget("one_each_session")
        b.step(AM,lambda:simulate(AM,True))
        self.assertEqual(b.step(AM+timedelta(minutes=1),forbidden)["status"],"budget_consumed")
        self.assertEqual(b.step(PM,lambda:simulate(PM,False))["status"],"offline_bracket_scenario")
        self.assertEqual(b.step(PM+timedelta(minutes=1),forbidden)["status"],"budget_consumed")
    def test_unfilled_and_chronology(self):
        b=ResearchBudget("one_daily")
        b.step(AM,lambda:dict(status="opening_risk_exceeds_budget",**FLAGS))
        with self.assertRaises(ValueError):b.step(AM,forbidden)
        cut=AM+timedelta(minutes=1)
        self.assertEqual(b.step(cut,lambda:simulate(cut,False))["status"],"offline_bracket_scenario")
        with self.assertRaises(ValueError):b.step(AM,forbidden)
        with self.assertRaises(ValueError):ResearchBudget("unknown")
        with self.assertRaises(ValueError):ResearchBudget("one_daily").step(AM,lambda:dict(FLAGS,status="no_eligible_scenario",trade_signal=True))
