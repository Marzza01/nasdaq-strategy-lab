import json,tempfile,unittest,zipfile
from pathlib import Path
from fede_local_journal_bundle import backup,verify,restore,build,PUBLIC
from fede_local_chart_assets import ChartAssets
from fede_local_journal_store import JournalStore
from fede_local_opportunity_store import OpportunityStore
from test_fede_local_chart_assets import png
from test_fede_historical_journal_review import fixture as journal
from test_fede_day33_opportunity_review import fixture as opp,ev

class BundleTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name);self.assets=ChartAssets(self.root/"assets")
    def create(self,kind,ref_override=None):
        p=self.root/"original.sqlite3"
        scope="supplied_journal" if kind=="journal" else "simulation"
        a=self.assets.add_bytes(scope=scope,data=png())
        b=self.assets.add_bytes(scope=scope,data=png(3,3))
        orphan=self.assets.add_bytes(scope=scope,data=png(4,4))
        first=a if ref_override is None else ref_override
        if kind=="journal":
            q=journal();q["context"]["before_chart_refs"]=[first,"external-reference"]
            with JournalStore(p) as db:
                one=db.save(record=q,expected_revision=0)
                q["context"]["before_chart_refs"]=[b]
                two=db.save(record=q,expected_revision=1,revision_reason="updated")
        else:
            q=opp();q["fields"]["after_chart_refs"]=ev({"5m":[first,"external-reference"]})
            with OpportunityStore(p) as db:
                one=db.save(record=q,expected_revision=0)
                q["fields"]["after_chart_refs"]=ev({"5m":[b]})
                q["fields"]["ideal_chart_refs"]=ev([b])
                two=db.save(record=q,expected_revision=1,revision_reason="updated")
        return p,q,scope,a,b,orphan,[one,two]
    def pack(self,kind,p):
        z=self.root/"bundle.zip"
        m=backup(kind=kind,source=p,assets=self.assets.root,destination=z)
        return z,m
    def roundtrip(self,kind):
        p,q,scope,a,b,orphan,h=self.create(kind);z,m=self.pack(kind,p)
        self.assertEqual(len(m["assets"]),2);self.assertEqual(m["external_reference_count"],1 if kind=="journal" else 2)
        self.assertFalse(m["unreferenced_assets_included"])
        self.assertEqual(verify(kind=kind,archive=z),m)
        dest=self.root/"restore";self.assertEqual(restore(kind=kind,archive=z,destination=dest),m)
        store=ChartAssets(dest/"assets")
        for r in (a,b):self.assertEqual(store.read(scope=scope,reference=r),self.assets.read(scope=scope,reference=r))
        with self.assertRaises(ValueError):store.read(scope=scope,reference=orphan)
        if kind=="journal":
            with JournalStore(dest/"database.sqlite3") as db:self.assertEqual(db.history(day=q["day"],session=q["session"]),h)
        else:
            with OpportunityStore(dest/"database.sqlite3") as db:self.assertEqual(db.history(origin=scope,opportunity_id=q["opportunity_id"]),h)
        with self.assertRaises(FileExistsError):restore(kind=kind,archive=z,destination=dest)
    def test_daily_roundtrip(self):self.roundtrip("journal")
    def test_opportunity_roundtrip(self):self.roundtrip("opportunities")
    def test_missing_local_ref_fails(self):
        p,_,_,_,_,_,_=self.create("journal","local-chart:supplied_journal:"+"a"*64)
        with self.assertRaises(ValueError):self.pack("journal",p)
        self.assertFalse((self.root/"bundle.zip").exists())
    def test_wrong_scope_fails(self):
        p,_,_,_,_,_,_=self.create("opportunities","local-chart:personal_report:"+"a"*64)
        with self.assertRaisesRegex(ValueError,"Cross-scope"):self.pack("opportunities",p)
    def test_malformed_fails(self):
        p,_,_,_,_,_,_=self.create("journal","local-chart:bad")
        with self.assertRaisesRegex(ValueError,"Malformed"):self.pack("journal",p)
    def test_extra_archive_member_refused(self):
        p,*_=self.create("journal");z,_=self.pack("journal",p)
        with zipfile.ZipFile(z,"a") as f:f.writestr("../outside.png",png())
        dest=self.root/"restore"
        with self.assertRaisesRegex(ValueError,"match"):restore(kind="journal",archive=z,destination=dest)
        self.assertFalse(dest.exists())
    def test_corrupt_asset_refused(self):
        p,*_=self.create("journal");z,m=self.pack("journal",p)
        bad=self.root/"bad.zip"
        with zipfile.ZipFile(z) as a,zipfile.ZipFile(bad,"w") as b:
            for name in a.namelist():b.writestr(name,png(7,7) if name==m["assets"][0]["member"] else a.read(name))
        with self.assertRaisesRegex(ValueError,"Asset hash"):verify(kind="journal",archive=bad)
    def test_no_overwrite_and_kind(self):
        p,*_=self.create("opportunities");z,m=self.pack("opportunities",p)
        before=z.read_bytes()
        with self.assertRaises(FileExistsError):self.pack("opportunities",p)
        self.assertEqual(z.read_bytes(),before)
        with self.assertRaisesRegex(ValueError,"kind"):verify(kind="journal",archive=z)
    def test_empty_assets(self):
        p=self.root/"empty.sqlite3"
        with JournalStore(p):pass
        z,m=self.pack("journal",p);self.assertEqual(m["assets"],[])
        dest=self.root/"empty-restored";restore(kind="journal",archive=z,destination=dest)
        self.assertTrue((dest/"assets").is_dir())
    def test_all_origins_stay_separate(self):
        p=self.root/"all.sqlite3";q=opp();expected={}
        with OpportunityStore(p) as db:
            for scope in ("source_example","simulation","personal_report"):
                ref=self.assets.add_bytes(scope=scope,data=png())
                q["origin"]=ev(scope);q["fields"]["after_chart_refs"]=ev({"1d":[ref]})
                q["fields"]["ideal_chart_refs"]=None
                expected[scope]=db.save(record=q,expected_revision=0)
        z,m=self.pack("opportunities",p)
        self.assertEqual(len(m["assets"]),3)
        self.assertEqual(len(set(a["sha256"] for a in m["assets"])),1)
        dest=self.root/"restored";restore(kind="opportunities",archive=z,destination=dest)
        with OpportunityStore(dest/"database.sqlite3") as db:
            for scope,row in expected.items():
                self.assertEqual(db.list_records(origin=scope),[row])
                ref=row["review"]["fields"]["after_chart_refs"]["1d"][0]
                self.assertEqual(ChartAssets(dest/"assets").read(scope=scope,reference=ref),png())
    def test_manifest(self):
        self.assertEqual(build(),json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertFalse(build()["actual_user_data_accessed"])
