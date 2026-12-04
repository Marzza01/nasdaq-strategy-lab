import tempfile
import unittest
from pathlib import Path

import pandas as pd

from fede_b2026_manual_review_gallery import (
    ROOT,
    PACKET,
    CHART_INDEX,
    build_gallery,
    load_daily_bias_context,
    load_smt_context,
    load_structure_poi_assets,
)
from fede_b2026_ob_breaker_lifecycle_audit import build_audit


class BiasSMTGalleryIntegrationTests(unittest.TestCase):
    def test_gallery_embeds_bias_context_and_protected_swing_candidates_without_labels(self):
        packet = pd.read_csv(PACKET, keep_default_na=False)
        charts = pd.read_csv(CHART_INDEX, keep_default_na=False)
        structure = load_structure_poi_assets(ROOT, packet)
        daily = load_daily_bias_context(ROOT, packet)
        smt = load_smt_context(ROOT, packet)
        zones, anchors, summary = build_audit()
        ob_breaker = {"zones": zones, "anchors": anchors, "summary": summary}

        with tempfile.TemporaryDirectory(dir=ROOT / "reports") as tmp:
            output = Path(tmp) / "gallery"
            audit = build_gallery(packet, charts, ROOT, output, structure, ob_breaker, daily, smt)
            page = (output / "index.html").read_text(encoding="utf-8")

        self.assertEqual(len(daily), 6)
        self.assertEqual(len(smt["rows"]), 54)
        self.assertEqual(audit["daily_bias_ohlc_context_included"], True)
        self.assertEqual(audit["daily_bias_manual_labels"], 0)
        self.assertEqual(audit["smt_protected_swing_context_included"], True)
        self.assertEqual(audit["smt_primary_sensitivity_rows"], 54)
        self.assertEqual(audit["smt_interval_event_observations"], 232)
        self.assertEqual(audit["manual_protected_swing_adjudications"], 0)
        self.assertTrue(audit["protected_swing_worksheet_included"])
        self.assertEqual(audit["protected_swing_worksheet_rows"], 6)
        self.assertEqual(audit["protected_swing_worksheet_fields"], 8)
        self.assertEqual(audit["protected_swing_worksheet_populated_fields"], 0)
        self.assertTrue(audit["external_internal_worksheet_included"])
        self.assertEqual(audit["external_internal_worksheet_rows"], 6)
        self.assertEqual(audit["external_internal_worksheet_fields"], 7)
        self.assertEqual(audit["external_internal_worksheet_populated_fields"], 0)
        self.assertTrue(audit["daily_fvg_inventory_available"])
        self.assertEqual(audit["daily_fvg_inventory_candidates"],88)
        self.assertEqual(audit["daily_fvg_event_context_rows"],242)
        self.assertFalse(audit["daily_fvg_history_complete"])
        self.assertEqual(audit["manual_decision_fields_populated"], 0)
        self.assertEqual(page.count('<article class="event">'), 6)
        self.assertIn("Daily Bias: contexto OHLC", page)
        self.assertIn("SMT y Protected High / Protected Low: candidatos", page)
        self.assertIn("Posicion del cierre diario anterior", page)
        self.assertIn("Nueva vela completa", page)
        self.assertIn("mapeo direccional NQ/ES permanece sin asignar", page)
        self.assertIn("La expiracion SMT al alcanzar el objetivo no se evalua", page)


if __name__ == "__main__":
    unittest.main()
