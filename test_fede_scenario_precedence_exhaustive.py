"""Exhaustive contract regression for manual scenario review, not source validation."""
from collections import Counter
from itertools import product
import unittest

from fede_2026_scenario_precedence import (
    evaluate_2026_scenario_precedence,
    review_2026_session_opportunities,
)

STATES = ("unresolved", "no_entry", "missed", "available")
ANNOTATIONS = (None, False, True)
MODELS = ("M1", "M2", "M3")
FLAGS = ("execution_authorized", "trade_signal", "backtest_trade", "live_order")


class ExhaustivePrecedenceTests(unittest.TestCase):
    def assert_no_execution(self, result):
        for flag in FLAGS:
            self.assertIs(result[flag], False, flag)
        self.assertIs(result["inputs_are_manual_adjudications"], True)

    def test_all_576_session_states(self):
        counts = Counter()
        for states, trade, good in product(product(STATES, repeat=3), ANNOTATIONS, ANNOTATIONS):
            with self.subTest(states=states, trade=trade, good=good):
                r = review_2026_session_opportunities(
                    m1=states[0], m2=states[1], m3=states[2],
                    trade_already_taken=trade, day_conditions_good=good)
                # Independent oracle: only the first decisive state matters,
                # after session-level blockers have been resolved.
                decisive = next((i for i, s in enumerate(states)
                                 if s in ("available", "unresolved")), 3)
                active = trade is False and good is True
                selected = MODELS[decisive] if active and decisive < 3 and states[decisive] == "available" else None
                missed = [MODELS[i] for i in range(decisive) if states[i] == "missed"] if active else []
                if not active:
                    status = {
                        (True, True): "session_trade_budget_consumed",
                        (True, False): "session_trade_budget_consumed",
                        (True, None): "session_trade_budget_consumed",
                        (None, True): "session_trade_status_unresolved",
                        (None, False): "session_trade_status_unresolved",
                        (None, None): "session_trade_status_unresolved",
                        (False, False): "day_conditions_not_suitable",
                        (False, None): "day_conditions_unresolved",
                    }[(trade, good)]
                elif selected:
                    status = "manual_review_after_missed_opportunity" if missed else "manual_review_in_source_order"
                else:
                    status = "earlier_opportunity_unresolved" if decisive < 3 else "no_available_opportunity"
                self.assertEqual(r["status"], status)
                self.assertEqual(r["selected_scenario_for_manual_review"], selected)
                self.assertEqual(r["missed_earlier_opportunities"], missed)
                self.assertEqual(r["opportunity_states"], dict(zip(MODELS, states)))
                self.assertIs(r["trade_already_taken"], trade)
                self.assertIs(r["day_conditions_good"], good)
                self.assertIs(r["m3_no_entry_fallback_satisfied"], selected == "M3" and states[:2] == ("no_entry", "no_entry"))
                self.assertIs(r["m3_after_missed_requires_adjudication"], selected == "M3" and bool(missed))
                self.assertIs(r["chronology_verified_by_function"], False)
                self.assert_no_execution(r)
                counts[status] += 1
        self.assertEqual(counts, {
            "session_trade_budget_consumed": 192,
            "session_trade_status_unresolved": 192,
            "day_conditions_not_suitable": 64,
            "day_conditions_unresolved": 64,
            "earlier_opportunity_unresolved": 28,
            "manual_review_in_source_order": 21,
            "manual_review_after_missed_opportunity": 7,
            "no_available_opportunity": 8,
        })

    def test_all_27_legacy_states_agree_without_missed_or_session_blockers(self):
        mapped = {True: "available", False: "no_entry", None: "unresolved"}
        for values in product(ANNOTATIONS, repeat=3):
            with self.subTest(values=values):
                old = evaluate_2026_scenario_precedence(*values)
                new = review_2026_session_opportunities(
                    m1=mapped[values[0]], m2=mapped[values[1]], m3=mapped[values[2]],
                    trade_already_taken=False, day_conditions_good=True)
                self.assertEqual(old["selected_scenario_for_manual_review"], new["selected_scenario_for_manual_review"])
                self.assertIs(old["m3_fallback_condition_satisfied"], new["m3_no_entry_fallback_satisfied"])
                self.assert_no_execution(old)
                self.assert_no_execution(new)

    def test_invalid_values_never_coerce_to_manual_evidence(self):
        base = dict(m1="no_entry", m2="no_entry", m3="available",
                    trade_already_taken=False, day_conditions_good=True)
        for field in ("m1", "m2", "m3"):
            for bad in (None, True, 0, "", "AVAILABLE", [], {}):
                with self.subTest(field=field, bad=bad), self.assertRaises(ValueError):
                    review_2026_session_opportunities(**dict(base, **{field: bad}))
        for field in ("trade_already_taken", "day_conditions_good"):
            for bad in (0, 1, "false", "true", [], {}):
                with self.subTest(field=field, bad=bad), self.assertRaises(TypeError):
                    review_2026_session_opportunities(**dict(base, **{field: bad}))
        for i, bad in product(range(3), (0, 1, "false", "true", [], {})):
            values = [False, False, True]
            values[i] = bad
            with self.subTest(index=i, bad=bad), self.assertRaises(TypeError):
                evaluate_2026_scenario_precedence(*values)


if __name__ == "__main__":
    unittest.main()
