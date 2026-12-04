import json
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parent
REPORT=ROOT/"reports"/"fabio_mbo_data_access_audit_2026-12-04.json"
class TestFabioMboDataAccessAudit(unittest.TestCase):
 @classmethod
 def setUpClass(cls): cls.data=json.loads(REPORT.read_text(encoding="utf-8")); cls.sources={x["id"]:x for x in cls.data["sources"]}
 def test_cme_mbo_is_full_depth_order_level_not_print_only(self):
  s=self.sources["CME-MBO-FIX-DOCUMENTATION"]; t=" ".join(s["findings"]); self.assertIn("every level of every order",t); self.assertIn("Tag 37",t); self.assertIn("CME Globex Market Data Platform FIX/FAST",t)
 def test_public_cme_sample_is_es_not_nq_and_timestamp_precision_conflicts(self):
  s=self.sources["CME-MBO-FIX-DOCUMENTATION"]; self.assertIn("E-mini S&P 500", " ".join(s["findings"])); self.assertIn("not NQ",s["limitation"]); self.assertIn("ms-vs-ns",s["limitation"])
 def test_nq_sample_is_only_a_third_party_lead_and_paused_until_december_5(self):
  s=self.sources["TICKSSTART-NQ-MBO-SAMPLE"]; self.assertIn("2026-12-05", " ".join(s["findings"])); self.assertIn("vendor claims",s["limitation"])
 def test_no_parser_or_sample_is_claimed_and_no_data_actions_were_taken(self):
  self.assertEqual(self.data["repo_inventory"]["python_files_with_mbo_parser_symbols"],0); self.assertEqual(self.data["repo_inventory"]["mbo_related_data_files_found"],0); self.assertTrue(self.data["no_data_downloaded"]); self.assertTrue(self.data["no_parser_created"]); self.assertTrue(self.data["no_backtest_trades"])
if __name__=="__main__": unittest.main()
