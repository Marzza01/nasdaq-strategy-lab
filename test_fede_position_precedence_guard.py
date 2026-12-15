"""Section 550: source frequency rule reaches the complete session review."""
import unittest
from copy import deepcopy
from datetime import datetime,timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from fede_august_session_review422 import run_request
from fede_august_session_complete516 import apply_position_budget_guard
from fede_august_session_panel423 import AugustSessionPanel
from fede_2026_bound_context_review import context_identity,budget_binding
from fede_2026_risk_position_review import review_plan
from fede_2026_session_budget_review import review_budget
from fede_local_journal_store import encode,digest,canonical
from fede_m2_dossier417 import M2Store
from test_fede_m2_poi_binding import packet as dossier_packet
from test_fede_session_poi_projection import ledger,PanelHarness
from test_fede_2026_bound_context_review import packet as context_packet
from test_fede_2026_position_budget_lifecycle import fixture,exit_at

def manifest_fixture(root,linked=False):
    dossier,_,_=dossier_packet()
    cut=datetime.fromisoformat(dossier["review"]["cut"])
    with M2Store(root/"m2.db",create=True) as store:
        row=store.save(dict(dossier_id="a",expected_head=None,request=dossier))
    later=ledger(cut,"M2","a")
    cp=context_packet(model="M2",session=later["session"]);ctx=cp["context"]
    ctx.update(day=later["day"],as_of=cut-timedelta(seconds=120),opportunity_id="a",
        instrument=dossier["instrument"],feed_id=dossier["feed_id"],trigger_seconds=60)
    pre=deepcopy(later);pre["as_of"]=ctx["as_of"]
    for c in pre["coverage"]:c["end"]=c["known_at"]=ctx["as_of"]
    pre["execution_reports"]=[]
    cp["ledger_inputs"]=pre
    _,h=context_identity(ctx)
    for v in cp["conditions"].values():v.update(context_sha256=h,available_at=ctx["as_of"])
    cp["trigger_coverage"].update(context_sha256=h,available_at=ctx["as_of"])
    cp["budget_scope"]=budget_binding(context=ctx,ledger_inputs=pre,known_at=ctx["as_of"],
        evidence_ref="synthetic",all_account_instruments=True)
    q=fixture();ri=q["risk_inputs"];ri["context_packet"]=cp
    ri["plan"].update(context_sha256=h,known_at=ctx["as_of"])
    rr=review_plan(context_packet=cp,plan=ri["plan"])
    pos=ri["position"];entry=cut-timedelta(seconds=90);delta=entry-pos["entry_fill"]["at"]
    pos["as_of"]=cut;pos["order"]["requested_at"]+=delta
    pos["entry_fill"]["at"]+=delta;pos["entry_fill"]["known_at"]+=delta
    pos["plan"]["known_at"]=ctx["as_of"]
    ri["position_binding"].update(risk_plan_sha256=rr["risk_plan_sha256"],
        budget_snapshot_sha256=rr["budget_snapshot_sha256"],known_at=pos["entry_fill"]["known_at"])
    later["execution_reports"]=[]
    if linked:
        later["events"].append(dict(opportunity_id="a",model="M2",state="taken",event_at=entry,known_at=entry,evidence_ref="synthetic"))
        later["execution_reports"].append(dict(trade_id=ri["position_binding"]["trade_id"],opportunity_id="a",
            event_at=entry,known_at=entry,evidence_ref="synthetic"))
    binding=dict(account_scope=ctx["account_scope"],context_sha256=h,risk_plan_sha256=rr["risk_plan_sha256"],
        trade_id=ri["position_binding"]["trade_id"],budget_sha256=digest(review_budget(**later)),known_at=cut,evidence_ref="synthetic")
    manifest=dict(ledger=encode(later),dossiers=dict(M1=None,M2=dict(database="m2.db",row_hash=row["row_hash"]),M3=None))
    base=run_request(manifest,base_dir=root)
    manifest["scenario_adjudications"]=encode(dict(opportunities={m:dict(state="available" if m=="M2" else "no_entry",known_at=cut,evidence_ref="synthetic") for m in ("M1","M2","M3")},
        trade_already_taken=dict(value=linked,known_at=cut,evidence_ref="synthetic"),
        day_conditions_good=dict(value=True,known_at=cut,evidence_ref="synthetic"),
        binding=dict(parent_session_sha256=base["review_sha256"],budget_sha256=digest(base["budget_review"]),
            day=later["day"],session=later["session"],as_of=cut,known_at=cut,
            instrument=dossier["instrument"],feed_id=dossier["feed_id"],evidence_ref="synthetic")))
    return manifest,dict(risk_inputs=ri,binding=binding,closure=None)

