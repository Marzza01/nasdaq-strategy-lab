import json
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parent
REPORT=ROOT/"reports"/"fabio_official_tool_source_audit_2026-12-03.json"
DOC=ROOT/"FABIO_OFFICIAL_TOOL_SPECIFICATION_2026-12-03.md"


class TestFabioOfficialToolSourceAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=json.loads(REPORT.read_text(encoding="utf-8"))
        cls.doc=DOC.read_text(encoding="utf-8")
        cls.sources={x["id"]:x for x in cls.data["sources"]}

    def test_required_official_tool_sources_are_present(self):
        required={"WCE-COURSE","IVB-HELP","EFFORT-HELP","BIG-TRADES-HELP","SPEED-TAPE-HELP","DEEP-PRINT-HELP","DEEP-PROFILE-HELP","CVD-HELP","REGRESSION-HELP","DYNAMIC-WALLS-HELP"}
        required.update({"CME-MBO-FIX-DOCUMENTATION","CME-DATAMINE-DELIVERY","TICKSSTART-NQ-MBO-SAMPLE"})
        self.assertTrue(required.issubset(self.sources))
        self.assertEqual(len(self.sources),43)
        for key in required:
            self.assertTrue(self.sources[key]["url"].startswith("https://"),key)
            self.assertTrue(self.sources[key]["content"].strip(),key)
            self.assertTrue(self.sources[key]["limitation"].strip(),key)

    def test_ivb_parameters_are_documented_without_inventing_proprietary_formula(self):
        text=self.sources["IVB-HELP"]["content"]
        for item in ("15/30/60", "vendor recommends 30m", "Protection", "Ext. Avg", "Ext. Std-1"):
            self.assertIn(item,text)
        self.assertIn("No model coefficients",self.sources["IVB-HELP"]["limitation"])

    def test_effort_is_nq_40_range_preoptimized_and_proprietary(self):
        source=self.sources["EFFORT-HELP"]
        text=source["content"]
        for item in ("NQ-specific","40 Range","Purple","green","moving average",
                     "Auto Color None/Slope","directional-bias/zone-condition changes",
                     "sound or popup message"):
            self.assertIn(item,text)
        self.assertEqual(source["updated"],"2026-11-19")
        self.assertIn("Formula",source["limitation"])
        self.assertIn("not been proven to be the same indicator",source["limitation"])

    def test_nasdaq_effort_vendor_alias_mapping_remains_unverified(self):
        report_path=ROOT/"reports"/"fabio_nasdaq_effort_name_reconciliation_2026-12-04.json"
        report=json.loads(report_path.read_text(encoding="utf-8"))
        self.assertEqual(report["status"],"name_mapping_not_established_keep_source_references_separate")
        mapping=report["mapping"]
        self.assertIsNone(mapping["nasdaq_effort_equals_deep_m_effort_nq"])
        self.assertIsNone(mapping["deep_effort_equals_deep_m_effort_nq"])
        self.assertIsNone(mapping["deep_effort_equals_nasdaq_effort"])
        self.assertFalse(report["implementation_boundary"]["generic_40_tick_span_proxy_is_vendor_40_range"])
        self.assertFalse(report["implementation_boundary"]["generic_moving_average_is_deep_m_effort"])
        self.assertFalse(report["implementation_boundary"]["live_signal_enabled"])

    def test_deep_trades_requires_mbo_and_dxfeed_level_two(self):
        text=self.sources["BIG-TRADES-HELP"]["content"]
        for item in ("MBO","Rithmic Level 1/2","dxFeed Level 2","dxFeed Level 1 is unsupported"):
            self.assertIn(item,text)

    def test_reversal_is_a_separate_partial_family_not_merged_into_futures_models(self):
        reversal=self.sources["DEEP-TRADES-REVERSAL-LIVE"]
        self.assertIn("2026-11-25",reversal["content"])
        self.assertIn("80 Range",reversal["content"])
        self.assertIn("GEX",reversal["content"])
        self.assertIn("original audio",reversal["limitation"])
        self.assertIn("original audio",reversal["limitation"])
        self.assertIn("Linear Regression 50",reversal["content"])
        families={x["id"]:x for x in self.data["method_families"]}
        self.assertEqual(families["F-REVERSAL-GEX"]["status"],"partial_vendor_live_demo")
        self.assertTrue(all(x["must_keep_separate"] for x in self.data["method_families"]))

    def test_deep_frame_engine_official_vendor_post_is_primary_but_formula_is_open(self):
        source=self.sources["DEEP-FRAME-ENGINE-LINKEDIN"]
        presentation=self.sources["DEEP-FRAME-ENGINE-PRESENTATION"]
        self.assertIn("2,943 cues",presentation["content"])
        self.assertIn("five-minute/time chart",presentation["content"])
        self.assertIn("Five Candle Rule",presentation["limitation"])
        self.assertIn("more than five years",source["content"])
        self.assertIn("weekly updates",source["content"])
        self.assertIn("3.3 sessions",source["content"])
        self.assertIn("historical probabilities",source["content"])
        self.assertIn("hold/streak definition",source["limitation"])
        families={x["id"]:x for x in self.data["method_families"]}
        self.assertTrue(families["F-DEEP-FRAME-ENGINE"]["must_keep_separate"])

    def test_deep_effort_is_distinct_from_drift_model(self):
        source=self.sources["SIGNATURE-DEEP-EFFORT"]
        for item in ("VSA law of effort/result","Heavy volume with little price progress","low effort with large price progress","partial at about 50%","countertrend"):
            self.assertIn(item,source["content"])
        families={x["id"]:x for x in self.data["method_families"]}
        self.assertTrue(families["F-DEEP-EFFORT"]["must_keep_separate"])
        self.assertTrue(families["F-DRIFT"]["must_keep_separate"])

    def test_five_edges_are_recorded_as_broad_portfolio_overview_only(self):
        source=self.sources["FIVE-STRUCTURAL-EDGES"]
        for item in ("post-earnings-announcement drift","IVB/initial volume breakout","politician-trade tracking","option premium harvesting","Bitcoin accumulation"):
            self.assertIn(item,source["content"])
        self.assertIn("high-level overview",source["limitation"])

    def test_risk_protocol_distinguishes_four_account_environments(self):
        source=self.sources["RISK-PROTOCOL-VIDEO"]
        for item in ("hedge fund","prop evaluation","competition","personal accounts"):
            self.assertIn(item,source["content"])
        self.assertIn("not universal advice",source["limitation"])

    def test_deepgamma_official_studies_are_documented_with_instrument_limits(self):
        required={"DEEPGAMMA-OVERVIEW","OPTION-BIG-FLOWS","OPTION-DELTA","OPTION-ENVELOPES","OPTION-ENVELOPES-ADVANCED","OPTION-EXPECTED-MOVE","OPTION-GEX-HEATMAP","OPTION-GEX-PROFILE","OPTION-GEX-HEDGING","OPTION-LEVELS","OPTION-LEVELS-ADVANCED","OPTION-SUMMARY"}
        self.assertTrue(required.issubset(self.sources))
        self.assertIn("SPX only",self.sources["OPTION-BIG-FLOWS"]["content"])
        self.assertIn("USD 1,000,000",self.sources["OPTION-BIG-FLOWS"]["content"])
        self.assertIn("Future contracts",self.sources["OPTION-DELTA"]["content"])
        self.assertIn("SPX only",self.sources["OPTION-GEX-PROFILE"]["content"])
        families={x["id"]:x for x in self.data["method_families"]}
        self.assertEqual(families["F-REVERSAL-GEX"]["vendor_tool_mapping_status"],"official_suite_documented_live_usage_not_fully_verified")

    def test_official_orderflow_templates_and_profile_tools_are_catalogued(self):
        required={"ORDERFLOW-TEMPLATES","MARKET-PROFILE-TPO","DEEP-PROFILE-VALUES","IMPORTANT-LEVELS","SESSION-MARKER","IMBALANCE-TRACKER","ON-CANDLE-STATS","VWAP-ENVELOPES","DEEPCHART-WEB-OVERVIEW"}
        self.assertTrue(required.issubset(self.sources))
        self.assertIn("Advanced Orderflow",self.sources["ORDERFLOW-TEMPLATES"]["content"])
        self.assertIn("Market Profiling",self.sources["ORDERFLOW-TEMPLATES"]["content"])
        self.assertIn("not proof",self.sources["ORDERFLOW-TEMPLATES"]["limitation"])

    def test_no_signal_or_order_claims(self):
        self.assertTrue(self.data["no_signals"])
        self.assertTrue(self.data["no_backtest_trades"])
        self.assertTrue(self.data["no_live_orders"])
        self.assertIn("not a declaration that all methodologies are fully specified",self.doc)


if __name__=="__main__":
    unittest.main()
