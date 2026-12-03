import unittest
from types import SimpleNamespace
from xml.etree import ElementTree

import pandas as pd

from fede_b2026_chart_review_v2 import decision_bars, local_bounds, svg_chart, validate_event_chronology


class ChartReviewV2Tests(unittest.TestCase):
    def fixture(self):
        event = SimpleNamespace(
            event_id="event-a",
            trading_date="2026-06-03",
            window="ny_am_0930_1100",
            candidate_timeframe_minutes=1,
            sweep_direction=-1,
            level_name="prev_week_high",
            level_price=100.5,
            fvg_lower=100.1,
            fvg_upper=100.3,
            inversion_close=100.25,
            candidate_target_price=90.0,
            candidate_target_name="far_low",
            sweep_available_at="2026-06-03T09:40:00-04:00",
            ifvg_available_at="2026-06-03T09:42:00-04:00",
        )
        bars = pd.DataFrame([
            {"low": 99.5, "high": 100.7, "open": 99.8, "close": 100.2,
             "timestamp_local": "2026-06-03T13:40:00Z"},
            {"low": 99.9, "high": 100.6, "open": 100.2, "close": 100.4,
             "timestamp_local": "2026-06-03T13:41:00Z"},
            {"low": 99.8, "high": 100.8, "open": 100.4, "close": 100.5,
             "timestamp_local": "2026-06-03T13:42:00Z"},
        ])
        chronology = {
            "event_id": "event-a",
            "trading_date": "2026-06-03",
            "candidate_window": "ny_am_0930_1100",
            "penetration_available_at_et": "2026-06-03T09:40:00-04:00",
            "reclaim_available_at_et": "2026-06-03T09:40:00-04:00",
            "ifvg_available_at_et": "2026-06-03T09:42:00-04:00",
            "fvg_created_available_at_et": "2026-06-03T09:40:00-04:00",
            "level_name": "prev_week_high",
            "level_price": 100.5,
            "candidate_trade_direction": "short",
            "ifvg_timeframe_minutes": 1,
        }
        return event, bars, chronology

    def test_five_minute_ifvg_marker_aligns_with_one_minute_axis(self):
        event, bars, chronology = self.fixture()
        event.candidate_timeframe_minutes = chronology["ifvg_timeframe_minutes"] = 5
        root = ElementTree.fromstring(svg_chart(event, bars, chronology=chronology))
        tick = next(t for t in root.findall("{*}text") if t.text == "09:42")
        marker = next(line for line in root.findall("{*}line")
                      if line.get("stroke") == "#2563eb" and line.get("stroke-dasharray") == "5 4")
        self.assertEqual(marker.get("x1"), tick.get("x"))

    def test_decision_cutoff_excludes_bar_opening_at_ifvg(self):
        event, bars, chronology = self.fixture()
        bars["timestamp_local"] = pd.to_datetime(bars.timestamp_local, utc=True)
        bars["trading_date"] = event.trading_date
        event.inversion_close = bars.iloc[1].close
        selected = decision_bars(bars, event, chronology)
        self.assertEqual(selected.index.tolist(), [0, 1])

    def test_distant_target_does_not_compress_local_zoom(self):
        event, bars, _ = self.fixture()
        lo, hi = local_bounds(event, bars)
        self.assertLess(lo, 99.5)
        self.assertGreater(hi, 100.8)
        self.assertGreater(lo, 90.0)

    def test_distant_target_is_labeled_off_scale(self):
        event, bars, chronology = self.fixture()
        svg = svg_chart(event, bars, chronology=chronology)
        self.assertIn("OFF-SCALE", svg)
        self.assertIn("far_low", svg)
        self.assertIn("90.00", svg)

    def test_local_target_is_drawn_in_range(self):
        event, bars, chronology = self.fixture()
        event.candidate_target_price = 99.75
        svg = svg_chart(event, bars, chronology=chronology)
        self.assertIn("Primary target proxy far_low", svg)
        self.assertNotIn("OFF-SCALE", svg)

    def test_requires_source_chronology(self):
        event, bars, _ = self.fixture()
        with self.assertRaisesRegex(ValueError, "source chronology is required"):
            svg_chart(event, bars)

    def test_off_chart_penetration_is_not_pinned_to_first_candle(self):
        event, bars, chronology = self.fixture()
        chronology["penetration_available_at_et"] = "2026-06-03T09:30:00-04:00"
        svg = svg_chart(event, bars, chronology=chronology)
        self.assertIn("Penetration 09:30:00 ET", svg)
        self.assertIn("BEFORE CHART WINDOW; not plotted on candles", svg)
        self.assertIn("Reclaim 09:40:00 ET", svg)

    def test_event_id_mismatch_fails_closed(self):
        event, _, chronology = self.fixture()
        chronology["event_id"] = "wrong-event"
        with self.assertRaisesRegex(ValueError, "event_id does not match"):
            validate_event_chronology(event, chronology)

    def test_chronology_window_mismatch_fails_closed(self):
        event, _, chronology = self.fixture()
        chronology["candidate_window"] = "asia_0800_0930"
        with self.assertRaisesRegex(ValueError, "window does not match"):
            validate_event_chronology(event, chronology)

    def test_chronology_requires_penetration_before_reclaim_before_ifvg(self):
        event, _, chronology = self.fixture()
        chronology["penetration_available_at_et"] = "2026-06-03T09:43:00-04:00"
        with self.assertRaisesRegex(ValueError, "penetration <= reclaim <= IFVG"):
            validate_event_chronology(event, chronology)

    def test_candidate_sweep_timestamp_is_not_used_for_penetration(self):
        event, bars, chronology = self.fixture()
        event.sweep_available_at = "2026-06-03T09:40:00-04:00"
        chronology["penetration_available_at_et"] = "2026-06-03T09:39:00-04:00"
        svg = svg_chart(event, bars, chronology=chronology)
        self.assertIn("Penetration 09:39:00 ET", svg)
        self.assertIn("Reclaim 09:40:00 ET", svg)
        self.assertNotIn("Penetration 09:40:00 ET", svg)

    def test_candidate_sweep_timestamp_must_match_reclaim(self):
        event, _, chronology = self.fixture()
        event.sweep_available_at = "2026-06-03T09:41:00-04:00"
        with self.assertRaisesRegex(ValueError, "must match chronology reclaim time"):
            validate_event_chronology(event, chronology)

    def test_direction_mismatch_fails_closed(self):
        event, _, chronology = self.fixture()
        chronology["candidate_trade_direction"] = "long"
        with self.assertRaisesRegex(ValueError, "direction does not match"):
            validate_event_chronology(event, chronology)


if __name__ == "__main__":
    unittest.main()
