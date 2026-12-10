import unittest
from datetime import datetime,timedelta,timezone
from fede_bpr_geometry_review import review_pair
from fede_b2026_bracket_replay import Bar,Bracket,replay_bracket
from fede_2026_model_review_contract import SHARED,SPECIFIC
from fede_2026_ifvg import IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026

def bars():
    t=datetime(2026,8,20,13,tzinfo=timezone.utc)
    return [dict(timestamp=t+timedelta(minutes=i),open=l,high=h,low=l,close=h)
            for i,(l,h) in enumerate(((98,100),(99,103),(104,106),(100,105),(98,101)))]

class BlockerClosureTests(unittest.TestCase):
    def test_general_bpr(self):
        b=bars();r=review_pair(bars=b,timeframe_minutes=1,as_of=b[-1]["timestamp"]+timedelta(minutes=1),first_index=2,second_index=4)
        self.assertEqual(r["status"],"opposing_fvg_overlap")
        self.assertEqual((r["overlap_lower"],r["overlap_upper"]),(101,104))
        self.assertIsNone(r["source_vpr_equivalence"])
        self.assertFalse(r["execution_authorized"])
    def test_future_and_gaps(self):
        b=bars()
        for x,cut in ((b,b[-1]["timestamp"]),(b[:3]+b[4:],b[-1]["timestamp"]+timedelta(minutes=1))):
            with self.assertRaises(ValueError):review_pair(bars=x,timeframe_minutes=1,as_of=cut,first_index=2,second_index=4)
    def test_no_overlap(self):
        b=bars()
        for i,x in enumerate(b):x.update(open=100+3*i,low=100+3*i,high=101+3*i,close=101+3*i)
        r=review_pair(bars=b,timeframe_minutes=1,as_of=b[-1]["timestamp"]+timedelta(minutes=1),first_index=2,second_index=4)
        self.assertEqual(r["status"],"no_positive_opposing_overlap")
    def test_evening_research_mode(self):
        t=datetime.fromisoformat("2026-08-20T21:28:00-04:00")
        p=Bracket(t,1,98,102,1,1.0)
        b=[Bar(t,100,101,99,100),Bar(t+timedelta(minutes=1),100,103,99,102)]
        with self.assertRaises(ValueError):replay_bracket(p,b)
        r=replay_bracket(p,b,clock_policy="source_2026_research")
        self.assertEqual(r["reason"],"target")
        self.assertEqual(r["net_usd"],2.0)
        self.assertEqual(r["source_window"],"asia_pm_2000_2130")
        self.assertFalse(r["execution_authorized"])
    def test_morning_legacy_rejected_by_source_mode(self):
        t=datetime.fromisoformat("2026-08-20T09:28:00-04:00")
        p=Bracket(t,1,98,102,0,0)
        b=[Bar(t+timedelta(minutes=i),100,101,99,100) for i in range(2)]
        self.assertEqual(replay_bracket(p,b)["reason"],"window_close")
        with self.assertRaises(ValueError):replay_bracket(p,b,clock_policy="source_2026_research")
    def test_ny_equivalence_and_strict_policy(self):
        t=datetime.fromisoformat("2026-08-20T10:58:00-04:00")
        p=Bracket(t,1,98,102,1,1)
        b=[Bar(t+timedelta(minutes=i),100,103,99,100) for i in range(2)]
        a=replay_bracket(p,b);r=replay_bracket(p,b,clock_policy="source_2026_research")
        self.assertEqual({k:r[k] for k in a},a)
        with self.assertRaises(ValueError):replay_bracket(p,b,clock_policy="unknown")
        with self.assertRaises(ValueError):replay_bracket(p,b[:1],clock_policy="source_2026_research")
    def test_source_gate_not_weakened(self):
        self.assertFalse(IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026)
        self.assertFalse(any("vpr" in x.lower() or "bpr" in x.lower() for x in SHARED+tuple(y for v in SPECIFIC.values() for y in v)))
