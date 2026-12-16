"""Scoped routing tests; journal is simulated, FIFO and file writes are real."""
import json
import unittest
from copy import deepcopy
from contextlib import nullcontext
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock
from fede_partial_journal_store import PartialJournal
from fede_partial_entry_review import review as account
from fede_saved_fifo_break_even import from_store, export, digest
from fede_local_journal_store import canonical
from test_fede_partial_entry_review import fixture, event


class SavedBreakEvenTests(unittest.TestCase):
    def setUp(self):
        self.j = Mock(spec=PartialJournal)
        self.j.transaction.return_value = nullcontext()
        self.j.parent.return_value = dict(row_hash="parent", review=dict(reported_status="unresolved"))
        self.q = fixture()
        self.prepare()

    def prepare(self):
        raw = json.loads(json.dumps(dict(self.q, trade_id="trade", order_id="order", parent_row_hash="parent", day="2026-10-01"), default=lambda x:x.isoformat()))
        self.row = dict(revision=1, row_hash="row", input=raw, review=dict(fill_review=account(**self.q)))
        self.j._history.return_value = [self.row]

    def call(self):
        return from_store(journal=self.j, trade_id="trade", row_hash="row")

    def test_reproduction_and_no_mutation(self):
        before = deepcopy(self.row)
        r = self.call()
        self.assertEqual(self.row,before)
        self.assertEqual(r["fill_accounting_sha256"],before["review"]["fill_review"]["payload_sha256"])
        self.assertEqual(r["comparison"]["weighted_entry_ticks_exact"],"404")
        self.assertEqual(r["comparison"]["reported_stop_ticks"],380)
        self.assertEqual(r["projection_stop_basis"],"declared_initial_stop_scenario")
        self.assertIsNone(r["current_broker_stop_ticks"])
        self.assertFalse(r["ledger_mutated"]);self.assertFalse(r["realized_profit_releases_budget"])
        self.assertEqual(r["attachment_sha256"],digest({k:v for k,v in r.items() if k!="attachment_sha256"}))
        self.j.save.assert_not_called()

    def test_flat_and_parent_warnings(self):
        self.q["events"].append(event(5,"exit",104,1));self.prepare()
        self.j.parent.return_value=dict(row_hash="newer",review=dict(reported_status="no_trade_reported"))
        r=self.call();self.assertIsNone(r["comparison"]["whole_trade"])
        self.assertEqual(r["projection_stop_basis"],"flat_no_stop")
        self.assertEqual(r["parent_warnings"],["parent_has_newer_revision","latest_parent_reports_no_trade"])
        self.assertFalse(r["slot_released_by_exit"])

    def test_reject_stale_and_accounting_mismatch(self):
        with self.assertRaisesRegex(ValueError,"stale"):
            from_store(journal=self.j,trade_id="trade",row_hash="old")
        self.row["review"]["fill_review"]["payload_sha256"]="bad"
        with self.assertRaisesRegex(ValueError,"identity mismatch"):self.call()
        self.prepare();self.row["input"]["events"][0]["fill"]["commission_usd"]="2"
        with self.assertRaisesRegex(ValueError,"reproduction mismatch"):self.call()
        with self.assertRaisesRegex(ValueError,"journal required"):
            from_store(journal=object(),trade_id="trade",row_hash="row")

    def test_exclusive_export(self):
        with TemporaryDirectory() as tmp:
            path=Path(tmp)/"be.json"
            args=dict(journal=self.j,trade_id="trade",row_hash="row")
            r=export(**args,destination=path)
            self.assertEqual(path.read_text(),canonical(r));before=path.read_bytes()
            with self.assertRaises(FileExistsError):export(**args,destination=path)
            self.assertEqual(path.read_bytes(),before)
            self.j._history.return_value=[]
            absent=path.with_suffix(".new")
            with self.assertRaises(ValueError):export(**args,destination=absent)
            self.assertFalse(absent.exists())


if __name__=="__main__":unittest.main()
