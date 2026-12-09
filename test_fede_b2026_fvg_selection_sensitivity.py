import csv
import json
import unittest

from fede_b2026_fvg_selection_sensitivity import INPUT, OUTPUT, POLICIES, build, compare


class FVGSelectionSensitivityTests(unittest.TestCase):
    def setUp(self):
        with INPUT.open(encoding="utf-8-sig", newline="") as f:
            self.rows = list(csv.DictReader(f))

    def test_reproducible_inventory(self):
        r = build()
        self.assertEqual(r, json.loads(OUTPUT.read_text(encoding="utf-8")))
        self.assertEqual(r["input_rows"], 65)
        a, p = r["all_targets"], r["proxy_targets"]
        self.assertEqual((a["case_count"], a["unique_sweeps"]), (13, 6))
        self.assertEqual((p["case_count"], p["unique_sweeps"]), (7, 6))
        self.assertEqual(a["definition_changes_timeframe_set"], 12)
        self.assertEqual(p["definition_changes_timeframe_set"], 7)
        self.assertEqual(list(a["same_timeframe_single_gap_cases"].values()), [2, 10, 3])
        self.assertEqual(list(p["same_timeframe_single_gap_cases"].values()), [1, 6, 2])
        self.assertEqual(a["requires_new_same_timeframe_confirmation_review"], 10)
        self.assertEqual(p["requires_new_same_timeframe_confirmation_review"], 6)

    def test_no_automatic_selection_or_confirmation(self):
        r = build()
        self.assertFalse(r["same_timeframe_rule_confirmed_for_definitive_2026"])
        self.assertFalse(r["automatic_ranking_authorized"])
        self.assertEqual((r["signals"], r["backtest_trades"]), (0, 0))
        for c in r["cases"]:
            self.assertIsNone(c["selected_timeframe"])
            for k in ("visual_clarity_adjudicated", "target_adjudicated", "definitive_2026_eligibility"):
                self.assertFalse(c[k])
            for policy in POLICIES:
                self.assertEqual(c["same_timeframe_single_gap_by_count_definition"][policy],
                    c["original_ifvg_timeframe_minutes"] in c["single_gap_timeframes_by_count_definition"][policy])

    def test_future_bar_rejected(self):
        self.rows[0]["last_complete_bar_end"] = "2099-01-01T10:00:00-05:00"
        with self.assertRaisesRegex(ValueError, "Future"):
            compare(self.rows)

    def test_missing_or_duplicate_timeframe_rejected(self):
        for rows in (self.rows[1:], self.rows + [self.rows[0]]):
            with self.assertRaises(ValueError):
                compare(rows)

    def test_invalid_lifecycle_counts_rejected(self):
        self.rows[0]["untouched_count"] = "999999"
        with self.assertRaisesRegex(ValueError, "lifecycle"):
            compare(self.rows)

    def test_promoted_source_rule_rejected(self):
        self.rows[0]["source_rule_pass"] = "True"
        with self.assertRaisesRegex(ValueError, "non-adjudicated"):
            compare(self.rows)
