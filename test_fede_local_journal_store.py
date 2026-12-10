import json
import sqlite3
from contextlib import closing
import tempfile
import unittest
from copy import deepcopy
from datetime import timedelta,timezone
from pathlib import Path
from fede_local_journal_store import JournalStore,ConflictError,build,PUBLIC,verified_payload
from test_fede_historical_journal_review import fixture

class JournalStoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/"journal.sqlite3"
    def key(self,q):return dict(day=q["day"],session=q["session"])
    def test_partial_then_closed_persists_history(self):
        full=fixture();partial=deepcopy(full);partial["trades"][0]["exit_fills"].pop()
        partial["as_of"]-=timedelta(minutes=1)
        with JournalStore(self.path) as db:
            a=db.save(record=partial,expected_revision=0)
            self.assertEqual(a["review"]["supplied_trade_reviews"][0]["remaining_contracts"],3)
            self.assertIsNone(a["review"]["supplied_trade_reviews"][0]["realized_net_R_on_supplied_initial_risk"])
        with JournalStore(self.path) as db:
            self.assertEqual(db.latest(**self.key(full)),a)
            b=db.save(record=full,expected_revision=1,revision_reason="additional supplied exits")
            self.assertEqual(b["previous_hash"],a["row_hash"])
            self.assertEqual(b["review"]["supplied_trade_reviews"][0]["realized_net_R_on_supplied_initial_risk"],.5)
            self.assertEqual(db.history(**self.key(full)),[a,b])
            self.assertEqual(db.list_records(),[b])
    def test_no_trade_distinct_from_absent_and_unresolved(self):
        q=fixture();q.update(trades=[],status="unresolved")
        with JournalStore(self.path) as db:
            self.assertIsNone(db.latest(**self.key(q)))
            a=db.save(record=q,expected_revision=0)
            q.update(status="no_trade_reported",reason="no clear setup")
            b=db.save(record=q,expected_revision=1,revision_reason="manual end of day review")
            self.assertEqual(a["review"]["reported_status"],"unresolved")
            self.assertEqual(b["review"]["reported_status"],"no_trade_reported")
            self.assertFalse(b["review"]["no_trade_independently_verified"])
            self.assertEqual(len(db.history(**self.key(q))),2)
    def test_idempotent_and_equivalent_utc(self):
        q=fixture()
        with JournalStore(self.path) as db:
            a=db.save(record=q,expected_revision=0)
            same=deepcopy(q);same["as_of"]=q["as_of"].astimezone(timezone(timedelta(hours=-6)))
            self.assertEqual(db.save(record=same,expected_revision=1),a)
            self.assertEqual(len(db.history(**self.key(q))),1)
            with self.assertRaises(ConflictError):db.save(record=q,expected_revision=0)
    def test_stale_editor_and_required_reason(self):
        q=fixture()
        with JournalStore(self.path) as a,JournalStore(self.path) as b:
            a.save(record=q,expected_revision=0)
            q["context"]["analysis_notes"]="first revision"
            with self.assertRaisesRegex(ValueError,"reason"):b.save(record=q,expected_revision=1)
            b.save(record=q,expected_revision=1,revision_reason="correct notes")
            q["context"]["analysis_notes"]="stale edit"
            with self.assertRaises(ConflictError):a.save(record=q,expected_revision=1,revision_reason="stale")
            self.assertEqual(a.latest(**self.key(q))["review"]["context"]["analysis_notes"],"first revision")
    def test_reserved_trade_identity_and_rollback(self):
        q=fixture()
        with JournalStore(self.path) as db:
            db.save(record=q,expected_revision=0)
            other=deepcopy(q);other["session"]="other"
            another=deepcopy(q["trades"][0]);another["trade_id"]="new_id"
            other["trades"].insert(0,another)
            with self.assertRaisesRegex(ConflictError,"reserved"):db.save(record=other,expected_revision=0)
            self.assertIsNone(db.latest(**self.key(other)))
            self.assertIsNone(db.conn.execute("SELECT * FROM trade_owners WHERE trade_id='new_id'").fetchone())
            revised=deepcopy(q);revised.update(trades=[],status="unresolved")
            db.save(record=revised,expected_revision=1,revision_reason="withdraw mistaken record")
            with self.assertRaises(ConflictError):db.save(record=other,expected_revision=0)
    def test_backward_cut_and_invalid_records(self):
        q=fixture()
        with JournalStore(self.path) as db:
            db.save(record=q,expected_revision=0)
            q["as_of"]-=timedelta(seconds=1)
            with self.assertRaisesRegex(ValueError,"backward"):db.save(record=q,expected_revision=1,revision_reason="old")
            q["trades"][0]["exit_fills"][1]["contracts"]=5
            with self.assertRaisesRegex(ValueError,"excess"):db.save(record=q,expected_revision=1,revision_reason="bad")
            self.assertEqual(len(db.history(**self.key(q))),1)
    def test_integrity_and_schema_version(self):
        q=fixture()
        with JournalStore(self.path) as db:
            db.save(record=q,expected_revision=0)
            db.conn.execute("UPDATE revisions SET review='{}'")
            with self.assertRaisesRegex(ValueError,"integrity"):db.latest(**self.key(q))
        with closing(sqlite3.connect(self.path)) as c:
            c.execute("PRAGMA user_version=2");c.commit()
        with self.assertRaisesRegex(ValueError,"version"):JournalStore(self.path)
    def test_unknown_db_not_overwritten(self):
        with closing(sqlite3.connect(self.path)) as c:
            c.execute("CREATE TABLE unrelated(id INTEGER)");c.commit()
        with self.assertRaisesRegex(ValueError,"unknown"):JournalStore(self.path)
        with closing(sqlite3.connect(self.path)) as c:self.assertIsNotNone(c.execute("SELECT name FROM sqlite_master WHERE name='unrelated'").fetchone())
    def test_serialization_validation_and_manifest(self):
        q=fixture();q["session"]=" NY_AM"
        with self.assertRaisesRegex(ValueError,"Canonical"):verified_payload(q)
        self.assertEqual(build(),json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertFalse(build()["execution_authorized"])
