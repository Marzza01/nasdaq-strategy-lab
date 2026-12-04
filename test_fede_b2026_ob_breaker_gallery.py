import tempfile
import unittest
from pathlib import Path

import pandas as pd

from fede_b2026_manual_review_gallery import (
    ROOT,
    PACKET,
    CHART_INDEX,
    build_gallery,
    load_structure_poi_assets,
)
from fede_b2026_ob_breaker_lifecycle_audit import build_audit


class OBBreakerGalleryIntegrationTests(unittest.TestCase):
    def test_six_event_gallery_includes_causal_zone_lifecycle_and_anchor_variants(self):
        packet = pd.read_csv(PACKET, keep_default_na=False)
        charts = pd.read_csv(CHART_INDEX, keep_default_na=False)
        structure = load_structure_poi_assets(ROOT, packet)
        zones, anchors, summary = build_audit()
        lifecycle = {"zones": zones, "anchors": anchors, "summary": summary}

        with tempfile.TemporaryDirectory(dir=ROOT / "reports") as tmp:
            output = Path(tmp) / "gallery"
            audit = build_gallery(packet, charts, ROOT, output, structure, lifecycle)
            page = (output / "index.html").read_text(encoding="utf-8")

        self.assertEqual(audit["unique_manual_review_events"], 6)
        self.assertEqual(audit["source_event_ids"], 7)
        self.assertEqual(audit["structure_pivot_candidates"], 324)
        self.assertEqual(audit["structure_range_candidates"], 137)
        self.assertEqual(audit["ob_breaker_lifecycle_evidence_included"], True)
        self.assertEqual(audit["ob_breaker_zone_rows"], 36)
        self.assertEqual(audit["ob_breaker_anchor_rows"], 48)
        self.assertEqual(audit["source_ob_adjudications"], 0)
        self.assertEqual(audit["source_breaker_adjudications"], 0)
        self.assertEqual(audit["manual_decision_fields_populated"], 0)
        self.assertEqual(page.count('<article class="event">'), 6)
        self.assertIn("Order Block / Breaker: evidencia de ciclo", page)
        self.assertIn("Comparar las cuatro anclas CISD candidatas", page)
        self.assertIn("strict_opposite_close_then_later_overlap", page)
        self.assertIn("15m alternativa", page)
        self.assertIn("CSV ciclo de zonas", page)
        self.assertIn("CSV anclas CISD", page)


if __name__ == "__main__":
    unittest.main()
