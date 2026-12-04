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


class RangeNestingGalleryTests(unittest.TestCase):
    def test_gallery_exposes_geometric_range_hierarchy_without_external_labels(self):
        packet = pd.read_csv(PACKET, keep_default_na=False)
        charts = pd.read_csv(CHART_INDEX, keep_default_na=False)
        structure = load_structure_poi_assets(ROOT, packet)
        zones, anchors, ob_summary = build_audit()
        ob_breaker = {"zones": zones, "anchors": anchors, "summary": ob_summary}
        daily = load_daily_bias_context(ROOT, packet)
        smt = load_smt_context(ROOT, packet)

        self.assertEqual(len(structure["range_nesting"]), 137)
        self.assertIn("higher_tf_container_count", structure["ranges"].columns)
        self.assertIn("lower_tf_contained_candidate_count", structure["ranges"].columns)

        with tempfile.TemporaryDirectory(dir=ROOT / "reports") as tmp:
            output = Path(tmp) / "gallery"
            audit = build_gallery(packet, charts, ROOT, output, structure, ob_breaker, daily, smt)
            page = (output / "index.html").read_text(encoding="utf-8")

        self.assertEqual(audit["range_nesting_candidates"], 137)
        self.assertEqual(audit["range_candidates_contained_by_higher_tf_candidate"], 78)
        self.assertEqual(audit["range_candidates_containing_lower_tf_candidates"], 47)
        self.assertEqual(audit["manual_external_range_selections"], 0)
        self.assertEqual(audit["manual_decision_fields_populated"], 0)
        self.assertIn("Contencion entre TF", page)
        self.assertIn("78/137", page)
        self.assertIn("TF superiores que contienen", page)
        self.assertIn("CSV jerarquia de rangos", page)
        self.assertIn("no equivale a estructura externa/interna", page)


if __name__ == "__main__":
    unittest.main()
