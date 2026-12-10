import json,sqlite3,tempfile,unittest,zipfile
from pathlib import Path
from contextlib import closing
from copy import deepcopy
from fede_local_journal_backup import backup,restore,verify,export_json,build,PUBLIC
from fede_local_journal_store import JournalStore
from fede_local_opportunity_store import OpportunityStore
from test_fede_historical_journal_review import fixture as journal_fixture
from test_fede_day33_opportunity_review import fixture as opp_fixture,ev

class BackupTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup);self.root=Path(tmp.name)
    def journal(self):
        p=self.root/"journal.sqlite3";q=journal_fixture()
        with JournalStore(p) as db:
            a=db.save(record=q,expected_revision=0)
            q["context"]["analysis_notes"]="revision"
            b=db.save(record=q,expected_revision=1,revision_reason="test")
        return p,q,[a,b]
    def opportunities(self):
        p=self.root/"opps.sqlite3";q=opp_fixture()
        with OpportunityStore(p) as db:
            for o in ("source_example","simulation","personal_report"):
                q["origin"]=ev(o);db.save(record=q,expected_revision=0)
            q["fields"]["grade"]=ev("B");db.save(record=q,expected_revision=1,revision_reason="test")
        return p
    def test_journal_backup_restore_exact_history(self):
        p,q,history=self.journal();z=self.root/"b.zip";out=self.root/"restored.sqlite3"
        m=backup(kind="journal",source=p,destination=z)
        self.assertEqual(m["counts"],{"supplied_journal":{"records":1,"revisions":2}})
        self.assertEqual(verify(kind="journal",archive=z),m)
        self.assertEqual(restore(kind="journal",archive=z,destination=out),m)
        with JournalStore(out) as db:self.assertEqual(db.history(day=q["day"],session=q["session"]),history)
        with JournalStore(p) as db:self.assertEqual(db.history(day=q["day"],session=q["session"]),history)
    def test_opportunity_all_origins_backup_and_scoped_export(self):
        p=self.opportunities();z=self.root/"o.zip";out=self.root/"restored.sqlite3"
        m=backup(kind="opportunities",source=p,destination=z)
        self.assertTrue(m["all_origins_included"]);self.assertEqual(m["counts"]["personal_report"]["revisions"],2)
        restore(kind="opportunities",archive=z,destination=out)
        with OpportunityStore(p) as a,OpportunityStore(out) as b:
            for o in ("source_example","simulation","personal_report"):self.assertEqual(a.list_records(origin=o),b.list_records(origin=o))
        e=self.root/"export.json";meta=export_json(kind="opportunities",source=p,destination=e,origin="simulation")
        r=json.loads(e.read_text(encoding="utf-8"));self.assertEqual(meta["revision_count"],1)
        self.assertTrue(all(x["review"]["origin"]=="simulation" for h in r["histories"] for x in h))
        self.assertNotIn("personal_report",e.read_text(encoding="utf-8"))
        with self.assertRaisesRegex(ValueError,"origin"):export_json(kind="opportunities",source=p,destination=self.root/"bad.json")
    def test_journal_export_and_no_origin_claim(self):
        p,_,h=self.journal();e=self.root/"j.json"
        export_json(kind="journal",source=p,destination=e)
        r=json.loads(e.read_text(encoding="utf-8"));self.assertEqual(r["histories"],[h])
        self.assertEqual(r["scope"],"supplied_journal")
        with self.assertRaisesRegex(ValueError,"origin"):export_json(kind="journal",source=p,destination=self.root/"bad.json",origin="personal_report")
    def test_exclusive_paths_and_wrong_kind(self):
        p,_,_=self.journal();z=self.root/"b.zip";backup(kind="journal",source=p,destination=z)
        original=z.read_bytes();db=p.read_bytes()
        with self.assertRaises(FileExistsError):backup(kind="journal",source=p,destination=z)
        with self.assertRaises(FileExistsError):restore(kind="journal",archive=z,destination=p)
        with self.assertRaises(FileExistsError):export_json(kind="journal",source=p,destination=z)
        with self.assertRaisesRegex(ValueError,"kind"):verify(kind="opportunities",archive=z)
        self.assertEqual(z.read_bytes(),original);self.assertEqual(p.read_bytes(),db)
    def test_missing_unknown_and_wrong_database(self):
        p=self.root/"missing.sqlite3";z=self.root/"bad.zip"
        with self.assertRaises(FileNotFoundError):backup(kind="journal",source=p,destination=z)
        self.assertFalse(p.exists())
        with closing(sqlite3.connect(p)) as c:c.execute("CREATE TABLE unrelated(id TEXT)")
        with self.assertRaisesRegex(ValueError,"identity"):backup(kind="journal",source=p,destination=z)
        with self.assertRaisesRegex(ValueError,"identity"):backup(kind="journal",source=self.opportunities(),destination=z)
        self.assertFalse(z.exists())
    def test_tampered_archive_and_unexpected_members(self):
        p,_,_=self.journal();z=self.root/"good.zip";backup(kind="journal",source=p,destination=z)
        with zipfile.ZipFile(z) as a:m=a.read("manifest.json");b=a.read("database.sqlite3")
        bad=self.root/"bad.zip";out=self.root/"not_restored.sqlite3"
        with zipfile.ZipFile(bad,"w") as a:a.writestr("manifest.json",m);a.writestr("database.sqlite3",b+b"x")
        with self.assertRaisesRegex(ValueError,"hash"):restore(kind="journal",archive=bad,destination=out)
        self.assertFalse(out.exists())
        with zipfile.ZipFile(bad,"a") as a:a.writestr("../escape","x")
        with self.assertRaisesRegex(ValueError,"members"):verify(kind="journal",archive=bad)
    def test_invalid_revision_rejected(self):
        p,_,_=self.journal()
        with closing(sqlite3.connect(p)) as c:c.execute("UPDATE revisions SET review='{}'");c.commit()
        with self.assertRaisesRegex(ValueError,"integrity"):backup(kind="journal",source=p,destination=self.root/"bad.zip")
    def test_live_wal_snapshot(self):
        p=self.root/"wal.sqlite3";q=journal_fixture()
        with JournalStore(p) as db:
            self.assertEqual(db.conn.execute("PRAGMA journal_mode=WAL").fetchone()[0],"wal")
            a=db.save(record=q,expected_revision=0)
            z=self.root/"wal.zip";backup(kind="journal",source=p,destination=z)
            out=self.root/"new.sqlite3";restore(kind="journal",archive=z,destination=out)
            with JournalStore(out) as restored:self.assertEqual(restored.latest(day=q["day"],session=q["session"]),a)
    def test_restore_refuses_existing_sidecars(self):
        p,_,_=self.journal();z=self.root/"backup.zip"
        backup(kind="journal",source=p,destination=z)
        out=self.root/"restored.sqlite3"
        for suffix in ("-wal","-shm","-journal"):
            sidecar=out.with_name(out.name+suffix);sidecar.write_bytes(b"old")
            with self.assertRaisesRegex(FileExistsError,"sidecar"):
                restore(kind="journal",archive=z,destination=out)
            self.assertFalse(out.exists())
            self.assertEqual(sidecar.read_bytes(),b"old")
            sidecar.unlink()
    def test_manifest(self):
        self.assertEqual(build(),json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertFalse(build()["actual_user_records_accessed"])
