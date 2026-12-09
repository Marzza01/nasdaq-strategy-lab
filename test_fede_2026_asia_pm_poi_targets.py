import json
import unittest
from datetime import datetime, timedelta, timezone
from fede_2026_asia_pm_poi_targets import build, PUBLIC, lifecycle, pivot_refs, target_refs, inspect
from fede_2026_ifvg import FVG

ORIGIN=datetime(2026,8,2,22,tzinfo=timezone.utc)
def bar(i,h=102,l=98,c=100):
    return {"timestamp":ORIGIN+timedelta(minutes=i),"open":c,"high":h,"low":l,"close":c}

class AsiaPMPoiTargetTests(unittest.TestCase):
    def test_reproducible_report(self):
        r,d=build()
        self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual(r["counts"],{"dates":132,"associations":1174,"with_poi_touch":527,
            "with_first_poi_touch_in_event":14,"with_first_touch_and_close_beyond_near_edge":0,
            "with_directional_target":1174,"with_unreached_target":1174,
            "with_poi_touch_and_unreached_target":527,"target_price_references":3435,
            "unreached_target_price_references":3066})
        self.assertEqual(r["associations_with_poi_touch_by_tf"],{"5":519,"15":163,"60":0})
        self.assertEqual(r["unreached_target_associations_single_path_gap_on_ifvg_tf"],
            {"geometric":144,"untouched":661,"far_edge_not_reached":592})
        for day in d:
            for x in day["records"]:
                self.assertIsNone(x["selected_poi"])
                self.assertIsNone(x["selected_target"])
                self.assertFalse(x["execution_authorized"])
                for z in x["pois"]:
                    self.assertLessEqual(z["formed"],x["penetration_bar"])
                    self.assertLessEqual(z["first_touch"],x["decision"])
                for t in x["targets"]:
                    for ref in t["references"]:
                        self.assertLessEqual(ref["available"],x["decision"])
                    for v in t["path"].values():
                        self.assertLessEqual(v["untouched"],v["geometric"])
                        self.assertLessEqual(v["far_edge_not_reached"],v["geometric"])
        self.assertEqual((r["signals"],r["backtest_trades"]),(0,0))
        for key in ("poi_reaction_adjudicated","target_ranking_adjudicated","visual_clarity_adjudicated","source_rule_confirmed","raw_prices_published"):
            self.assertFalse(r[key])

    def test_lifecycle_excludes_formation_and_future(self):
        g=FVG(2,1,100,102,1)
        bars=[bar(i,105,103,104) for i in range(6)]
        bars[2]=bar(2,104,99,103)
        bars[4]=bar(4,104,101,103)
        bars[5]=bar(5,104,99,103)
        self.assertEqual(lifecycle(g,3,bars,4),(None,None))
        self.assertEqual(lifecycle(g,3,bars,5),(5,None))
        self.assertEqual(lifecycle(g,3,bars,6),(5,6))
        with self.assertRaises(ValueError):
            lifecycle(g,3,bars,2)

    def test_far_edge_not_proof_of_intersection(self):
        g=FVG(2,1,100,102,1)
        bars=[bar(i,105,103,104) for i in range(4)]+[bar(4,99,97,98)]
        self.assertEqual(lifecycle(g,3,bars,5),(None,5))

    def test_target_availability_and_provenance(self):
        bars=[bar(i) for i in range(12)]
        bars[9]=bar(9,111,99,100)
        levels=[{"level":"a","side":1,"price":110,"available_minute":0},
                {"level":"b","side":1,"price":110,"available_minute":10}]
        pivots=[{"name":"future","side":1,"price":120,"available":12,"tf":5}]
        r=target_refs(levels,pivots,bars,11,1)
        self.assertEqual(len(r),1)
        self.assertEqual([x["reached_since_available"] for x in r[0]["references"]],[True,False])
        self.assertFalse(r[0]["all_references_unreached"])
        self.assertEqual(target_refs(levels,pivots,bars[:11],11,1),r)

    def test_pivot_release(self):
        bars=[bar(i,110 if 10<=i<15 else 102,98,100) for i in range(25)]
        refs=[r for r in pivot_refs(bars) if r["side"]==1]
        self.assertEqual(len(refs),1)
        self.assertEqual(refs[0]["available"],25)
        self.assertEqual(target_refs([],refs,bars,24,1),[])
        self.assertEqual(target_refs([],refs,bars,25,1)[0]["price"],110)
