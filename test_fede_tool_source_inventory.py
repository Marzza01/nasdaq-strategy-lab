import json
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parent
REPORT=ROOT/"reports"/"fede_tool_source_inventory_2026-12-03.json"
DOC=ROOT/"FEDE_TOOL_SOURCE_INVENTORY_2026-12-03.md"
PRIMARY_REVIEW=ROOT/"reports"/"fede_killzone_pivots_primary_caption_review_2026-12-03.json"


class TestFedeToolSourceInventory(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=json.loads(REPORT.read_text(encoding="utf-8"))
        cls.doc=DOC.read_text(encoding="utf-8")
        cls.tools={x["id"]:x for x in cls.data["tools"]}

    def test_primary_indicator_video_confirms_exact_public_script_and_settings_scope(self):
        tool=self.tools["ICT-KILLZONE-PIVOTS"]
        self.assertIn("ONLY Indicator I Use",tool["primary_video_title"])
        self.assertEqual(tool["source_authority"],"primary_video_auto_caption_and_official_tradingview_listing")
        self.assertEqual(tool["official_script_page"],"https://www.tradingview.com/script/nW5oGfdO-ICT-Killzones-Pivots-TFO/")
        self.assertEqual(tool["official_script_author"],"tradeforopp")
        self.assertTrue(tool["official_script_open_source"])
        self.assertIn("hit-rate statistics", " ".join(tool["official_script_features"]))
        self.assertIn("independently licensed market data",tool["data_use_boundary"])
        self.assertIn("Trade Forop",tool["documented_purpose"])
        self.assertIn("Asia high",tool["personal_configuration"]["visible_levels"])
        self.assertIn("True Day Open / New York Midnight Open",tool["personal_configuration"]["visible_levels"])
        self.assertIn("Killzone boxes",tool["personal_configuration"]["hidden_elements"])
        self.assertIn("timezone/DST",tool["limitation"])
        self.assertIn("current 2026 usage",tool["limitation"])

    def test_primary_indicator_review_has_timestamped_source_and_no_current_usage_claim(self):
        review=json.loads(PRIMARY_REVIEW.read_text(encoding="utf-8"))
        self.assertEqual(review["status"],"primary_caption_recovered_indicator_identity_and_personal_settings_partially_verified")
        self.assertEqual(review["source"]["url"],"https://www.youtube.com/watch?v=rYrrDLdnge4")
        self.assertGreaterEqual(len(review["verified_findings"]),8)
        self.assertFalse(review["no_signals"] is False)
        self.assertIn("current 2026 configuration", " ".join(review["limitations"]))
        self.assertIn("full spanish auto-caption vtt was recovered",self.doc.lower())

    def test_day4_platform_tools_are_primary_caption_sources(self):
        for key in ("TRADINGVIEW","FX-REPLAY","NOTION","FOREX-FACTORY","METATRADER"):
            self.assertTrue(self.tools[key]["source_authority"].startswith("primary_video_auto_caption"))
        self.assertIn("original YouTube videos",self.data["source_scope_notes"][-1])

    def test_copier_and_prop_firms_are_not_mislabeled_as_signal_tools(self):
        self.assertEqual(self.tools["TRADESYNCER"]["source_authority"],"secondary_editorial_reference_only")
        self.assertEqual(self.tools["APEX-TRADE-COPIER"]["category"],"trade_copier")
        self.assertEqual(self.tools["TRADOVATE"]["category"],"futures_broker_and_order_routing")
        self.assertEqual(self.tools["RITHMIC"]["category"],"futures_broker_data_connection_alternative")
        self.assertEqual(self.tools["NINJATRADER"]["category"],"futures_platform_account_replication")
        self.assertEqual(self.tools["POSITION-SIZE"]["category"],"position_sizing_calculator")
        self.assertIn("not yet tested",self.tools["MYFUND-FUTURES-COPIER"]["limitation"])
        self.assertEqual(self.tools["PROP-FIRM-STACK"]["category"],"funded_futures_accounts")

    def test_document_keeps_student_recommendations_separate_from_personal_usage(self):
        self.assertIn("beginner platform survey",self.doc)
        self.assertIn("do not prove that every tool remains in his 2026 personal stack",self.doc)


if __name__=="__main__":
    unittest.main()
