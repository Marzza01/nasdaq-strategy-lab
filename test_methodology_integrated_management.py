import json
import unittest
from pathlib import Path
import pandas as pd
from fede_integrated_case_review import build,OUT, R
from fabio_management_review import check_stop_change,empty_review,MODELS,OUT as FABIO


def inputs():
    def csv(name):return pd.read_csv(R/name,keep_default_na=False).to_dict("records")
    def read(name):return json.loads((R/name).read_text(encoding="utf-8"))
    return [csv("fede_b2026_priority_chronology_audit_2026-11-30.csv"),
        read("fede_exact_variant_context_2026-12-03.json"),
        csv("fede_b2026_poi_contact_summary_2026-12-03.csv"),
        read("fede_smt_event_context_review_2026-12-03.json")["rows"],
        read("fede_zone_anchor_review_2026-12-03.json"),
        read("fede_structure_range_review_2026-12-03.json")["rows"],
        read("fede_b2026_decision_target_review/evidence.json"),
        csv("fede_b2026_priority_entry_boundary_audit_2026-11-29.csv")]


class IntegratedTests(unittest.TestCase):
    def test_archive_reproduces_and_preserves_missing(self):
        a=build(*inputs())
        self.assertEqual(a,json.loads(OUT.read_text())["rows"])
        self.assertEqual(len(a),7)
        self.assertEqual(len({r["sweep_group_id"] for r in a}),6)
        self.assertEqual(sum(r["context_is_exact_decision"] for r in a),7)
        for r in a:
            self.assertLessEqual(pd.Timestamp(r["context_reference_et"]),pd.Timestamp(r["decision_et"]))
            self.assertTrue(all(v is None for v in r["manual_review"].values()))
            self.assertTrue(all(v is None for v in r["management"].values()))
            self.assertFalse(r["eligible_for_backtest"])
            self.assertFalse(r["eligible_for_trade_signal"])
            self.assertFalse(r["live_authorized"])
            self.assertEqual(r["preliminary_gate"]["status"],"blocked")
            self.assertIn(r["preliminary_gate"]["reason"], {
                "ifvg_definition_unresolved_for_2026",
                "asia_window_unresolved",
            })
            if r["preliminary_gate"]["reason"] == "ifvg_definition_unresolved_for_2026":
                self.assertIn(
                    "Fede Bootcamp Day 28 / historical 2025:unresolved_body_vs_wick",
                    r["preliminary_gate"]["blockers"],
                )
            else:
                self.assertEqual(r["preliminary_gate"]["blockers"], [])
        reasons = {r["preliminary_gate"]["reason"] for r in a}
        self.assertIn("ifvg_definition_unresolved_for_2026", reasons)
        self.assertIn("asia_window_unresolved", reasons)

    def test_rejects_future_context_and_mismatched_cutoff(self):
        a=inputs()
        a[1][0]["decision_at"]="2099-01-01T10:00:00Z"
        with self.assertRaises(ValueError):build(*a)
        a=inputs()
        a[2][0]["decision_et"]="2099-01-01T10:00:00Z"
        with self.assertRaises(ValueError):build(*a)

    def test_no_postdecision_entry_prices_imported(self):
        a=inputs()
        expected=build(*a)
        for r in a[7]:
            r["candidate_1m_close"]=999999
            r["next_1m_open"]=999999
        self.assertEqual(expected,build(*a))
        a[7].append(a[7][0])
        with self.assertRaises(ValueError):build(*a)

    def test_fabio_models_are_separate_and_empty(self):
        r=json.loads(FABIO.read_text())
        self.assertEqual(r,[empty_review(k) for k in MODELS])
        self.assertEqual(len(r),3)
        for a in r:
            self.assertTrue(all(v is None for v in a["model_specific_evidence"].values()))
            self.assertFalse(a["eligible_for_backtest"])
        self.assertIn("box_configuration",r[0]["model_specific_evidence"])
        self.assertNotIn("box_configuration",r[1]["model_specific_evidence"])

    def test_stop_geometry_requires_causal_reference(self):
        t="2026-11-09T10:00:00-05:00";u="2026-11-09T10:01:00-05:00"
        for d,old in [(1,90),(-1,110)]:
            r=check_stop_change(d,100,old,100,t,u,"synthetic reference")
            self.assertEqual(r["stop_change_points"],10)
            self.assertTrue(r["at_or_beyond_entry"])
            self.assertFalse(r["source_trigger_verified"])
            with self.assertRaises(ValueError):check_stop_change(d,100,100,old,t,u,"synthetic reference")
        with self.assertRaises(ValueError):check_stop_change(1,100,90,100,u,t,"future")
        with self.assertRaises(ValueError):check_stop_change(1,100,90,100,t,u,"")
        with self.assertRaises(ValueError):check_stop_change(1,100,90,100.1,t,u,"off tick")
