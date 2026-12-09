import json
import unittest
from fede_swing_confirmation_reconciliation import SOURCE, OUTPUT, build, reconcile

class SwingConfirmationTests(unittest.TestCase):
    def setUp(self):
        self.rows=json.loads(SOURCE.read_text(encoding="utf-8"))["rows"]

    def test_reproducible_inventory(self):
        r=build()
        self.assertEqual(r,json.loads(OUTPUT.read_text(encoding="utf-8")))
        self.assertEqual(r["summary"],{"input_rows":151,"event_variants":7,"unique_sweeps":6,
            "event_pivot_references":116,"shared_width_references":35,
            "different_confirmation_times":35,"transition_disagreements":0,"changed_after_freeze":15,
            "decision_status_counts":{"wick_then_close_beyond_later_bar":17,"wick_only_by_cutoff":14,
            "wick_and_close_beyond_same_bar":44,"no_strict_wick_breach":41}})

    def test_no_selection_and_preserve_clocks(self):
        r=build()
        self.assertEqual(sum(len(x["width_observations"]) for x in r["references"]),151)
        for x in r["references"]:
            self.assertFalse(x["causal_swing_selected"])
            self.assertFalse(x["protected_swing_selected"])
            self.assertIsNone(x["structure_label"])
            self.assertFalse(x["execution_authorized"])
            if len(x["width_observations"])==2:
                self.assertNotEqual(x["width_observations"][0]["available_et"],x["width_observations"][1]["available_et"])
        for k in ("protected_high_low_symmetric_rule_confirmed","smt_expiry_is_protected_swing_expiry",
                  "definitive_2026_break_rule_confirmed","automatic_swing_selection_authorized"):
            self.assertFalse(r[k])

    def test_future_confirmation_rejected(self):
        for k in ("pre_penetration","at_ifvg_decision"):
            self.rows[0][k]["swing_available_et"]="2099-01-01T00:00:00-05:00"
        with self.assertRaisesRegex(ValueError,"availability"):
            reconcile(self.rows)

    def test_frozen_identity_rejected(self):
        self.rows[0]["at_ifvg_decision"]["swing_level"]+=1
        with self.assertRaisesRegex(ValueError,"identity"):
            reconcile(self.rows)

    def test_duplicate_width_rejected(self):
        with self.assertRaisesRegex(ValueError,"Duplicate"):
            reconcile(self.rows+[self.rows[0]])

    def test_future_break_rejected(self):
        self.rows[0]["at_ifvg_decision"]["first_strict_wick_breach"]["available_at_bar_close_et"]="2099-01-01T00:00:00-05:00"
        with self.assertRaisesRegex(ValueError,"Noncausal"):
            reconcile(self.rows)