class PositionPrecedenceGuardTests(unittest.TestCase):
    def test_unlinked_entry_open_partial_and_closed_block_complete_review(self):
        with TemporaryDirectory() as td:
            root=Path(td);manifest,block=manifest_fixture(root)
            original=run_request(manifest,base_dir=root,include_complete=True)
            self.assertEqual(original["scenario_precedence"]["review"]["selected_scenario_for_manual_review"],"M2")
            for reason,price,n in ((None,104,0),(None,104,1),("tp",110,3),("sl",95,3),("break_even",100.25,3),("manual",102,3)):
                with self.subTest(reason=reason,n=n):
                    q=deepcopy(block);pos=q["risk_inputs"]["position"]
                    if n:
                        x=exit_at(q,50,price,n);pos["exit_fills"]=[x]
                        if reason:q["closure"]=dict(reason=reason,at=x["at"],known_at=x["known_at"],evidence_ref="synthetic")
                    request=dict(manifest,position_lifecycle=encode(q));before=deepcopy(request)
                    result=run_request(request,base_dir=root,include_complete=True)
                    self.assertEqual(request,before)
                    s=result["scenario_precedence"];check=s["position_budget_crosscheck"]
                    self.assertEqual(result["session_review"],original["session_review"])
                    self.assertIsNone(s["review"]["selected_scenario_for_manual_review"])
                    self.assertEqual(s["review"]["status"],"reported_position_consumes_session_slot")
                    self.assertFalse(s["review"]["trade_already_taken"])
                    self.assertTrue(check["claims_conflict_or_unresolved"])
                    self.assertFalse(check["ledger_execution_linked"])
                    self.assertTrue(check["session_slot_consumed_from_supplied_entry"])
                    self.assertFalse(check["slot_released_by_exit"])
                    self.assertEqual(check["reported_remaining_contracts"],3-n)
                    self.assertEqual(check["closure_reason_reported"],reason)
                    self.assertFalse(result["execution_authorized"])
                    self.assertEqual(s["scenario_precedence_sha256"],digest({k:v for k,v in s.items() if k!="scenario_precedence_sha256"}))
                    path=root/"manifest.json";path.write_text(canonical(request),encoding="utf-8")
                    ui=PanelHarness();ui.load_path(path)
                    self.assertEqual(ui.shown["scenario_precedence"]["position_budget_crosscheck"],check)
                    dest=root/("export-"+str(reason)+"-"+str(n)+".json")
                    self.assertEqual(ui.export_complete_path(dest),result)

    def test_linked_entry_preserves_consumed_status_and_hash_binding(self):
        with TemporaryDirectory() as td:
            root=Path(td);manifest,block=manifest_fixture(root,linked=True)
            manifest["position_lifecycle"]=encode(block)
            result=run_request(manifest,base_dir=root,include_complete=True)
            s=result["scenario_precedence"]
            self.assertEqual(s["review"]["status"],"session_trade_budget_consumed")
            self.assertFalse(s["position_budget_crosscheck"]["claims_conflict_or_unresolved"])
            self.assertTrue(s["position_budget_crosscheck"]["ledger_execution_linked"])
            bad=deepcopy(result["position_lifecycle"])
            bad["parent_session_sha256"]="foreign"
            bad["review_sha256"]=digest({k:v for k,v in bad.items() if k!="review_sha256"})
            with self.assertRaisesRegex(ValueError,"identity mismatch"):
                apply_position_budget_guard(result["session_review"],s,bad)

if __name__=="__main__":unittest.main()
