import json
import unittest
from pathlib import Path
from fede_b2026_ten_second_provenance_reconciliation import build_audit

ROOT=Path(__file__).resolve().parent
REPORT=ROOT/"reports"/"fede_b2026_ten_second_provenance_reconciliation_2026-12-05.json"
DOC=ROOT/"FEDE_B2026_TEN_SECOND_PROVENANCE_RECONCILIATION_2026-12-05.md"

class ProvenanceReconciliationTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.data=build_audit()

 def test_provider_identified_without_claiming_binary_authentication(self):
  p=self.data["provider_identification"]
  self.assertEqual(p["provider"],"Historical Futures Data")
  self.assertEqual(p["confidence"],"strong_catalog_and_filename_match")
  self.assertFalse(p["public_binary_sha256_match_performed"])
  self.assertTrue(p["not_a_tick_tape"])

 def test_roll_anchor_and_adjustments(self):
  r=self.data["published_roll_ledger"]
  self.assertEqual(r["anchor_contract"],"MNQZ26-CME")
  self.assertEqual(r["adjustments_to_anchor"],{"MNQZ26-CME":0.0,"MNQU26-CME":289.5,"MNQM26-CME":592.5})

 def test_contract_mapping_for_three_target_dates(self):
  m={x["date"]:x for x in self.data["target_contract_mapping"]}
  self.assertEqual(m["2026-06-03"]["contract"],"MNQM26-CME")
  self.assertEqual(m["2026-06-03"]["adjustment_to_anchor"],592.5)
  self.assertEqual(m["2026-10-07"]["contract"],"MNQZ26-CME")
  self.assertEqual(m["2026-10-14"]["contract"],"MNQZ26-CME")
  self.assertEqual(m["2026-10-07"]["adjustment_to_anchor"],0.0)

 def test_october_and_november_ohlc_match(self):
  s=self.data["multialphas_price_basis_reconciliation"]["segments"]
  for month in ("october","november"):
   self.assertEqual(s[month]["matched_minutes"],s[month]["all_ohlc_exact"])
  self.assertEqual(s["october"]["volume_mismatches"],18)
  self.assertEqual(s["november"]["volume_mismatches"],22)

 def test_september_pre_roll_difference_matches_roll_adjustment(self):
  p=self.data["multialphas_price_basis_reconciliation"]["segments"]["september_pre_2026_roll"]
  self.assertGreater(p["all_ohlc_plus_289_5"],10000)
  self.assertGreater(p["all_ohlc_plus_289_5"],p["all_ohlc_exact"])

 def test_both_target_event_minutes_match_full_ohlcv(self):
  e={x["date"]:x for x in self.data["target_event_reconciliation"]}
  self.assertTrue(e["2026-10-07"]["all_ohlcv_exact_match"])
  self.assertTrue(e["2026-10-14"]["all_ohlcv_exact_match"])
  self.assertEqual(e["2026-10-07"]["ten_second_bar_count"],6)
  self.assertEqual(e["2026-10-14"]["ten_second_bar_count"],6)

 def test_target_date_mnq_ticks_not_locally_present(self):
  for x in self.data["target_contract_mapping"]:
   self.assertFalse(x["raw_tick_file_locally_available"])
  self.assertEqual(self.data["summary"]["raw_mnq_ticks_locally_available_for_target_dates"],0)

 def test_no_adjudication_or_trade_permissions_created(self):
  s=self.data["summary"]
  self.assertEqual(s["manual_adjudications"],0)
  self.assertEqual(s["trade_signals"],0)
  self.assertEqual(s["backtest_trades"],0)
  self.assertEqual(s["live_orders"],0)

 def test_report_written_and_preserves_limitations(self):
  self.assertTrue(REPORT.exists())
  self.assertTrue(DOC.exists())
  d=json.loads(REPORT.read_text(encoding="utf-8"))
  self.assertEqual(d["summary"]["target_event_minutes_ohlcv_exact"],2)
  md=DOC.read_text(encoding="utf-8")
  self.assertIn("MNQM26-CME",md)
  self.assertIn("MNQZ26-CME",md)
  self.assertIn("no se pudo cotejar el sha-256",md.lower())
  self.assertIn("No se completan campos manuales",md)

if __name__=="__main__": unittest.main()
