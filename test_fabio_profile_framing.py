import unittest

import pandas as pd

from fabio_profile_framing import (
    build_composite_profile,
    build_daily_profiles,
    build_framing_context,
    compare_daily_profiles,
)


class FabioProfileFramingTests(unittest.TestCase):
    def fixture(self):
        return pd.DataFrame([
            # Premarket print must not enter the cash-session profile.
            {"ts": "2026-11-09T13:00:01Z", "price": 99.0, "volume": 100, "bid_sz": 50, "ask_sz": 50, "trade_count": 1, "symbol": "NQZ6"},
            {"ts": "2026-11-09T14:30:01Z", "price": 100.0, "volume": 10, "bid_sz": 5, "ask_sz": 5, "trade_count": 1, "symbol": "NQZ6"},
            {"ts": "2026-11-09T14:30:02Z", "price": 100.25, "volume": 30, "bid_sz": 10, "ask_sz": 20, "trade_count": 1, "symbol": "NQZ6"},
            {"ts": "2026-11-09T14:31:01Z", "price": 100.5, "volume": 20, "bid_sz": 8, "ask_sz": 12, "trade_count": 1, "symbol": "NQZ6"},
            {"ts": "2026-11-10T14:30:01Z", "price": 100.25, "volume": 12, "bid_sz": 6, "ask_sz": 6, "trade_count": 1, "symbol": "NQZ6"},
            {"ts": "2026-11-10T14:30:02Z", "price": 100.5, "volume": 25, "bid_sz": 10, "ask_sz": 15, "trade_count": 1, "symbol": "NQZ6"},
            {"ts": "2026-11-10T14:31:01Z", "price": 100.75, "volume": 20, "bid_sz": 7, "ask_sz": 13, "trade_count": 1, "symbol": "NQZ6"},
            # This is the target date and must not leak into the prior context.
            {"ts": "2026-11-11T14:30:01Z", "price": 101.0, "volume": 90, "bid_sz": 40, "ask_sz": 50, "trade_count": 1, "symbol": "NQZ6"},
        ])

    def test_daily_profiles_use_cash_session_only_and_68_percent_target(self):
        profiles, histograms = build_daily_profiles(self.fixture())
        self.assertEqual(profiles.session_date.tolist(), ["2026-11-09", "2026-11-10", "2026-11-11"])
        self.assertEqual(profiles.contracts.tolist(), [60, 57, 90])
        self.assertNotIn(99.0, histograms["2026-11-09"])
        self.assertEqual(profiles.value_area_fraction.tolist(), [0.68, 0.68, 0.68])
        self.assertEqual(profiles.iloc[0].poc, 100.25)

    def test_composite_conserves_volume_for_explicit_dates(self):
        _, histograms = build_daily_profiles(self.fixture())
        composite = build_composite_profile(histograms, ["2026-11-09", "2026-11-10"])
        self.assertEqual(composite["session_count"], 2)
        self.assertEqual(composite["contracts"], 117)
        self.assertEqual(composite["value_area_fraction"], 0.68)
        self.assertNotIn("2026-11-11", composite["session_dates"])

    def test_context_is_causal_and_never_emits_bias_or_trade(self):
        context = build_framing_context(self.fixture(), "2026-11-11")
        self.assertEqual(context["prior_completed_profile_count"], 2)
        self.assertEqual(context["prior_profile_dates"], ["2026-11-09", "2026-11-10"])
        self.assertEqual(context["composite_profile"]["contracts"], 117)
        self.assertIsNone(context["automated_daily_bias"])
        self.assertFalse(context["trade_signal_generated"])
        self.assertFalse(context["pnl_generated"])

    def test_target_day_and_future_profiles_are_excluded(self):
        context = build_framing_context(self.fixture(), "2026-11-10")
        self.assertEqual(context["prior_profile_dates"], ["2026-11-09"])
        self.assertEqual(context["prior_completed_profile_count"], 1)
        self.assertEqual(context["status"], "insufficient_prior_sessions_for_migration")
        self.assertEqual(context["composite_profile"]["contracts"], 60)

    def test_daily_comparison_returns_descriptors_not_directional_signal(self):
        profiles, _ = build_daily_profiles(self.fixture())
        comparison = compare_daily_profiles(profiles.iloc[0].to_dict(), profiles.iloc[1].to_dict())
        self.assertIn("both_value_area_bounds_higher", comparison)
        self.assertTrue(comparison["descriptor_only_not_automated_bias"])
        self.assertNotIn("bias", comparison)
        self.assertNotIn("signal", comparison)


    def test_unsigned_volume_delta_does_not_underflow(self):
        frame = self.fixture()
        for column in ("volume", "bid_sz", "ask_sz", "trade_count"):
            frame[column] = frame[column].astype("uint64")
        profiles, _ = build_daily_profiles(frame)
        self.assertEqual(profiles.net_delta.tolist(), [14, 11, 10])

    def test_mixed_dated_contracts_are_rejected(self):
        frame = self.fixture()
        frame.loc[frame.index[-1], "symbol"] = "NQH7"
        with self.assertRaisesRegex(ValueError, "multiple contract symbols"):
            build_daily_profiles(frame)

    def test_composite_window_must_be_integer(self):
        with self.assertRaises(ValueError):
            build_framing_context(self.fixture(), "2026-11-11", composite_sessions=1.5)

    def test_composite_rejects_missing_or_duplicate_dates(self):
        _, histograms = build_daily_profiles(self.fixture())
        with self.assertRaises(ValueError):
            build_composite_profile(histograms, [])
        with self.assertRaises(ValueError):
            build_composite_profile(histograms, ["2026-11-09", "2026-11-09"])
        with self.assertRaises(ValueError):
            build_composite_profile(histograms, ["2026-11-12"])


if __name__ == "__main__":
    unittest.main()

