import json
import unittest
from pathlib import Path

from fede_b2026_decision_target_review import OUT, document, render_case


class DecisionTargetReviewTests(unittest.TestCase):
    def test_archive_has_seven_variants_with_no_outcomes(self):
        rows = json.loads((OUT / "evidence.json").read_text(encoding="utf-8"))
        self.assertEqual(len(rows), 7)
        self.assertEqual(len({e["event_id"] for e in rows}), 7)
        self.assertEqual(len({e["event_id"][:10] for e in rows}), 6)
        for e in rows:
            self.assertEqual(set(e["levels"]), {"1", "2"})
            self.assertEqual(set(e["paths"]), {"1", "2"})
            for levels in e["levels"].values():
                self.assertTrue(levels)
                for level in levels:
                    self.assertNotIn("target_proxy_touched_within_strategy_window", level)
                    self.assertNotIn("first_target_touch", level)

    def test_secondary_hidden_from_primary_page(self):
        page = (OUT / "index.html").read_text(encoding="utf-8")
        secondary = (OUT / "variant_15m_2026-09-25.html").read_text(encoding="utf-8")
        self.assertEqual(page.count("<article>"), 6)
        self.assertEqual(secondary.count("<article>"), 1)
        self.assertIn("variant_15m_2026-09-25.html", page)
        self.assertNotIn("2026-09-25T10:15:00", page)
        self.assertIn("2026-09-25T10:15:00", secondary)

    def test_chart_links_are_local_and_exist(self):
        import re
        for path in OUT.glob("*.html"):
            page = path.read_text(encoding="utf-8")
            for link in re.findall(r'<img src="([^"]+)"', page):
                self.assertTrue((OUT / link).is_file())
                self.assertIn("/at_ifvg/", link)
