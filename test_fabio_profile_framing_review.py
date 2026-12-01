import unittest
import pandas as pd

from fabio_profile_framing_review import build_review_packet, validate_review_packet


class FabioProfileFramingReviewTests(unittest.TestCase):
    def fixture(self):
        return pd.DataFrame([{
            "session_date": "2026-11-09", "symbol": "NQZ6", "contracts": 100,
            "profile_high": 101.0, "profile_low": 99.0, "poc": 100.0,
            "val": 99.5, "vah": 100.5, "value_area_fraction": 0.68,
            "profile_available_at_et": "2026-11-09T16:00:00-05:00",
        }])

    def test_packet_copies_facts_but_never_infers_regime_or_bias(self):
        packet = build_review_packet(self.fixture(), source_url="https://example.com/source")
        validate_review_packet(packet)
        self.assertEqual(packet["sessions"][0]["measured_facts"]["poc"], 100.0)
        self.assertEqual(packet["sessions"][0]["manual_review"]["regime"], "pending")
        self.assertIsNone(packet["automated_regime_classification"])
        self.assertIsNone(packet["automated_bias"])
        self.assertFalse(packet["trade_signal_generated"])
        self.assertFalse(packet["pnl_generated"])
        self.assertFalse(packet["live_authorized"])

    def test_duplicate_session_dates_rejected(self):
        frame = pd.concat([self.fixture(), self.fixture()], ignore_index=True)
        with self.assertRaisesRegex(ValueError, "unique session date"):
            build_review_packet(frame, source_url="https://example.com/source")

    def test_missing_source_rejected(self):
        with self.assertRaisesRegex(ValueError, "source_url"):
            build_review_packet(self.fixture(), source_url=" ")

    def test_adjudicated_review_requires_chart_evidence_and_notes(self):
        packet = build_review_packet(self.fixture(), source_url="https://example.com/source")
        review = packet["sessions"][0]["manual_review"]
        review["review_status"] = "adjudicated"
        review["regime"] = "balance"
        review["profile_shape"] = "D"
        with self.assertRaisesRegex(ValueError, "chart evidence"):
            validate_review_packet(packet)
        review["chart_evidence"] = [{"uri": "chart://local/session-2026-11-09", "timestamp": "21:28"}]
        review["reviewer_notes"] = "Price and volume accepted within the value area."
        validate_review_packet(packet)

    def test_invalid_manual_labels_rejected(self):
        packet = build_review_packet(self.fixture(), source_url="https://example.com/source")
        packet["sessions"][0]["manual_review"]["regime"] = "bullish"
        with self.assertRaisesRegex(ValueError, "invalid regime"):
            validate_review_packet(packet)


if __name__ == "__main__":
    unittest.main()
