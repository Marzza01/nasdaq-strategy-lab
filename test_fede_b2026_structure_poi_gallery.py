import tempfile
import unittest
from pathlib import Path
import pandas as pd

from fede_b2026_manual_review_gallery import (
    ROOT,PACKET,CHART_INDEX,load_structure_poi_assets,build_gallery
)
from fede_b2026_structure_poi_adjudication_packet import write_report

class StructurePOIGalleryIntegrationTests(unittest.TestCase):
    def test_six_event_gallery_embeds_causal_swing_range_and_poi_evidence(self):
        write_report()
        packet=pd.read_csv(PACKET,keep_default_na=False)
        charts=pd.read_csv(CHART_INDEX,keep_default_na=False)
        assets=load_structure_poi_assets(ROOT,packet)
        with tempfile.TemporaryDirectory(dir=ROOT / "reports") as tmp:
            out=Path(tmp)/"gallery"
            audit=build_gallery(packet,charts,ROOT,out,assets)
            page=(out/"index.html").read_text(encoding="utf-8")
        self.assertEqual(audit["unique_manual_review_events"],6)
        self.assertEqual(audit["source_event_ids"],7)
        self.assertEqual(audit["chart_files_verified"],7)
        self.assertEqual(audit["structure_pivot_candidates"],324)
        self.assertEqual(audit["structure_range_candidates"],137)
        self.assertEqual(audit["fvg_poi_candidates"],3)
        self.assertEqual(audit["manual_decision_fields_populated"],0)
        self.assertEqual(audit["manual_structure_labels_populated"],0)
        self.assertTrue(audit["protected_swing_worksheet_included"])
        self.assertEqual(audit["protected_swing_worksheet_rows"],6)
        self.assertEqual(audit["protected_swing_worksheet_fields"],8)
        self.assertEqual(audit["protected_swing_worksheet_populated_fields"],0)
        self.assertIn("Abrir hoja CSV de Protected High/Low",page)
        self.assertTrue(audit["external_internal_worksheet_included"])
        self.assertEqual(audit["external_internal_worksheet_rows"],6)
        self.assertEqual(audit["external_internal_worksheet_fields"],7)
        self.assertEqual(audit["external_internal_worksheet_populated_fields"],0)
        self.assertTrue(audit["daily_fvg_inventory_available"])
        self.assertEqual(audit["daily_fvg_inventory_candidates"],88)
        self.assertEqual(audit["daily_fvg_event_context_rows"],242)
        self.assertFalse(audit["daily_fvg_history_complete"])
        self.assertIn("Abrir hoja CSV de liquidez externa/interna",page)
        self.assertIn("Ver candidatos Daily FVG",page)
        self.assertIn("Ver FVG disponibles por evento",page)
        self.assertIn("Ver pivotes candidatos mas recientes",page)
        self.assertIn("Pares de rango candidatos",page)
        self.assertIn("Candidatos FVG-POI conservadores",page)
        self.assertIn("28,108.00-28,109.00",page)
        self.assertIn("30,870.75-30,997.50",page)
        self.assertIn("31,269.00-31,298.50",page)
        self.assertIn("No hay candidato en el filtro conservador FVG-only",page)
        self.assertIn("1w",page)
        self.assertIn("1d",page)
        self.assertEqual(page.count('<article class="event">'),6)

if __name__=="__main__":unittest.main()
