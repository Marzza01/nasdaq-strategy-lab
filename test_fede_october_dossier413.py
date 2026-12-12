import unittest,sqlite3,json
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from copy import deepcopy
from fede_october_dossier413 import OctoberStore,backup,restore,verify_archive,ConflictError,canonical
from test_fede_october_bound_management412 import packet,stamp

class DossierTests(unittest.TestCase):
    def setUp(self):
        self.tmp=TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.p=Path(self.tmp.name);self.db=self.p/"oct.db"
    def first(self,s):
        return s.save(dict(dossier_id="oct-1",expected_head=None,request=packet()))
    def test_extend_restore(self):
        with OctoberStore(self.db,create=True) as s:
            a=self.first(s);q=deepcopy(a["request"])
            q["tape"]["bars"].append(dict(timestamp=stamp(240),open_ticks=124,high_ticks=127,low_ticks=120,close_ticks=125))
            q["tape"]["cut"]=q["management"]["cut"]=stamp(255)
            b=s.save(dict(dossier_id="oct-1",expected_head=a["row_hash"],request=q))
            self.assertEqual(b["revision"],2);self.assertEqual(s.history(),[a,b])
            with self.assertRaises(ConflictError):s.save(dict(dossier_id="oct-1",expected_head=a["row_hash"],request=q))
            self.assertEqual(s.export(b["row_hash"],self.p/"row.json"),b)
        archive=self.p/"backup.json";r=backup(self.db,archive)
        self.assertEqual(verify_archive(archive),r)
        dest=self.p/"restored.db";self.assertEqual(restore(archive,dest),r)
        with OctoberStore(dest) as s:self.assertEqual(s.history(),[a,b])
        with self.assertRaises(FileExistsError):restore(archive,dest)
        with self.assertRaises(FileExistsError):backup(self.db,archive)
    def test_tamper(self):
        with OctoberStore(self.db,create=True) as s:self.first(s)
        with closing(sqlite3.connect(self.db)) as c:
            c.execute("UPDATE dossiers SET result='{}'");c.commit()
        with OctoberStore(self.db) as s:
            with self.assertRaisesRegex(ValueError,"hash mismatch"):s.history()
    def test_foreign_and_missing(self):
        with self.assertRaises(FileNotFoundError):OctoberStore(self.db)
        self.assertFalse(self.db.exists())
        with closing(sqlite3.connect(self.db)) as c:
            c.execute("CREATE TABLE other(x)");c.commit()
        with self.assertRaises(ValueError):OctoberStore(self.db,create=True)
    def test_changed_plan_and_archive(self):
        with OctoberStore(self.db,create=True) as s:
            a=self.first(s);q=deepcopy(a["request"]);q["management"]["plan"]["trade_budget_usd"]=999
            with self.assertRaisesRegex(ValueError,"identity or plan"):s.save(dict(dossier_id="oct-1",expected_head=a["row_hash"],request=q))
        dest=self.p/"backup.json";r=backup(self.db,dest);r["rows"][0]["dossier_id"]="foreign"
        dest.write_text(canonical(r),encoding="utf-8")
        with self.assertRaises(ValueError):restore(dest,self.p/"bad.db")
        self.assertFalse((self.p/"bad.db").exists())

    def test_backdated_new_event_rejected(self):
        with OctoberStore(self.db,create=True) as s:
            a=self.first(s);q=deepcopy(a["request"])
            q["tape"]["bars"].append(dict(timestamp=stamp(240),open_ticks=124,high_ticks=127,low_ticks=120,close_ticks=125))
            q["tape"]["cut"]=q["management"]["cut"]=stamp(255)
            q["management"]["events"].append(dict(id="late",kind="exit",at=stamp(200),known_at=stamp(245),evidence_ref="fixture",price_ticks=118,contracts=1,fee_usd=1))
            with self.assertRaisesRegex(ValueError,"prior cutoff"):s.save(dict(dossier_id="oct-1",expected_head=a["row_hash"],request=q))
            self.assertEqual(s.history(),[a])
