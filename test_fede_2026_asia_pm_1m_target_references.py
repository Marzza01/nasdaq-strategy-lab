import unittest
import json
from fede_2026_asia_pm_1m_target_references import inventory,pairs,build,PUBLIC,PRIVATE

class TargetReferencesTests(unittest.TestCase):
    def test_cutoff_direction_and_reach(self):
        bars=[{"high":110,"low":90,"close":100},
              {"high":108,"low":92,"close":100},
              {"high":105,"low":95,"close":100},
              {"high":109,"low":91,"close":100},
              {"high":110,"low":90,"close":100}]
        refs={1:[{"pivot":0,"available":2,"price":110,"side":1},
                 {"pivot":1,"available":3,"price":108,"side":1},
                 {"pivot":3,"available":5,"price":109,"side":1},
                 {"pivot":0,"available":2,"price":90,"side":-1}]}
        a=inventory(bars,refs,4,1)
        self.assertEqual([t["price"] for t in a],[108,110])
        self.assertFalse(a[0]["all_unreached_since_origin"])
        self.assertTrue(a[1]["all_unreached_since_origin"])
        self.assertEqual(a,inventory(bars[:4],refs,4,1))
        self.assertEqual([t["price"] for t in inventory(bars,refs,4,-1)],[90])
        self.assertFalse(inventory(bars,refs,5,1)[-1]["all_unreached_since_origin"])

    def test_intermediate_strict_price_order(self):
        self.assertEqual(pairs(100,1,[99,100,101,102,103],[102]),
            [{"final_price":102,"intermediate_prices":[101]}])
        self.assertEqual(pairs(100,-1,[101,100,99,98,97],[98]),
            [{"final_price":98,"intermediate_prices":[99]}])

    def test_reproduce(self):
        r,d=build()
        self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual(d,json.loads(PRIVATE.read_text(encoding="utf-8")))
        c=r["counts"]
        self.assertEqual((r["dates"],c["inversions"]),(132,2573))
        self.assertEqual((c["with_old_unreached"],c["with_merged_unreached"],c["new_coverage"]),(2551,2571,20))
        self.assertEqual((c["with_distinct_intermediate_final_pair"],c["intermediate_final_pairs"]),(2456,45794))
        for k,v in c.items():
            self.assertEqual(v,sum(x[k] for x in r["by_archived_link"].values()))
        for day in d:
            for row in day["records"]:
                self.assertIsNone(row["selected_target"])
                self.assertIsNone(row["selected_intermediate"])
                self.assertFalse(row["break_even_authorized"])
                self.assertFalse(row["execution_authorized"])
                for t in row["decision_1m"]:
                    for ref in t["references"]:
                        self.assertLessEqual(ref["available"],row["decision"])
                for pair in row["intermediate_1m_vs_archived_final_pairs"]:
                    self.assertTrue(all(row["direction"]*(pair["final_price"]-x)>0 for x in pair["intermediate_prices"]))
        self.assertEqual((r["signals"],r["backtest_trades"]),(0,0))
