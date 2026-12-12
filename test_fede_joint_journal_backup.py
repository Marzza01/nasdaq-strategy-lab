import unittest,tempfile,zipfile
from pathlib import Path
from datetime import timedelta
from fede_joint_journal_backup import backup,verify,restore,inspect
from fede_local_journal_store import JournalStore,canonical
from fede_partial_journal_store import PartialJournal
from fede_integrated_journal_ui import read_record
from test_fede_partial_entry_review import fixture,event
from fede_2026_source_schedule import NY
class JointTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.p=Path(self.tmp.name);self.old=self.p/"old.db";self.partial=self.p/"partial.db";self.assets=self.p/"assets";self.assets.mkdir()
        from fede_local_chart_assets import ChartAssets
        from test_fede_local_chart_assets import png
        self.chart=ChartAssets(self.assets).add_bytes(scope="supplied_journal",data=png())
        q=fixture();day=q["as_of"].astimezone(NY).date()
        with JournalStore(self.old) as j:
            a=j.save(record=dict(day=day,session="NY_AM",as_of=q["as_of"],status="unresolved",reason=None,context={"before_chart_refs":[self.chart]},trades=[],evidence_ref="fixture"),expected_revision=0)
        self.record=dict(**q,day=day,session="NY_AM",trade_id="partial-1",order_id="order-1",parent_revision=1,parent_row_hash=a["row_hash"],evidence_ref="fixture",notes=None)
        with PartialJournal(self.partial,self.old) as j:
            j.save(record=self.record,expected_revision=0)
            self.record["events"].append(event(5,"exit",104,1));self.record["as_of"]+=timedelta(seconds=1)
            j.save(record=self.record,expected_revision=1,revision_reason="fill")
        self.archive=self.p/"joint.zip"
    def make(self):
        return backup(legacy=self.old,companion=self.partial,assets=self.assets,destination=self.archive)
    def test_roundtrip_and_no_overwrite(self):
        before=inspect(self.old,self.partial);m=self.make()
        self.assertEqual(m,verify(archive=self.archive))
        self.assertEqual(m["counts"]["partial"],{"records":1,"revisions":2})
        d=self.p/"restore";self.assertEqual(m,restore(archive=self.archive,destination=d))
        self.assertEqual(before,inspect(d/"journal.sqlite3",d/"partial.sqlite3"))
        from fede_local_chart_assets import ChartAssets
        self.assertEqual(m["chart_asset_count"],1)
        self.assertEqual(ChartAssets(d/"assets").read(scope="supplied_journal",reference=self.chart),ChartAssets(self.assets).read(scope="supplied_journal",reference=self.chart))
        self.assertEqual(before,inspect(self.old,self.partial))
        with self.assertRaises(FileExistsError):self.make()
        with self.assertRaises(FileExistsError):restore(archive=self.archive,destination=d)
    def test_corrupt_member_rejected(self):
        self.make();bad=self.p/"bad.zip"
        with zipfile.ZipFile(self.archive) as src,zipfile.ZipFile(bad,"w") as dst:
            for name in src.namelist():
                b=src.read(name);dst.writestr(name,b+b"x" if name=="partial.sqlite3" else b)
        with self.assertRaises(ValueError):restore(archive=bad,destination=self.p/"never")
        self.assertFalse((self.p/"never").exists())
    def test_orphan_order_rejected(self):
        with PartialJournal(self.partial,self.old) as j:j.db.execute("INSERT INTO partial_orders VALUES('orphan','orphan')")
        with self.assertRaisesRegex(ValueError,"Orphan"):self.make()
        self.assertFalse(self.archive.exists())
    def test_import(self):
        from fede_local_journal_store import encode
        p=self.p/"record.json";p.write_text(canonical(encode(self.record)),encoding="utf-8")
        self.assertEqual(encode(read_record(p)),encode(self.record))
