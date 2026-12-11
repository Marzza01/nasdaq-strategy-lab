import unittest
from datetime import timedelta
from fede_m1_offline_bracket import _plan_and_replay,economics,PARTIAL_SPEC_SHA256,BE_SPEC_SHA256,SPEC_SHA256
from fede_b2026_bracket_replay import Bar,Bracket,replay_bracket
from test_fede_m1_offline_bracket import CUT,path

class PartialBETests(unittest.TestCase):
    def simulate(self,first,second,*,side=1,equity="10000",mid=None):
        bars=path()
        bars[:2]=[Bar(CUT,*first),Bar(CUT+timedelta(minutes=1),*second)]
        return _plan_and_replay(cut=CUT,side=side,close_ticks=400,stop_ticks=400-side*8,
            target_ticks=400+side*12,terms=economics(equity,"0.5","1.50",1),bars=bars,
            auto_be_ticks=400+side*4 if mid is None else mid,partial_be=True)
    def test_partial_then_be(self):
        r=self.simulate((100,101.25,99,100.75),(100.75,101,100,100))
        s=r["scenario"]
        self.assertEqual((s["contracts"],s["partial_contracts_filled"],s["final_exit_contracts"],s["remaining_contracts"]),(7,3,4,0))
        self.assertEqual([f["contracts"] for f in s["exit_fills"]],[3,4])
        self.assertEqual([f["price_ticks"] for f in s["exit_fills"]],[403,400])
        self.assertEqual(s["net_usd"],-9.5)
        self.assertEqual(s["net_usd_exact"],"-19/2")
        self.assertEqual(s["commission_round_trip_usd"],10.5)
        self.assertEqual(s["reason"],"break_even_stop")
        self.assertFalse(r["execution_authorized"])
    def test_stop_first_before_partial(self):
        s=self.simulate((100,103,98,100),(100,103,99,101))["scenario"]
        self.assertEqual(s["partial_contracts_filled"],0)
        self.assertEqual(s["final_exit_contracts"],7)
        self.assertTrue(s["ambiguous_stop_target"])
        self.assertEqual(s["reason"],"stop")
        self.assertEqual(s["net_usd"],-45.5)
    def test_target_same_bar_and_gap(self):
        s=self.simulate((100,103,99,101),(100,103,99,101))["scenario"]
        self.assertEqual([f["price_ticks"] for f in s["exit_fills"]],[403,411])
        self.assertEqual(s["net_usd"],12.5)
        self.assertFalse(s["break_even_activated"])
        s=self.simulate((100,101.25,99,100.75),(98,100,98,99))["scenario"]
        self.assertEqual(s["reason"],"break_even_gap")
        self.assertEqual(s["partial_contracts_filled"],3)
        self.assertEqual(s["net_usd"],-27.5)
    def test_short_and_fallback(self):
        s=self.simulate((100,101,98.75,99.25),(99.25,100,99,99.5),side=-1)["scenario"]
        self.assertEqual(s["net_usd"],-9.5)
        self.assertEqual([f["price_ticks"] for f in s["exit_fills"]],[397,400])
        r=self.simulate((100,101.25,99,100.75),(100.75,101,100,100),equity="2000")
        self.assertEqual(r["plan"]["contracts"],1)
        self.assertEqual(r["partial_review"]["status"],"single_contract_auto_be_only")
        self.assertNotIn("exit_fills",r["scenario"])
        r=self.simulate((100,103,99,101),(100,103,99,101),mid=401)
        self.assertEqual(r["partial_review"]["status"],"no_valid_intermediate")
        self.assertEqual(r["scenario"]["reason"],"target")
    def test_invalid_partial_and_spec_identity(self):
        p=Bracket(CUT,1,98,103,1,1.5,contracts=7)
        for n in (-1,7,True):
            with self.assertRaises(ValueError):replay_bracket(p,path(),clock_policy="source_2026_research",auto_be_price=101,partial_contracts=n)
        with self.assertRaises(ValueError):replay_bracket(p,path(),clock_policy="source_2026_research",partial_contracts=3)
        self.assertEqual(len({SPEC_SHA256,BE_SPEC_SHA256,PARTIAL_SPEC_SHA256}),3)
