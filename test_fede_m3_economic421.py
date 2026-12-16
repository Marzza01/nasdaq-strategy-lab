import unittest
from copy import deepcopy
from tempfile import TemporaryDirectory
from pathlib import Path
from fede_m3_dossier420 import M3Store,replay,checklist,backup,restore
from test_fede_m3_dossier420 import request

def packet():
    q=request();r=replay(q)["sequence"]
    q["economic_plan"]=dict(known_at=q["review"]["cut"],evidence_ref="synthetic declaration",trigger="context_only",
        destination_id=r["destination"]["id"],entry_reference="29369",take_profit="29404",
        stop_bar=q["review"]["bars"][-1]["timestamp"],stop_buffer_ticks=1,equity_usd="50000",risk_percent="0.5",
        contracts=2,entry_fee_per_contract="0.5",exit_fee_per_contract="0.5",entry_slippage_ticks=1,exit_slippage_ticks=1)
    return q
class EconomicTests(unittest.TestCase):
    def test_scenario_math_and_missing_tape(self):
        r=replay(packet())["economic"]
        self.assertEqual(r["risk"]["per_contract_usd_exact"],"86")
        self.assertEqual(r["risk"]["total_usd_exact"],"172")
        self.assertEqual(r["risk"]["maximum_whole_contracts"],2)
        self.assertEqual(r["destination"]["tp_relation"],"inside_zone")
        self.assertEqual(r["break_even"]["offset_ticks"],4)
        self.assertIn("native_30s_prefix_unavailable",r["blockers"])
        self.assertIn("context_only_no_trigger_binding",r["blockers"])
        self.assertFalse(r["comparison_ready"]);self.assertFalse(r["execution_authorized"])
    def test_explicit_target_relations(self):
        q=packet()
        for px,relation in (("29402.75","before_near_edge"),("29403","near_edge"),("29419.75","far_edge"),("29420","beyond_far_edge")):
            q["economic_plan"]["take_profit"]=px
            r=replay(q)["economic"]
            self.assertEqual(r["destination"]["tp_relation"],relation)
        self.assertIn("tp_beyond_selected_destination_review",r["blockers"])
    def test_reject_false_binding(self):
        q=packet()
        for k,v in (("destination_id","foreign"),("trigger","close"),("stop_bar",q["review"]["cut"]),("risk_percent","0.8"),("take_profit","29369")):
            z=deepcopy(q);z["economic_plan"][k]=v
            with self.assertRaises(ValueError):replay(z)
        q["economic_plan"]["contracts"]=3
        self.assertIn("planned_quantity_exceeds_budget",replay(q)["economic"]["blockers"])
    def test_legacy_and_plan_revisions(self):
        with TemporaryDirectory() as d:
            p=Path(d);q=packet();old={k:v for k,v in q.items() if k!="economic_plan"}
            with M3Store(p/"m3.db",create=True) as s:
                a=s.save(dict(dossier_id="case",expected_head=None,request=old))
                self.assertNotIn("economic",a["result"])
                b=s.save(dict(dossier_id="case",expected_head=a["row_hash"],request=q))
                self.assertEqual(s.history(),[a,b])
                from fede_m23_stop_attachment import from_store as stop_review, export as stop_export
                import json
                with self.assertRaisesRegex(ValueError,"economics required"):
                    stop_review(model="M3",store=s,row_hash=a["row_hash"])
                stop_path=p/"stop.json"
                stop=stop_export(model="M3",store=s,row_hash=b["row_hash"],destination=stop_path)
                self.assertEqual(json.loads(stop_path.read_bytes()),stop)
                self.assertEqual(stop["chronology"]["stop_ticks"],b["result"]["economic"]["initial_stop_ticks"])
                self.assertEqual(stop["economic_sha256"],b["result"]["economic"]["economic_sha256"])
                self.assertTrue(stop["persisted_record_verified"])
                self.assertFalse(stop["stop_fill_confirmed"])
                with self.assertRaises(FileExistsError):
                    stop_export(model="M3",store=s,row_hash=b["row_hash"],destination=stop_path)
                self.assertEqual(s.history(),[a,b])
                self.assertEqual(checklist(s,b["row_hash"])["economic_review_sha256"],b["result"]["economic"]["economic_sha256"])
                for z in (old,deepcopy(q)):
                    if "economic_plan" in z:z["economic_plan"]["contracts"]=1
                    with self.assertRaisesRegex(ValueError,"Economic plan"):s.save(dict(dossier_id="case",expected_head=b["row_hash"],request=z))
            backup(p/"m3.db",p/"arc.json");restore(p/"arc.json",p/"copy.db")
            with M3Store(p/"copy.db") as s:
                self.assertEqual(s.history(),[a,b])
                self.assertEqual(stop_review(model="M3",store=s,row_hash=b["row_hash"]),stop)
