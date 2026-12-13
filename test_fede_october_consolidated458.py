import unittest,json
from tempfile import TemporaryDirectory
from pathlib import Path
from copy import deepcopy
from fede_october_consolidated458 import *
from fede_october_dossier413 import OctoberStore
from test_fede_october_bound_management412 import stamp
class ConsolidatedTests(unittest.TestCase):
    def test_join(self):
        r=review(fixture(True))
        self.assertEqual(r["freshness"]["crossing_diagnostics"],1)
        self.assertFalse(r["execution_authorized"])
    def test_storage(self):
        with TemporaryDirectory() as d:
            p=Path(d);db=p/"a.db";q=fixture(True)
            with ConsolidatedStore(db,create=True) as s:
                a=s.save(dict(dossier_id="test",expected_head=None,request=q))
                q=deepcopy(q);q["tape"]["bars"].append(dict(timestamp=stamp(240),open_ticks=124,high_ticks=127,low_ticks=120,close_ticks=125))
                q["tape"]["cut"]=q["management"]["cut"]=stamp(255)
                b=s.save(dict(dossier_id="test",expected_head=a["row_hash"],request=q))
                self.assertEqual(s.history(),[a,b])
                self.assertEqual(b["revision"],2)
            opts=dict(store_type=ConsolidatedStore,format_id=FORMAT)
            backup(db,p/"backup.json",**opts)
            restore(p/"backup.json",p/"restored.db",**opts)
            with ConsolidatedStore(p/"restored.db") as s:self.assertEqual(s.history(),[a,b])
            with self.assertRaises(ValueError):OctoberStore(db)
            with self.assertRaises(ValueError):verify_archive(p/"backup.json")
    def test_legacy(self):
        with TemporaryDirectory() as d:
            p=Path(d)/"legacy.db"
            with OctoberStore(p,create=True) as s:
                a=s.save(dict(dossier_id="test",expected_head=None,request=fixture()))
                self.assertEqual(s.history(),[a])
            with self.assertRaises(ValueError):ConsolidatedStore(p)
    def test_report(self):
        self.assertEqual(build(),json.loads(PUBLIC.read_text(encoding="utf-8")))
