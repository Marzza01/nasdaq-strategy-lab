import json
import unittest
from datetime import datetime, date, timedelta, timezone
from fede_2026_asia_pm_prior_htf import (
    build, PUBLIC, ObservedHistory, session_zones, daily_zones,
    prior_pivots, previous_week,
)

ORIGIN=datetime(2026,8,2,22,tzinfo=timezone.utc)
def bar(i,h=102,l=98,c=100):
    return {"timestamp":ORIGIN+timedelta(minutes=i),"open":c,"high":h,"low":l,"close":c}

class PriorHTFTests(unittest.TestCase):
    def test_reproducible_report(self):
        r,detail=build()
        self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertEqual(r["counts"],{"dates":132,"prior_full_dates":128,"strict_prior_week_dates":108,
            "associations":1174,"with_prior_poi_contact":1006,"with_first_observed_contact":215,
            "with_first_contact_and_close_beyond_near_edge":196,"with_contact_far_edge_not_previously_reached":504,
            "with_prior_target":1153,"with_observed_unreached_prior_target":1114,
            "target_price_associations":5229,"unreached_target_price_associations":3017})
        self.assertEqual(r["daily_geometry_zones_total_sample"],31)
        self.assertEqual(r["contact_associations_by_tf"],{"15":770,"60":423,"240":43,"1380":600})
        self.assertEqual(r["first_observed_contact_associations_by_tf"],{"15":129,"60":70,"240":15,"1380":23})
        for d in detail:
            for row in d["records"]:
                self.assertIsNone(row["selected_poi"])
                self.assertIsNone(row["selected_target"])
                self.assertFalse(row["execution_authorized"])
                for z in row["prior_poi_contacts"]:
                    self.assertLess(z["lower"],z["upper"])
                    self.assertEqual(z["direction"],row["direction"])
                    self.assertEqual(z["first_observed_contact_in_event"],not z["contact_before_event"])
                    if z["far_edge_before_event"]:
                        self.assertTrue(z["far_edge_by_decision"])
                for t in row["targets"]:
                    self.assertEqual(t["all_observed_unreached"],all(not x["reached_in_observed_bars"] for x in t["refs"]))
        for k in ("calendar_validated","poi_reaction_adjudicated","target_selected",
                  "definitive_2026_rule_confirmed","raw_prices_published"):
            self.assertFalse(r[k])
        self.assertEqual((r["signals"],r["backtest_trades"]),(0,0))

    def test_history_excludes_formation_and_future(self):
        bars=[bar(0,104,99,100),bar(1,105,104,104),bar(2,104,101,103),bar(3,104,99,103)]
        h=ObservedHistory({b["timestamp"]:b for b in bars})
        z={"formed":ORIGIN+timedelta(minutes=1),"lower":100,"upper":102,"direction":1}
        self.assertEqual(h.zone_state(z,ORIGIN+timedelta(minutes=2)),(False,False))
        self.assertEqual(h.zone_state(z,ORIGIN+timedelta(minutes=3)),(True,False))
        self.assertEqual(h.zone_state(z,ORIGIN+timedelta(minutes=4)),(True,True))
        with self.assertRaises(ValueError):
            h.zone_state(z,ORIGIN)
        r={"available":ORIGIN+timedelta(minutes=1),"side":-1,"price":99}
        self.assertFalse(h.reached(r,ORIGIN+timedelta(minutes=3)))
        self.assertTrue(h.reached(r,ORIGIN+timedelta(minutes=4)))

    def test_daily_missing_session_does_not_bridge(self):
        a=[bar(0,102,98,100)]
        b=[bar(1380,105,102,103)]
        c=[bar(2760,109,106,108)]
        self.assertEqual(daily_zones([a,None,c]),[])
        z=daily_zones([a,b,c])[0]
        self.assertEqual((z["lower"],z["upper"],z["direction"]),(102,106,1))
        self.assertEqual(z["formed"],c[-1]["timestamp"]+timedelta(minutes=1))

    def test_partial_htf_bucket_not_used(self):
        bars=[bar(i,102 if i<120 else 106,98 if i<120 else 104,100 if i<120 else 105) for i in range(179)]
        self.assertEqual(session_zones(bars,60),[])
        z=session_zones(bars+[bar(179,106,104,105)],60)[0]
        self.assertEqual(z["formed"],ORIGIN+timedelta(minutes=180))

    def test_week_requires_all_five_sessions(self):
        day=date(2026,8,10)
        week={date(2026,8,3)+timedelta(days=i):[bar(i)] for i in range(5)}
        self.assertIsNotNone(previous_week(day,week))
        week.pop(date(2026,8,5))
        self.assertIsNone(previous_week(day,week))

    def test_pivot_confirmed_only_after_right_bar(self):
        bars=[bar(i,110 if 60<=i<120 else 102) for i in range(180)]
        self.assertFalse(any(x["side"]==1 for x in prior_pivots(bars[:-1])))
        r=next(x for x in prior_pivots(bars) if x["side"]==1)
        self.assertEqual(r["available"],ORIGIN+timedelta(minutes=180))
