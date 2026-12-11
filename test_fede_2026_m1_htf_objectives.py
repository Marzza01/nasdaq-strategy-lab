import unittest
from datetime import datetime,timedelta,timezone
from fede_2026_m1_htf_objectives import inventory,project

class HTFObjectiveTests(unittest.TestCase):
    def fixture(self):
        start=datetime(2026,9,14,13,30,tzinfo=timezone.utc)
        def part(t,levels):
            return [dict(timestamp=t+timedelta(minutes=i),open=lo,low=lo,high=hi,close=lo)
                for i,(lo,hi) in enumerate(levels)]
        a=part(start,[(99,101)]*15+[(102,103)]*15+[(109,110)]*15+
            [(103,104)]*15+[(102,103)]*15)
        b=part(start+timedelta(days=1),[(111,112)]+[(99,100)]*14)
        return a,b,b[-1]["timestamp"]+timedelta(minutes=1)
    def test_pivot_threshold_without_overlap_and_coverage(self):
        a,b,cut=self.fixture()
        inv=inventory([a,b],cut,("civil00",))
        refs=[p for p in inv["points"] if p["timeframe_minutes"]==15 and p["price"]==110 and p["side"]==1]
        self.assertEqual(len(refs),2)
        self.assertEqual({p["pivot_width"] for p in refs},{1,2})
        for p in refs:
            self.assertEqual(p["first_directional_threshold_at"],(b[0]["timestamp"]+timedelta(minutes=1)).isoformat())
            self.assertIsNone(p["first_range_overlap_at"])
            self.assertEqual(p["first_strict_penetration_at"],p["first_directional_threshold_at"])
            self.assertEqual(p["unobserved_intervals_after_confirmation"],1)
        self.assertEqual(inv["unobserved_intervals"],1)
        self.assertFalse(inv["across_session_pivots_included"])
        self.assertIsNone(inv["source_target_selected"])
        earlier=a[59]["timestamp"]+timedelta(minutes=1)
        q=project(inv,1,b[0]["timestamp"].isoformat(),dict(first_wick_observed_at=earlier.isoformat(),
            first_strict_close_observed_at=cut.isoformat()))
        p=next(x for x in q["point_references"] if x["timeframe_minutes"]==15 and x["distance_ticks"]==44 and x["pivot_width"]==2)
        self.assertFalse(p["trigger_relations"]["first_wick_observed_at"]["geometrically_confirmed_by_trigger_close"])
        self.assertFalse(p["trigger_relations"]["first_wick_observed_at"]["history_packet_declared_available_by_trigger_close"])
        self.assertTrue(p["trigger_relations"]["first_strict_close_observed_at"]["threshold_observed_by_trigger_close"])
        self.assertTrue(q["coverage_absence_not_proof_unreached"])
        self.assertIsNone(q["source_target_selected"])
    def test_partial_bucket_and_future_input_rejected(self):
        a,b,cut=self.fixture()
        with self.assertRaises(ValueError):inventory([a,b],cut-timedelta(minutes=1),("civil00",))
        with self.assertRaises(ValueError):inventory([a[:4]+a[5:],b],cut,("civil00",))
        with self.assertRaises(ValueError):inventory([b,a],cut,("civil00",))
        q=inventory([a,b[:-1]],cut-timedelta(minutes=1),("civil00",))
        self.assertTrue(all(p["reference_bar_start"]<b[0]["timestamp"].isoformat() for p in q["points"]))

    def test_zone_path_and_projection_guard(self):
        a,b,cut=self.fixture()
        inv=inventory([a,b],cut,("civil00",))
        z=next(z for z in inv["zones"] if z["timeframe_minutes"]==15 and z["gap_direction"]==1 and z["lower"]==101)
        self.assertEqual(z["upper"],109)
        self.assertEqual(z["first_overlap_at"],(a[45]["timestamp"]+timedelta(minutes=1)).isoformat())
        self.assertEqual(z["far_boundary_threshold_at"],(b[1]["timestamp"]+timedelta(minutes=1)).isoformat())
        self.assertFalse(z["uncontacted_in_observed_minutes"])
        chrono=dict(first_wick_observed_at=cut.isoformat(),first_strict_close_observed_at=None)
        result=project(inv,1,b[0]["timestamp"].isoformat(),chrono)
        self.assertTrue(any(p["path_zone_associations"]>0 for p in result["point_references"]))
        self.assertTrue(all(p["trigger_relations"]["first_strict_close_observed_at"] is None for p in result["point_references"]))
        with self.assertRaises(ValueError):project(inv,1,(cut+timedelta(minutes=1)).isoformat(),chrono)
        with self.assertRaises(ValueError):project(inv,True,b[0]["timestamp"].isoformat(),chrono)


    def test_trigger_snapshot_matches_independent_prefix(self):
        from fede_2026_m1_htf_objectives import trigger_snapshot
        a,b,cut=self.fixture()
        b[0].update(open=99,low=99,high=100,close=99)
        b[-1].update(open=111,low=111,high=112,close=111)
        t=b[1]["timestamp"]+timedelta(minutes=1)
        known=b[0]["timestamp"].isoformat()
        full=inventory([a,b],cut,("civil00",),include_all=True)
        prefix=inventory([a,b[:2]],t,("civil00",),include_all=True)
        for side in (1,-1):
            x=trigger_snapshot(full,side,known,trigger=t,completed_close=99)
            self.assertEqual(x,trigger_snapshot(prefix,side,known,trigger=t,completed_close=99))
        early=trigger_snapshot(full,1,known,trigger=t,completed_close=99)
        refs=[p for p in early["point_references"] if p["distance_ticks"]==44 and p["timeframe_minutes"]==15]
        self.assertEqual(len(refs),2)
        self.assertTrue(all(p["threshold_unobserved"] and p["session_scope"]=="prior_session" for p in refs))
        late=trigger_snapshot(full,1,known,trigger=cut,completed_close=111)
        self.assertFalse(any(p["reference_bar_start"]==refs[0]["reference_bar_start"] for p in late["point_references"]))
        unavailable=trigger_snapshot(full,1,cut.isoformat(),trigger=t,completed_close=99)
        self.assertIsNone(unavailable["point_references"])
        self.assertIsNone(trigger_snapshot(full,1,known,trigger=None,completed_close=None))
        with self.assertRaises(ValueError):
            trigger_snapshot(full,1,known,trigger=cut+timedelta(minutes=1),completed_close=111)

    def test_path_counter_equivalence(self):
        from fede_2026_m1_htf_objectives import _path_counter
        import random
        rng=random.Random(307)
        for size in (0,1,100,2000):
            zones=[]
            for _ in range(size):
                lo=rng.randrange(360,440)/4
                zones.append(dict(lower=lo,upper=lo+rng.randrange(1,20)/4,
                    uncontacted_in_observed_minutes=bool(rng.randrange(2))))
            for side in (-1,1):
                count=_path_counter(zones,side)
                for i in range(340,480):
                    price=i/4
                    path=[z for z in zones if (z["lower"]<price if side==1 else z["upper"]>price)]
                    self.assertEqual(count(price),(len(path),sum(z["uncontacted_in_observed_minutes"] for z in path)))
