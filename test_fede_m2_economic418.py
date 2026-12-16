import unittest
from copy import deepcopy
from tempfile import TemporaryDirectory
from pathlib import Path
from fede_m2_dossier417 import M2Store
from fede_m2_economic418 import compare
from test_fede_m2_dossier417 import request
from fede_m2_dossier417 import replay

def packet():
    q=request();r=replay(q)["sequence"]
    q["economic_plan"]=dict(known_at=q["review"]["cut"],evidence_ref="synthetic declaration",trigger="close",
        final_reference_id=r["objectives"]["final_reference_id"],intermediate_reference_id=r["objectives"]["intermediate_reference_id"],
        target_offset_ticks=0,entry_reference="29597.75",stop_bar=q["review"]["bars"][-1]["timestamp"],stop_buffer_ticks=1,
        equity_usd="50000",risk_percent="0.5",contracts=2,entry_fee_per_contract="0.5",exit_fee_per_contract="0.5",
        entry_slippage_ticks=1,exit_slippage_ticks=1)
    return q
class EconomicTests(unittest.TestCase):
    def test_exact_costs_and_blockers(self):
        q=packet();r=replay(q)["economic"]
        self.assertEqual(r["risk"]["per_contract_usd_exact"],"159/2")
        self.assertEqual(r["risk"]["total_usd_exact"],"159")
        self.assertEqual(r["risk"]["maximum_whole_contracts"],3)
        self.assertEqual(r["break_even"]["offset_ticks"],4)
        self.assertFalse(r["comparison_ready"])
        self.assertFalse(r["execution_authorized"])
    def test_reject_foreign_and_future(self):
        q=packet()
        for k,v in (("final_reference_id","foreign"),("stop_bar",q["review"]["cut"]),("trigger","wick"),("risk_percent","0.8"),("target_offset_ticks",-1000)):
            z=deepcopy(q);z["economic_plan"][k]=v
            with self.assertRaises(ValueError):replay(z)
    def test_excess_budget(self):
        q=packet();q["economic_plan"]["contracts"]=4
        r=replay(q)["economic"]
        self.assertIn("planned_quantity_exceeds_budget",r["blockers"])
    def test_persistent_legacy_and_immutable_plan(self):
        with TemporaryDirectory() as d:
            with M2Store(Path(d)/"m2.db",create=True) as s:
                q=packet();legacy={k:v for k,v in q.items() if k!="economic_plan"}
                a=s.save(dict(dossier_id="case",expected_head=None,request=legacy))
                self.assertNotIn("economic",a["result"])
                b=s.save(dict(dossier_id="case",expected_head=a["row_hash"],request=q))
                self.assertIn("economic",b["result"]);self.assertEqual(s.history(),[a,b])
                from fede_m23_stop_attachment import from_store as stop_review, export as stop_export
                import json
                with self.assertRaisesRegex(ValueError,"economics required"):
                    stop_review(model="M2",store=s,row_hash=a["row_hash"])
                stop_path=Path(d)/"stop.json"
                stop=stop_export(model="M2",store=s,row_hash=b["row_hash"],destination=stop_path)
                self.assertEqual(json.loads(stop_path.read_bytes()),stop)
                self.assertEqual(stop["chronology"]["stop_ticks"],b["result"]["economic"]["initial_stop_ticks"])
                self.assertEqual(stop["economic_sha256"],b["result"]["economic"]["economic_sha256"])
                self.assertTrue(stop["persisted_record_verified"])
                self.assertFalse(stop["stop_fill_confirmed"])
                with self.assertRaises(FileExistsError):
                    stop_export(model="M2",store=s,row_hash=b["row_hash"],destination=stop_path)
                self.assertEqual(s.history(),[a,b])
                z=deepcopy(q);z["economic_plan"]["contracts"]=1
                with self.assertRaisesRegex(ValueError,"Economic plan"):s.save(dict(dossier_id="case",expected_head=b["row_hash"],request=z))
