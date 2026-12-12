import unittest
from copy import deepcopy
from tempfile import TemporaryDirectory
from pathlib import Path
from fede_partial_journal_lifecycle import reconcile_saved,read_packet
from fede_partial_journal_store import PartialJournal
from fede_local_journal_store import JournalStore,canonical,encode
from fede_2026_partial_budget_review import prepare,decimal_text
from test_fede_2026_partial_budget_review import fixture,bind

def case(j,comp,session="NY_AM",side=1):
    q=fixture(session,side);p=q["position_inputs"];ctx=p["context_packet"]["context"];plan=p["plan"]
    day=ctx["day"]
    a=j.save(record=dict(day=day,session=session,as_of=ctx["as_of"],status="unresolved",reason=None,context={},trades=[],evidence_ref="fixture"),expected_revision=0)
    risk=prepare(**p)["pre_entry_review"]
    record=dict(day=day,session=session,trade_id=p["trade_id"],order_id=p["order_id"],parent_revision=1,parent_row_hash=a["row_hash"],as_of=p["as_of"],side=side,order=p["order"],events=p["events"],risk=dict(initial_stop=plan["initial_stop"],budget_usd=decimal_text(risk["risk_budget_usd_exact"]),estimated_exit_fee_per_contract=plan["exit_fee_per_contract"],estimated_exit_slippage_ticks=plan["exit_slippage_ticks"],known_at=plan["known_at"],evidence_ref=plan["evidence_ref"]),evidence_ref="fixture",notes=None)
    row=comp.save(record=record,expected_revision=0)
    return dict(trade_id=record["trade_id"],row_hash=row["row_hash"],review_inputs=q),record

class LifecycleTests(unittest.TestCase):
    def setUp(self):
        t=TemporaryDirectory();self.addCleanup(t.cleanup);self.p=Path(t.name)
        self.j=JournalStore(self.p/"j.db");self.addCleanup(self.j.close)
        self.c=PartialJournal(self.p/"p.db",self.p/"j.db");self.addCleanup(self.c.close)
    def test_roundtrip_and_no_mutation(self):
        packet,_=case(self.j,self.c)
        before=self.c.inventory();f=self.p/"packet.json";f.write_text(canonical(encode(packet)),encoding="utf-8")
        r=reconcile_saved(journal=self.c,packet=read_packet(f))
        self.assertTrue(r["review"]["ledger_execution_linked"])
        self.assertTrue(r["review"]["session_slot_consumed_from_supplied_entry"])
        self.assertFalse(r["review"]["slot_released_by_exit"])
        self.assertEqual(before,self.c.inventory());self.assertFalse(r["execution_authorized"])
    def test_stale_revision(self):
        q,r=case(self.j,self.c);r["notes"]="correction";self.c.save(record=r,expected_revision=1,revision_reason="notes")
        with self.assertRaisesRegex(ValueError,"stale"):reconcile_saved(journal=self.c,packet=q)
    def test_changed_fills_even_with_new_binding(self):
        q,_=case(self.j,self.c);r=q["review_inputs"];r["position_inputs"]["events"][0]["fill"]["commission_usd"]="2";bind(r)
        with self.assertRaisesRegex(ValueError,"inputs mismatch"):reconcile_saved(journal=self.c,packet=q)
    def test_changed_risk_even_with_new_binding(self):
        q,_=case(self.j,self.c);r=q["review_inputs"];r["position_inputs"]["plan"]["equity_usd"]="11000";bind(r)
        with self.assertRaisesRegex(ValueError,"risk inputs mismatch"):reconcile_saved(journal=self.c,packet=q)
    def test_unlinked_execution_still_consumed(self):
        q,_=case(self.j,self.c,"ASIA_PM",-1);r=q["review_inputs"];r["ledger_inputs"]["events"].pop();r["ledger_inputs"]["execution_reports"]=[];bind(r)
        x=reconcile_saved(journal=self.c,packet=q)["review"]
        self.assertFalse(x["ledger_execution_linked"]);self.assertTrue(x["session_slot_consumed_from_supplied_entry"])
    def test_wrong_row(self):
        q,_=case(self.j,self.c);q["row_hash"]="wrong"
        with self.assertRaisesRegex(ValueError,"stale"):reconcile_saved(journal=self.c,packet=q)

