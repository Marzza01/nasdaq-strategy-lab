import unittest,json
from datetime import datetime
from fede_2026_m1_two_case_sequence_audit import build,inspect,PUBLIC,NY,MIN
from fede_2026_asia_pm_candidates import DATA,load,contiguous

class TwoCaseSequenceTests(unittest.TestCase):
    def test_scope_sensitivity_and_chronology(self):
        r=build()
        self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        for sym,n17,n20 in (("NQ",10,36),("MNQ",8,33)):
            days=r["symbols"][sym]
            for scope in ("observer","overnight"):
                cs=days["17"][scope]["candidates"]
                self.assertEqual([c["formation_bar"] for c in cs],["09:26","09:31"])
                self.assertEqual([c["joint_summary"]["first_wick"]["all_completed_before_trigger_bar"] for c in cs],[0,n17])
                self.assertEqual([c["joint_summary"]["first_strict_close"]["all_completed_before_trigger_bar"] for c in cs],[n17,n17])
                self.assertFalse(cs[1]["opening_path"]["triplet_start"]["candidate_included"])
                self.assertTrue(cs[1]["opening_path"]["formation_bar"]["candidate_included"])
            short=days["20"]["observer"]["candidates"][0]
            long=days["20"]["overnight"]["candidates"][0]
            self.assertEqual(short["formation_bar"],long["formation_bar"])
            self.assertEqual(short["first_strict_close_observed_at"],long["first_strict_close_observed_at"])
            self.assertEqual(short["joint_summary"]["first_strict_close"]["all_completed_before_trigger_bar"],0)
            self.assertEqual(long["joint_summary"]["first_strict_close"]["all_completed_before_trigger_bar"],n20)
            self.assertEqual(len(long["prior_completed_close_pairs"]),n20)
            self.assertEqual(long["joint_summary"]["first_strict_close"]["strict_distinct_bar_order"],0)
            self.assertEqual(short["opening_path"],long["opening_path"])
            self.assertEqual(sum(x["valid_contact_not_invalidated_by_cut"] for x in short["per_tf"].values()),0)
            self.assertEqual(sum(x["valid_contact_not_invalidated_by_cut"] for x in long["per_tf"].values()),3)
            zones={(p["poi_timeframe_minutes"],datetime.fromisoformat(p["poi_formation_available_at"]).astimezone(NY).strftime("%H:%M")) for p in long["prior_completed_close_pairs"]}
            self.assertEqual(zones,{(5,"07:30"),(15,"07:45"),(30,"08:00")})
            origin=datetime(2026,8,20,7,30,tzinfo=NY)
            self.assertTrue(all(datetime.fromisoformat(p["poi_formation_available_at"])-3*p["poi_timeframe_minutes"]*MIN<origin for p in long["prior_completed_close_pairs"]))
        self.assertIsNone(r["source_poi_selected"])
        self.assertFalse(r["execution_authorized"])
    def test_exact_prefix_guard(self):
        origin=datetime(2026,8,20,7,30,tzinfo=NY)
        raw=contiguous(load(DATA),origin,132)
        for bars,scope in ((raw,"observer"),(raw[:130],"observer"),(raw[:131],"overnight"),(raw[:131],"unknown")):
            with self.assertRaises(ValueError):inspect(bars,20,scope)
