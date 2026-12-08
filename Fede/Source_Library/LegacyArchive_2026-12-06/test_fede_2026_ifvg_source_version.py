import unittest

from fede_2026_ifvg import (
    IFVG_RULE_SOURCE_VERSION,
    IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026,
    IFVG_RULE_STATUS_FOR_DEFINITIVE_2026,
)


class IfvgSourceVersionTests(unittest.TestCase):
    def test_body_close_rule_is_versioned_to_historical_day28(self):
        self.assertEqual(IFVG_RULE_SOURCE_VERSION, "Fede Bootcamp Day 28 / historical 2025")

    def test_definitive_2026_body_vs_wick_rule_remains_unresolved(self):
        self.assertFalse(IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026)
        self.assertEqual(IFVG_RULE_STATUS_FOR_DEFINITIVE_2026, "unresolved_body_vs_wick")


if __name__ == "__main__":
    unittest.main()
