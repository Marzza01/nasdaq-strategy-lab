import json
import unittest
from fede_2026_asia_pm_smt import build, PUBLIC, first_breach, state_at, compare_level, SYMBOLS
from fede_2026_asia_pm_candidates import OPEN, END

class AsiaPMSmtTests(unittest.TestCase):
    def test_real_report(self):
        report,detail=build()
        self.assertEqual(report,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual(report["counts"],{"dates":132,"all_three_contiguous_prefixes":125,
            "all_three_full_prior_sessions":121,"reclaim_references":152,"ifvg_associations":1174,
            "nq_es_one_sided_at_reclaim":74,"nq_es_one_sided_associations":360})
        self.assertEqual(report["states_by_market_pair"]["NQ_ES"]["reclaim"],
            {"both":64,"first_only":71,"second_only":3,"neither":5,"unavailable":9})
        self.assertEqual(report["states_by_market_pair"]["NQ_ES"]["ifvg"],
            {"both":736,"first_only":357,"second_only":3,"neither":5,"unavailable":73})
        for phases in report["states_by_market_pair"].values():
            self.assertEqual([sum(phases[x].values()) for x in ("penetration","reclaim","ifvg")],[152,152,1174])
        for k in ("swing_matching_adjudicated","direction_adjudicated","objective_expiry_adjudicated",
                  "definitive_2026_smt_confirmed","raw_prices_published"):
            self.assertFalse(report[k])
        self.assertTrue(report["mnq_nq_not_independent_confirmation"])
        self.assertEqual((report["signals"],report["backtest_trades"]),(0,0))
        for day in detail:
            for r in day["observations"]:
                self.assertIsNone(r["manual_smt_direction"])
                self.assertFalse(r["execution_authorized"])
                self.assertLessEqual(r["penetration"],r["reclaim"])
                for x in r["pairs"]:
                    self.assertLessEqual(r["reclaim"],x["decision"])
                    self.assertLess(x["decision"],END)
                    self.assertLess(x["created"],x["decision"])

    def test_strict_breach_and_availability(self):
        bars=[{"high":102,"low":98},{"high":100,"low":100},{"high":101,"low":99}]
        self.assertEqual(first_breach(bars,100,1,1),3)
        self.assertEqual(first_breach(bars,100,-1,1),3)
        self.assertIsNone(first_breach(bars,101,1,1))

    def test_future_breach_does_not_rewrite_state(self):
        self.assertEqual(state_at(124,130,123),"neither")
        self.assertEqual(state_at(124,130,124),"first_only")
        self.assertEqual(state_at(124,130,129),"first_only")
        self.assertEqual(state_at(124,130,130),"both")
        self.assertEqual(state_at(124,None,130,False),"unavailable")

    def test_synthetic_cross_market_and_missing(self):
        prefixes={s:[{"high":100,"low":98} for _ in range(END)] for s in SYMBOLS}
        prefixes["MNQ"][OPEN]["high"]=101
        prefixes["NQ"][OPEN]["high"]=101
        prefixes["ES"][OPEN+5]["high"]=101
        level={"side":1,"available_minute":OPEN,"price":100,"level":"opening_18_20_high",
               "penetration":OPEN,"reclaim":OPEN+1,
               "pairs":[{"tf":1,"created_available_minute":OPEN-1,"inverted_available_minute":OPEN+3}]}
        priors={s:None for s in SYMBOLS}
        r=compare_level(prefixes,priors,level)
        self.assertEqual(r["states_at_reclaim"]["NQ_ES"],"first_only")
        self.assertEqual(r["pairs"][0]["states"]["NQ_ES"],"first_only")
        prefixes["ES"][OPEN+5]["high"]=100
        r2=compare_level(prefixes,priors,level)
        self.assertEqual(r["states_at_reclaim"],r2["states_at_reclaim"])
        self.assertEqual(r["pairs"],r2["pairs"])
        prefixes["ES"]=None
        self.assertEqual(compare_level(prefixes,priors,level)["states_at_reclaim"]["NQ_ES"],"unavailable")
