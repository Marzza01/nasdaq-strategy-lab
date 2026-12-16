import unittest,tempfile
from pathlib import Path
from copy import deepcopy
from datetime import timedelta
from fede_local_journal_store import JournalStore,ConflictError
from fede_partial_journal_store import PartialJournal
from test_fede_partial_entry_review import fixture,event
from test_fede_historical_journal_review import fixture as v1fixture

class PartialJournalTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        p=Path(self.tmp.name);self.v1=p/"old.db";self.p=p/"new.db"
        q=fixture()
        from fede_2026_source_schedule import NY
        day=q["as_of"].astimezone(NY).date()
        self.parent=dict(day=day,session="NY_AM",as_of=q["as_of"],status="unresolved",reason=None,context={},trades=[],evidence_ref="fixture")
        with JournalStore(self.v1) as j:self.anchor=j.save(record=self.parent,expected_revision=0)
        self.q=dict(**q,day=day,session="NY_AM",trade_id="partial-1",order_id="order-1",parent_revision=1,parent_row_hash=self.anchor["row_hash"],evidence_ref="fixture",notes=None)
    def test_revision_roundtrip_and_v1_unchanged(self):
        before=self.v1.read_bytes()
        with PartialJournal(self.p,self.v1) as s:
            a=s.save(record=self.q,expected_revision=0)
            self.assertEqual(s.save(record=self.q,expected_revision=1),a)
            self.q["events"].append(event(5,"exit",104,1))
            self.q["as_of"]+=timedelta(seconds=1)
            b=s.save(record=self.q,expected_revision=1,revision_reason="additional fill")
            self.assertEqual(b["previous_hash"],a["row_hash"])
            self.assertEqual(b["review"]["fill_review"]["payload"]["remaining_contracts"],0)
        with PartialJournal(self.p,self.v1) as s:
            self.assertEqual(s.history("partial-1"),[a,b]);r=s.inventory()
            self.assertEqual(r["v1_latest"],[self.anchor]);self.assertEqual(r["partial_latest"],[b]);self.assertFalse(r["combined_pnl_computed"])
        self.assertEqual(before,self.v1.read_bytes())
    def test_saved_break_even_export_and_reopen(self):
        import json
        from fede_saved_fifo_break_even import from_store,export
        v1_before=self.v1.read_bytes()
        dest=self.p.with_name("break-even.json")
        with PartialJournal(self.p,self.v1) as s:
            a=s.save(record=self.q,expected_revision=0)
            before=s.inventory()
            args=dict(journal=s,trade_id="partial-1",row_hash=a["row_hash"])
            r=export(**args,destination=dest)
            self.assertEqual(json.loads(dest.read_bytes()),r)
            self.assertEqual(r["comparison"]["weighted_entry_ticks_exact"],"404")
            self.assertEqual(r["fill_accounting_sha256"],a["review"]["fill_review"]["payload_sha256"])
            self.assertIsNone(r["current_broker_stop_ticks"])
            self.assertFalse(r["execution_authorized"])
            with self.assertRaises(FileExistsError):export(**args,destination=dest)
            self.assertEqual(s.inventory(),before)
        with PartialJournal(self.p,self.v1) as s:
            self.assertEqual(from_store(journal=s,trade_id="partial-1",row_hash=a["row_hash"]),r)
            self.q["events"].append(event(5,"exit",104,1))
            b=s.save(record=self.q,expected_revision=1,revision_reason="additional fill")
            with self.assertRaisesRegex(ValueError,"stale"):
                from_store(journal=s,trade_id="partial-1",row_hash=a["row_hash"])
            flat=from_store(journal=s,trade_id="partial-1",row_hash=b["row_hash"])
            self.assertIsNone(flat["comparison"]["residual"])
            self.assertFalse(flat["slot_released_by_exit"])
        self.assertEqual(self.v1.read_bytes(),v1_before)

    def test_saved_multi_order_risk_export_and_reopen(self):
        import json
        from fede_saved_multi_order_risk import from_store,export
        from test_fede_mnq_multi_order_risk import order
        v1_before=self.v1.read_bytes()
        dest=self.p.with_name("multi-risk.json")
        rows=[]
        with PartialJournal(self.p,self.v1) as s:
            for q in (order("a",1,1,3),order("b",-1,3,5)):
                record=dict(self.q,**q)
                rows.append(s.save(record=record,expected_revision=0))
            before=s.inventory()
            selection=[dict(trade_id=r["input"]["trade_id"],row_hash=r["row_hash"]) for r in rows]
            args=dict(account_scope="declared",scope_evidence_ref="fixture",as_of=self.q["as_of"],selections=selection)
            report=export(journal=s,**args,destination=dest)
            self.assertEqual(json.loads(dest.read_bytes()),report)
            self.assertEqual(report["risk_review"]["peak_gross_risk_lower_usd_exact"],"23/2")
            self.assertEqual(report["risk_review"]["peak_gross_risk_upper_usd_exact"],"23")
            self.assertFalse(report["account_membership_authenticated"])
            with self.assertRaises(FileExistsError):export(journal=s,**args,destination=dest)
            self.assertEqual(s.inventory(),before)
        with PartialJournal(self.p,self.v1) as s:
            self.assertEqual(from_store(journal=s,**args),report)
            record=dict(self.q,**order("b",-1,3,5),notes="correction")
            s.save(record=record,expected_revision=1,revision_reason="notes")
            with self.assertRaisesRegex(ValueError,"stale"):from_store(journal=s,**args)
        self.assertEqual(self.v1.read_bytes(),v1_before)

    def test_conflicts_and_atomicity(self):
        with PartialJournal(self.p,self.v1) as s:
            s.save(record=self.q,expected_revision=0)
            with self.assertRaises(ConflictError):s.save(record=self.q,expected_revision=0)
            other=deepcopy(self.q);other["trade_id"]="other"
            with self.assertRaisesRegex(ConflictError,"Order ID"):s.save(record=other,expected_revision=0)
            other["order_id"]="other";other["parent_row_hash"]="bad"
            with self.assertRaisesRegex(ConflictError,"Pinned"):s.save(record=other,expected_revision=0)
            self.assertEqual(s.history("other"),[])
    def test_v1_later_conflict_detected(self):
        with PartialJournal(self.p,self.v1) as s:s.save(record=self.q,expected_revision=0)
        q=v1fixture();q["trades"][0]["trade_id"]="partial-1"
        with JournalStore(self.v1) as j:j.save(record=q,expected_revision=0)
        with PartialJournal(self.p,self.v1) as s:
            with self.assertRaisesRegex(ConflictError,"reserved in v1"):s.inventory()
    def test_newer_parent_and_no_trade_warning(self):
        with PartialJournal(self.p,self.v1) as s:s.save(record=self.q,expected_revision=0)
        self.parent.update(status="no_trade_reported",reason="manual assessment")
        with JournalStore(self.v1) as j:r=j.save(record=self.parent,expected_revision=1,revision_reason="review")
        with PartialJournal(self.p,self.v1) as s:
            self.assertEqual(len(s.inventory()["warnings"]),2)
            self.q.update(parent_revision=2,parent_row_hash=r["row_hash"])
            with self.assertRaisesRegex(ConflictError,"no trade"):s.save(record=self.q,expected_revision=1,revision_reason="update")
    def test_integrity_and_missing_entry(self):
        with PartialJournal(self.p,self.v1) as s:
            q=deepcopy(self.q);q["events"]=[]
            with self.assertRaises(ValueError):s.save(record=q,expected_revision=0)
            s.save(record=self.q,expected_revision=0)
            s.db.execute("UPDATE partial_revisions SET review='{}'")
            with self.assertRaisesRegex(ValueError,"integrity"):s.history("partial-1")
