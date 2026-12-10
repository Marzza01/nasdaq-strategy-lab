import json,sqlite3,tempfile,unittest
from pathlib import Path
from copy import deepcopy
from contextlib import closing
from datetime import datetime,timedelta,timezone
from fede_local_opportunity_store import OpportunityStore,ConflictError,build,PUBLIC,verified_payload
from fede_local_journal_store import JournalStore
from test_fede_day33_opportunity_review import fixture,ev,T

class OpportunityStoreTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup)
        self.path=Path(tmp.name)/"opportunities.sqlite3"
    def key(self,q):
        return dict(origin=q["origin"]["value"],opportunity_id=q["opportunity_id"])
    def test_reopen_revision_and_unknown_fields(self):
        q=fixture()
        with OpportunityStore(self.path) as db:
            self.assertIsNone(db.latest(**self.key(q)))
            a=db.save(record=q,expected_revision=0)
        with OpportunityStore(self.path) as db:
            self.assertEqual(db.latest(**self.key(q)),a)
            q["fields"]["correction_notes"]=ev("revised analysis")
            b=db.save(record=q,expected_revision=1,revision_reason="manual correction")
            self.assertEqual(b["previous_hash"],a["row_hash"])
            self.assertEqual(db.history(**self.key(q)),[a,b])
            self.assertIsNone(b["review"]["fields"]["after_chart_refs"]["15m"])
            self.assertEqual(b["review"]["fields"]["after_chart_refs"]["5m"],[])
            self.assertIsNone(b["review"]["pnl_usd"])
    def test_origin_isolation_and_identity(self):
        q=fixture()
        with OpportunityStore(self.path) as db:
            for origin in ("source_example","simulation","personal_report"):
                q["origin"]=ev(origin);a=db.save(record=q,expected_revision=0)
                self.assertEqual(db.list_records(origin=origin),[a])
            self.assertEqual(len(db.list_records(origin="simulation")),1)
            with self.assertRaises(ValueError):db.list_records(origin=None)
            q["session"]="other"
            with self.assertRaisesRegex(ConflictError,"reserved"):db.save(record=q,expected_revision=1,revision_reason="move")
            self.assertEqual(len(db.history(**self.key(q))),1)
    def test_event_offset_preserved_across_midnight(self):
        q=fixture();q["fields"]["reported_clock"]=ev("23:45")
        q["fields"]["event_at"]=ev(datetime(2025,3,10,23,45,tzinfo=timezone(timedelta(hours=-4))),T+timedelta(days=1))
        q["as_of"]=T+timedelta(days=1)
        with OpportunityStore(self.path) as db:
            a=db.save(record=q,expected_revision=0)
            self.assertEqual(a["input"]["fields"]["event_at"]["value"],"2025-03-10T23:45:00-04:00")
            self.assertEqual(a["review"]["fields"]["event_at"],"2025-03-11T03:45:00+00:00")
            self.assertEqual(db.latest(**self.key(q)),a)
    def test_idempotent_and_stale(self):
        q=fixture()
        with OpportunityStore(self.path) as a,OpportunityStore(self.path) as b:
            x=a.save(record=q,expected_revision=0)
            q["as_of"]=T.astimezone(timezone(timedelta(hours=2)))
            self.assertEqual(b.save(record=q,expected_revision=1),x)
            q["fields"]["grade"]=ev("B")
            with self.assertRaisesRegex(ValueError,"reason"):b.save(record=q,expected_revision=1)
            b.save(record=q,expected_revision=1,revision_reason="correct grade")
            with self.assertRaises(ConflictError):a.save(record=q,expected_revision=1,revision_reason="stale")
    def test_backward_and_invalid_rollback(self):
        q=fixture();q["as_of"]=T+timedelta(minutes=1)
        with OpportunityStore(self.path) as db:
            a=db.save(record=q,expected_revision=0)
            q["as_of"]=T
            with self.assertRaisesRegex(ValueError,"backward"):db.save(record=q,expected_revision=1,revision_reason="older")
            q["fields"]["reported_outcome"]=ev("win")
            with self.assertRaisesRegex(ValueError,"Unexecuted"):db.save(record=q,expected_revision=1,revision_reason="bad")
            self.assertEqual(db.history(**self.key(q)),[a])
    def test_wrong_db_refused_both_directions(self):
        with JournalStore(self.path):pass
        with self.assertRaisesRegex(ValueError,"identity/version"):OpportunityStore(self.path)
        with JournalStore(self.path) as db:self.assertEqual(db.list_records(),[])
        other=self.path.with_name("new.sqlite3")
        with OpportunityStore(other):pass
        with self.assertRaises(ValueError):JournalStore(other)
        with OpportunityStore(other) as db:self.assertEqual(db.list_records(origin="personal_report"),[])
    def test_unknown_db_and_version(self):
        with closing(sqlite3.connect(self.path)) as db:db.execute("CREATE TABLE unrelated(id TEXT)");db.commit()
        with self.assertRaisesRegex(ValueError,"Unknown"):OpportunityStore(self.path)
        other=self.path.with_name("version.sqlite3")
        with OpportunityStore(other) as db:db.conn.execute("PRAGMA user_version=2")
        with self.assertRaisesRegex(ValueError,"version"):OpportunityStore(other)
    def test_corruption_detected(self):
        q=fixture()
        with OpportunityStore(self.path) as db:
            db.save(record=q,expected_revision=0)
            db.conn.execute("UPDATE opportunity_revisions SET review='{}'")
            with self.assertRaisesRegex(ValueError,"integrity"):db.list_records(origin="simulation")
    def test_manifest(self):
        self.assertEqual(build(),json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertFalse(build()["actual_user_db_created"])
        self.assertTrue(build()["existing_journal_schema_unchanged"])
