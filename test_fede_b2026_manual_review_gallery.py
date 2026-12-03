import tempfile
import unittest
from pathlib import Path

import pandas as pd

from fede_b2026_manual_review_gallery import build_gallery
from fede_b2026_manual_adjudication_packet import MANUAL_DECISION_FIELDS


class ManualReviewGalleryTests(unittest.TestCase):
    def fixture(self, root: Path):
        chart_a = root / "chart_a.svg"
        chart_b = root / "chart_b.svg"
        chart_a.write_text("<svg/>", encoding="utf-8")
        chart_b.write_text("<svg/>", encoding="utf-8")
        for name in ("decision_a.svg", "decision_b.svg"):
            (root / name).write_text("<svg/>", encoding="utf-8")
        packet_row = {
            "event_id": "event-a",
            "source_event_ids": "event-a;event-a-15m",
            "trading_date": "2026-09-25",
            "chronology_class": "cross_window_or_outside_penetration",
            "penetration_available_at_et": "2026-09-25T01:32:00-04:00",
            "reclaim_available_at_et": "2026-09-25T09:30:00-04:00",
            "level_name": "prev_day_high",
            "level_price": 30827.5,
            "candidate_target_name_proxy": "prev_day_low",
            "candidate_target_price_proxy": 30370.75,
            "alternative_ifvg_timeframes_minutes": "5;15",
            "event_time_context_status": "causal_context_and_level_mapping_complete",
            "review_rank": 3,
        }
        for field in MANUAL_DECISION_FIELDS:
            packet_row[field] = ""
        packet = pd.DataFrame([packet_row])
        charts = pd.DataFrame([
            {"event_id": "event-a", "status": "created", "chart_path": "chart_a.svg",
             "decision_chart_path": "decision_a.svg", "decision_bar_count": 20,
             "ifvg_timeframe_minutes": 5, "bar_count": 36, "manual_review_required": True},
            {"event_id": "event-a-15m", "status": "created", "chart_path": "chart_b.svg",
             "decision_chart_path": "decision_b.svg", "decision_bar_count": 22,
             "ifvg_timeframe_minutes": 15, "bar_count": 36, "manual_review_required": True},
        ])
        return packet, charts

    def test_groups_alternative_timeframe_charts_under_one_event(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            packet, charts = self.fixture(root)
            out = root / "gallery"
            audit = build_gallery(packet, charts, root, out)
            page = (out / "index.html").read_text(encoding="utf-8")
            self.assertEqual(audit["unique_manual_review_events"], 1)
            self.assertEqual(audit["chart_files_verified"], 2)
            self.assertEqual(page.count("<article class=\"event\">"), 1)
            self.assertEqual(page.count("<section class=\"chart\">"), 2)
            self.assertIn("Objetivo candidato", page)
            self.assertIn('<img src="../decision_a.svg"', page)
            self.assertNotIn('<img src="../decision_b.svg"', page)
            self.assertNotIn('<img src="../chart_', page)

    def test_missing_chart_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            packet, charts = self.fixture(root)
            (root / "chart_b.svg").unlink()
            with self.assertRaisesRegex(FileNotFoundError, "chart missing"):
                build_gallery(packet, charts, root, root / "gallery")

    def test_populated_manual_field_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            packet, charts = self.fixture(root)
            packet.loc[0, "daily_bias"] = "long"
            with self.assertRaisesRegex(ValueError, "must remain blank"):
                build_gallery(packet, charts, root, root / "gallery")

    def test_chart_index_must_cover_all_source_event_ids(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            packet, charts = self.fixture(root)
            charts = charts.iloc[:1]
            with self.assertRaisesRegex(ValueError, "chart index/source event mismatch"):
                build_gallery(packet, charts, root, root / "gallery")


if __name__ == "__main__":
    unittest.main()
