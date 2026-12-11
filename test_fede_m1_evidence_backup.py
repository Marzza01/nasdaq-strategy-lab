import unittest,tempfile,zipfile
from pathlib import Path
from copy import deepcopy
from fede_live_observer_store import ObserverStore
from fede_m1_evidence_store import M1EvidenceStore
from fede_m1_evidence_backup import backup,verify,restore,NAMES
from fede_live_observer_store import canonical
from fede_local_journal_ui import strict_json
from test_fede_m1_evidence_store import EvidenceTests as EvidenceFixture
from test_fede_live_observer_store import CFG

class PairTests(unittest.TestCase):
    def setUp(self):
        # Reuse the established synthetic candidate and position fixture.
        self.fixture=EvidenceFixture()
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        self.parent=self.fixture.parent;self.path=self.fixture.path
        self.root=self.parent.parent;self.archive=self.root/"pair.zip"
    def save_pair(self):
        with ObserverStore(self.parent,**CFG) as o,M1EvidenceStore(self.path,o) as e:
            a=e.save(kind="risk",expected_head=None,**self.fixture.risk)
            b=e.save(kind="position",expected_head=a["row_hash"],**self.fixture.position(a))
            before=o.status();history=e.history()
            m=backup(store=e,destination=self.archive)
            self.assertEqual(before,o.status());self.assertEqual(history,e.history())
            self.assertEqual(m["checkpoint"]["evidence_head"],b["row_hash"])
            return m,history
    def test_pair_roundtrip_and_no_overwrite(self):
        m,history=self.save_pair()
        self.assertEqual(verify(archive=self.archive),m)
        dest=self.root/"restored"
        self.assertEqual(restore(archive=self.archive,destination=dest),m)
        with ObserverStore(dest/NAMES[0],**CFG) as o,M1EvidenceStore(dest/NAMES[1],o) as e:
            self.assertEqual(history,e.history())
            self.assertTrue(e.history()[-1]["result"]["reported_budget_consumed"])
        with self.assertRaises(FileExistsError):restore(archive=self.archive,destination=dest)
        with ObserverStore(self.parent,**CFG) as o,M1EvidenceStore(self.path,o) as e:
            with self.assertRaises(FileExistsError):backup(store=e,destination=self.archive)
    def test_corruption_and_missing_member(self):
        self.save_pair()
        with zipfile.ZipFile(self.archive) as z:files={n:z.read(n) for n in z.namelist()}
        for missing in (True,False):
            p=self.root/("missing.zip" if missing else "corrupt.zip")
            data=dict(files)
            if missing:del data[NAMES[1]]
            else:data[NAMES[1]]=data[NAMES[1]]+b"x"
            with zipfile.ZipFile(p,"x") as z:
                for n,b in data.items():z.writestr(n,b)
            dest=self.root/"badrestore"
            with self.assertRaises(ValueError):restore(archive=p,destination=dest)
            self.assertFalse(dest.exists())
    def test_checkpoint_forgery(self):
        self.save_pair()
        with zipfile.ZipFile(self.archive) as z:files={n:z.read(n) for n in z.namelist()}
        m=strict_json(files["manifest.json"].decode("utf-8"))
        m["checkpoint"]["evidence_count"]=0
        files["manifest.json"]=canonical(m).encode("utf-8")
        p=self.root/"wrong_checkpoint.zip"
        with zipfile.ZipFile(p,"x") as z:
            for n,b in files.items():z.writestr(n,b)
        with self.assertRaisesRegex(ValueError,"checkpoint mismatch"):verify(archive=p)

    def test_wal_committed_pair(self):
        with ObserverStore(self.parent,**CFG) as o,M1EvidenceStore(self.path,o) as e:
            self.assertEqual(o.db.execute("PRAGMA journal_mode=WAL").fetchone()[0],"wal")
            self.assertEqual(e.db.execute("PRAGMA journal_mode=WAL").fetchone()[0],"wal")
            a=e.save(kind="risk",expected_head=None,**self.fixture.risk)
            b=e.save(kind="position",expected_head=a["row_hash"],**self.fixture.position(a))
            m=backup(store=e,destination=self.archive)
            self.assertEqual(m["checkpoint"]["evidence_head"],b["row_hash"])
            self.assertEqual(verify(archive=self.archive),m)
