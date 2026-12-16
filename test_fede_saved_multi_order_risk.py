"""Scoped adapter tests; actual accounting and exclusive file writes."""
import json
import unittest
from copy import deepcopy
from contextlib import nullcontext
from datetime import timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock
from fede_partial_journal_store import PartialJournal
from fede_partial_entry_review import review as account
from fede_saved_multi_order_risk import from_store, export, digest
from test_fede_mnq_multi_order_risk import order
from test_fede_partial_entry_review import fixture


class SavedMultiOrderTests(unittest.TestCase):
    def setUp(self):
        self.j = Mock(spec=PartialJournal)
        self.j.transaction.return_value = nullcontext()
        self.j.parent.return_value = dict(row_hash="parent", review=dict(reported_status="unresolved"))
        self.cut = fixture()["as_of"]
        self.rows = {}
        for q in (order("a", 1, 1, 3), order("b", -1, 3, 5)):
            tid = q["trade_id"]
            raw = json.loads(json.dumps(dict(q, day="2026-10-01", session="NY_AM", as_of=self.cut,
                                             parent_row_hash="parent"), default=lambda x:x.isoformat()))
            self.rows[tid] = dict(revision=1, row_hash=tid+"-row", input=raw,
                review=dict(fill_review=account(as_of=self.cut, **{k:q[k] for k in ("side", "order", "events", "risk")})))
        self.j._history.side_effect = lambda tid:[self.rows[tid]] if tid in self.rows else []
        self.args = dict(journal=self.j, account_scope="declared", scope_evidence_ref="fixture", as_of=self.cut,
                         selections=[dict(trade_id=k, row_hash=v["row_hash"]) for k,v in self.rows.items()])

    def test_reproduce_and_preserve_bounds(self):
        before = deepcopy(self.rows)
        r = from_store(**self.args)
        self.assertEqual(self.rows,before)
        self.assertEqual(r["risk_review"]["peak_gross_risk_lower_usd_exact"],"23/2")
        self.assertEqual(r["risk_review"]["peak_gross_risk_upper_usd_exact"],"23")
        self.assertTrue(r["selected_subset_only"])
        self.assertFalse(r["account_membership_authenticated"])
        self.assertIsNone(r["remaining_account_risk_budget_usd"])
        self.assertEqual(r["attachment_sha256"],digest({k:v for k,v in r.items() if k!="attachment_sha256"}))
        self.assertEqual(r,from_store(**dict(self.args,selections=list(reversed(self.args["selections"])))))
        self.j.save.assert_not_called()

    def test_selection_and_scope_guards(self):
        for selections in ([], self.args["selections"][:1], self.args["selections"][:1]*2,
                           [self.args["selections"][0],dict(trade_id="trade-b",row_hash="old")]):
            with self.assertRaises(ValueError):from_store(**dict(self.args,selections=selections))
        with self.assertRaisesRegex(ValueError,"cutoff"):
            from_store(**dict(self.args,as_of=self.cut+timedelta(seconds=1)))
        self.rows["trade-b"]["input"]["session"]="ASIA_PM"
        with self.assertRaisesRegex(ValueError,"session required"):from_store(**self.args)
        self.rows["trade-b"]["input"]["session"]="NY_AM"
        with self.assertRaises(ValueError):from_store(**dict(self.args,scope_evidence_ref=""))

    def test_accounting_and_parent_warnings(self):
        self.j.parent.return_value=dict(row_hash="new",review=dict(reported_status="no_trade_reported"))
        r=from_store(**self.args)
        for row in r["revisions"]:
            self.assertEqual(row["parent_warnings"],["parent_has_newer_revision","latest_parent_reports_no_trade"])
        saved=self.rows["trade-a"]["review"]["fill_review"]
        original=saved["payload_sha256"];saved["payload_sha256"]="bad"
        with self.assertRaisesRegex(ValueError,"identity mismatch"):from_store(**self.args)
        saved["payload_sha256"]=original
        self.rows["trade-a"]["input"]["events"][0]["fill"]["commission_usd"]="2"
        with self.assertRaisesRegex(ValueError,"reproduction mismatch"):from_store(**self.args)

    def test_exclusive_export(self):
        with TemporaryDirectory() as tmp:
            p=Path(tmp)/"risk.json";r=export(**self.args,destination=p)
            self.assertEqual(json.loads(p.read_bytes()),r);before=p.read_bytes()
            with self.assertRaises(FileExistsError):export(**self.args,destination=p)
            self.assertEqual(p.read_bytes(),before)
            self.rows.clear();absent=p.with_suffix(".new")
            with self.assertRaises(ValueError):export(**self.args,destination=absent)
            self.assertFalse(absent.exists())


if __name__=="__main__":unittest.main()
