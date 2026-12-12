import unittest,json
from pathlib import Path
from tempfile import TemporaryDirectory
from copy import deepcopy
from fede_m2_dossier417 import M2Store,backup,restore,verify_archive,checklist
from fede_october_dossier413 import OctoberStore,ConflictError
from fede_m2_sequence416 import case
from fede_local_journal_store import encode

def request():
    return dict(instrument="MNQ",feed_id="local historical sample",review=encode(case("MNQ")))
class M2DossierTests(unittest.TestCase):
    def test_snapshot_revision_and_restore(self):
        with TemporaryDirectory() as tmp:
            p=Path(tmp);db=p/"m2.db";q=request()
            with M2Store(db,create=True) as s:
                a=s.save(dict(dossier_id="case",expected_head=None,request=q))
                ck=checklist(s,a["row_hash"]);self.assertEqual(len(ck["conditions"]),9)
                self.assertEqual(ck["prior_M1"],"unresolved")
                q=deepcopy(q);q["review"]["context"]["opportunities"]["M1"]=dict(value="no_entry",available_at=q["review"]["cut"],evidence_ref="manual fixture")
                b=s.save(dict(dossier_id="case",expected_head=a["row_hash"],request=q))
                self.assertEqual(b["revision"],2)
                self.assertEqual(checklist(s,b["row_hash"])["prior_M1"],"no_entry")
                self.assertFalse(checklist(s,b["row_hash"])["source_model_certified"])
                with self.assertRaises(ConflictError):s.save(dict(dossier_id="case",expected_head=a["row_hash"],request=q))
                q["feed_id"]="different"
                self.assertEqual(b["request"]["feed_id"],"local historical sample")
                with self.assertRaisesRegex(ValueError,"identity"):s.save(dict(dossier_id="case",expected_head=b["row_hash"],request=q))
            arc=p/"a.json";r=backup(db,arc);self.assertEqual(verify_archive(arc),r)
            restore(arc,p/"new.db")
            with M2Store(p/"new.db") as s:self.assertEqual(s.history(),[a,b])
            with self.assertRaises(ValueError):OctoberStore(db)
            with self.assertRaises(FileExistsError):restore(arc,db)
    def test_fixed_cutoff_and_cross_store(self):
        from fede_m2_dossier417 import revise
        q=request();v=deepcopy(q);v["review"]["bars"][0]["open"]+=0.25
        with self.assertRaisesRegex(ValueError,"snapshot"):revise(q,v)
        with TemporaryDirectory() as tmp:
            p=Path(tmp)/"oct.db"
            with OctoberStore(p,create=True):pass
            with self.assertRaises(ValueError):M2Store(p,create=True)
