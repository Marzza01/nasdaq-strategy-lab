import unittest
from datetime import datetime,timedelta,timezone
from copy import deepcopy
from fede_2026_m1_objective_ladder import build_ladder,compare_declared_final

class LadderTests(unittest.TestCase):
    def fixture(self):
        cut=datetime(2026,8,17,13,33,tzinfo=timezone.utc)
        before=(cut-timedelta(minutes=1)).isoformat()
        origin=(cut-timedelta(minutes=20)).isoformat()
        def p(d,hit=None):
            return dict(distance_ticks=d,reference_bar_start=origin,available_at=before,
                first_directional_threshold_at=hit,threshold_unobserved=hit is None,pivot_widths=[1,2])
        def h(d,hit=None):
            return dict(p(d,hit),timeframe_minutes=15,pivot_width=1,anchor="civil00",
                session_scope="prior_session",unobserved_intervals_after_confirmation=1)
        return dict(record_id="synthetic",cut=cut,side=-1,
            local=dict(point_references=[p(12,before),p(24),p(40)]),
            htf=dict(cut=cut.isoformat(),status="completed_bar_geometry_only",
                point_references=[h(24),h(60)]))
    def test_grouping_and_declared_final(self):
        args=self.fixture();x=build_ladder(**args)
        self.assertEqual([l["distance_ticks"] for l in x["levels"]],[12,24,40,60])
        self.assertEqual(x["reference_count"],5)
        self.assertEqual(x["local_htf_coincident_levels"],1)
        self.assertEqual(x["all_threshold_unobserved_levels"],3)
        levels=x["levels"]
        q=compare_declared_final(x,levels[-1]["level_id"])
        self.assertEqual(q["nearest_local_comparator"],levels[0]["level_id"])
        self.assertEqual(q["nearest_local_threshold_unobserved_comparator"],levels[1]["level_id"])
        self.assertEqual(len(q["intermediate_level_ids"]),3)
        self.assertIsNone(q["source_selected_final"])
        self.assertFalse(q["break_even_authorized"])
        self.assertFalse(q["execution_authorized"])
        y=compare_declared_final(x,levels[0]["level_id"])
        self.assertIsNone(y["nearest_local_comparator"])
        with self.assertRaises(ValueError):compare_declared_final(x,"foreign")
        args["record_id"]="another";z=build_ladder(**args)
        with self.assertRaises(ValueError):compare_declared_final(z,levels[-1]["level_id"])
    def test_unavailable_and_future_reference(self):
        args=self.fixture();args["htf"]=None
        x=build_ladder(**args)
        self.assertEqual(x["htf_status"],"not_available_at_trigger")
        self.assertEqual(x["level_count"],3)
        self.assertIsNone(x["source_internal_external_classification"])
        bad=deepcopy(args);bad["local"]["point_references"][0]["available_at"]=(bad["cut"]+timedelta(minutes=1)).isoformat()
        with self.assertRaises(ValueError):build_ladder(**bad)
        bad=deepcopy(args);bad["local"]["point_references"][0]["first_directional_threshold_at"]=(bad["cut"]+timedelta(minutes=1)).isoformat()
        with self.assertRaises(ValueError):build_ladder(**bad)
        bad=deepcopy(args);bad["local"]["point_references"].append(bad["local"]["point_references"][0])
        with self.assertRaises(ValueError):build_ladder(**bad)
