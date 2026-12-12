import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from fede_m3_dossier420 import M3Store,backup,restore,verify_archive,checklist,revise,replay
from fede_m2_dossier417 import M2Store
from fede_october_dossier413 import OctoberStore,ConflictError
from fede_m3_sequence419 import case
from fede_local_journal_store import encode,canonical

def request():
    return dict(instrument="MNQ",feed_id="local historical sample",review=encode(case("MNQ")))

class M3DossierTests(unittest.TestCase):
    def test_snapshot_revision_and_restore(self):
        with TemporaryDirectory() as d:
            p=Path(d);db=p/"m3.db";q=request()
            with M3Store(db,create=True) as s:
                a=s.save(dict(dossier_id="case",expected_head=None,request=q))
                ck=checklist(s,a["row_hash"]);self.assertEqual(len(ck["conditions"]),7)
                self.assertFalse(ck["data"]["trigger_present"])
                self.assertEqual(ck["prior_opportunities"]["M1"]["state"],"unresolved")
                z=deepcopy(q);c=z["review"]["context"]
                def assertion(v):return dict(value=v,available_at=z["review"]["cut"],evidence_ref="fixture")
                c.update(opportunities={k:assertion("no_entry" if k!="M3" else "available") for k in ("M1","M2","M3")},
                    trade_taken=assertion(False),day_suitable=assertion(True),coverage=assertion("complete_reconciled"))
                from fede_2026_model_review_contract import SHARED,SPECIFIC
                c["conditions"]={"M3":{k:assertion("confirmed") for k in SHARED+SPECIFIC["M3"]}}
                b=s.save(dict(dossier_id="case",expected_head=a["row_hash"],request=z))
                ck=checklist(s,b["row_hash"]);self.assertIn("native_30s_prefix_unavailable",ck["geometry_blockers"])
                self.assertFalse(b["result"]["sequence"]["geometry_review"]["comparison_ready"])
                self.assertFalse(ck["execution_authorized"])
                with self.assertRaises(ConflictError):s.save(dict(dossier_id="case",expected_head=a["row_hash"],request=z))
                self.assertEqual(s.export(b["row_hash"],p/"revision.json"),b)
            arc=p/"backup.json";r=backup(db,arc);self.assertEqual(verify_archive(arc),r)
            restore(arc,p/"new.db")
            with M3Store(p/"new.db") as s:self.assertEqual(s.history(),[a,b])
            for cls in (M2Store,OctoberStore):
                with self.assertRaises(ValueError):cls(db)
            with self.assertRaises(FileExistsError):restore(arc,db)
    def test_fixed_snapshot(self):
        q=request()
        for key,value in (("tape",{"feed_id":"other"}),("cut","2026-08-20T14:00:00+00:00"),("side",-1)):
            z=deepcopy(q);z["review"][key]=value
            with self.assertRaisesRegex(ValueError,"snapshot"):revise(q,z)
        z=deepcopy(q);z["review"]["tape"]={"feed_id":"other"}
        with self.assertRaisesRegex(ValueError,"feed differs"):replay(z)
    def test_archive_type_and_tamper(self):
        from fede_m2_dossier417 import backup as m2backup,restore as m2restore
        with TemporaryDirectory() as d:
            p=Path(d);db=p/"m3.db"
            with M3Store(db,create=True) as s:s.save(dict(dossier_id="case",expected_head=None,request=request()))
            arc=p/"m3.json";r=backup(db,arc)
            with self.assertRaises(ValueError):m2restore(arc,p/"wrong.db")
            r["rows"][0]["result"]["sequence"]["trigger"]={"invented":True}
            arc.write_text(canonical(r),encoding="utf-8")
            with self.assertRaises(ValueError):restore(arc,p/"wrong.db")
            self.assertFalse((p/"wrong.db").exists())
