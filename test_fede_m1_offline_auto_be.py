import unittest
from datetime import timedelta
from fede_m1_offline_bracket import _plan_and_replay,economics,intermediate_level,BE_SPEC_SHA256,SPEC_SHA256
from fede_b2026_bracket_replay import Bar,Bracket,replay_bracket
from test_fede_m1_offline_bracket import CUT,path

class AutomaticBETests(unittest.TestCase):
    def replay(self,first,second,*,side=1,mid=404,slip=1):
        bars=path()
        bars[:2]=[Bar(CUT,*first),Bar(CUT+timedelta(minutes=1),*second)]
        return _plan_and_replay(cut=CUT,side=side,close_ticks=400,stop_ticks=400-side*8,target_ticks=400+side*12,
            terms=economics("10000","0.5","1.50",slip),bars=bars,auto_be_ticks=mid)
    def test_first_touch_and_next_bar(self):
        r=self.replay((100,101.25,99,100.75),(100.75,101,100,100))
        s=r["scenario"]
        self.assertEqual(s["reason"],"break_even_stop")
        self.assertEqual(s["break_even_activation_at"],(CUT+timedelta(minutes=1)).isoformat())
        self.assertEqual(s["net_usd"],-14)
        self.assertFalse(s["break_even_net_zero_guaranteed"])
        self.assertFalse(r["execution_authorized"])
    def test_stop_first_same_bar(self):
        r=self.replay((100,101.5,98,100),(100,103,99,101))
        self.assertEqual(r["scenario"]["reason"],"stop")
        self.assertFalse(r["scenario"]["break_even_activated"])
        self.assertTrue(r["scenario"]["break_even_trigger_touched_on_exit_bar"])
    def test_target_first_and_gap(self):
        r=self.replay((100,103,99,101),(100,103,99,101))
        self.assertEqual(r["scenario"]["reason"],"target")
        self.assertFalse(r["scenario"]["break_even_activated"])
        r=self.replay((100,101.5,99,100.75),(99,100,98.5,99))
        self.assertEqual(r["scenario"]["reason"],"break_even_gap")
        self.assertLess(r["scenario"]["net_usd"],-14)
    def test_short_symmetry(self):
        r=self.replay((100,101,98.75,99.25),(99.25,100,99,99.5),side=-1,mid=396)
        self.assertEqual(r["scenario"]["reason"],"break_even_stop")
        self.assertEqual(r["scenario"]["net_usd"],-14)
    def test_invalid_after_entry_and_no_intermediate(self):
        r=self.replay((100,103,99,101),(100,103,99,101),mid=401)
        self.assertEqual(r["automatic_be_review"]["status"],"not_between_actual_entry_and_target")
        self.assertEqual(r["scenario"]["reason"],"target")
        self.assertNotIn("automatic_be_hypothesis",r["scenario"])
        def l(i,d,scope):
            return dict(level_id=i,distance_ticks=d,references=[dict(scope=scope)])
        final=l("target",12,"observer_prefix")
        ladder=dict(levels=[l("htf",1,"htf"),l("near",4,"observer_prefix"),final])
        self.assertEqual(intermediate_level(ladder,final)["level_id"],"near")
        self.assertIsNone(intermediate_level(dict(levels=[final]),final))
        self.assertNotEqual(BE_SPEC_SHA256,SPEC_SHA256)
    def test_manual_and_auto_mutually_exclusive(self):
        b=Bracket(CUT,1,98,103,1,1.5,break_even_trigger_at=CUT+timedelta(minutes=1),break_even_trigger_price=101)
        with self.assertRaises(ValueError):replay_bracket(b,path(),clock_policy="source_2026_research",auto_be_price=101)
        with self.assertRaises(ValueError):replay_bracket(Bracket(CUT,1,98,103,1,1.5),path(),auto_be_price=101)
