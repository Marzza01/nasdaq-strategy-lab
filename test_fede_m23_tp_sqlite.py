"""Scoped real dossier SQLite roundtrip with explicit synthetic path producers."""
import json
import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from fede_october_dossier413 import backup, restore, verify_archive
from fede_m2_dossier417 import M2Store
from fede_m3_dossier420 import M3Store
from fede_m23_target_offset_review import from_store, export, review, digest
from test_fede_m23_target_offset_review import fixture, seal


class TargetSQLiteTests(unittest.TestCase):
    def test_roundtrip(self):
        for model,native in (('M2',False),('M3',False),('M3',True)):
            for side in (-1,1):
                for offset in (-5,10):
                    a=fixture(model,side,offset,native)
                    legacy=dict(model=model,side=side,native=native)
                    full=dict(legacy,economic_plan=dict(offset=offset,evidence_ref='declaración ñ'))
                    e=dict(plan_sha256=digest(full['economic_plan']))
                    e['economic_sha256']=digest(e)
                    a.update(request_sha256=digest(full),economic_sha256=e['economic_sha256']);seal(a)
                    def replay(raw):
                        if raw==legacy:return {'sequence':'fixture'}
                        if raw==full:return {'sequence':'fixture','economic':deepcopy(e)}
                        raise ValueError('Fixture request mismatch')
                    def revise(old,new):
                        if old!=legacy or new!=full:raise ValueError('Fixture revision mismatch')
                    def producer(**kw):
                        if kw!=dict(request=full,economic_binding_sha256=e['economic_sha256'],request_sha256=digest(full)):
                            raise ValueError('Fixture attachment mismatch')
                        return deepcopy(a)
                    Store=M2Store if model=='M2' else M3Store
                    module=f'fede_{model.lower()}_objective_path_attachment'
                    with self.subTest(model=model,native=native,side=side,offset=offset),TemporaryDirectory() as tmp,patch.object(Store,'replay',staticmethod(replay)),patch.object(Store,'revise',staticmethod(revise)),patch(module+'.review',side_effect=producer):
                        p=Path(tmp);db=p/'db.sqlite';out=p/'tp.json';arc=p/'archive.json'
                        with Store(db,create=True) as s:
                            old=s.save(dict(dossier_id='case',expected_head=None,request=legacy))
                            row=s.save(dict(dossier_id='case',expected_head=old['row_hash'],request=full))
                            before=s.history();raw=db.read_bytes()
                            args=dict(model=model,store=s,row_hash=row['row_hash'])
                            r=export(**args,destination=out)
                            self.assertEqual(json.loads(out.read_bytes()),r)
                            self.assertEqual(r['comparisons'],review(a)['comparisons'])
                            self.assertEqual(r['economic_sha256'],e['economic_sha256'])
                            self.assertEqual(r['dossier_revision'],2);self.assertTrue(r['persisted_record_verified'])
                            self.assertFalse(r['execution_authorized'])
                            with self.assertRaisesRegex(ValueError,'economics required'):from_store(model=model,store=s,row_hash=old['row_hash'])
                            with self.assertRaisesRegex(ValueError,'revision absent'):from_store(model=model,store=s,row_hash='foreign')
                            with self.assertRaises(FileExistsError):export(**args,destination=out)
                            self.assertEqual(s.history(),before);self.assertEqual(db.read_bytes(),raw)
                        archive=backup(db,arc,store_type=Store);self.assertEqual(verify_archive(arc,store_type=Store),archive)
                        restore(arc,p/'restored.db',store_type=Store)
                        with Store(p/'restored.db') as s:
                            self.assertEqual(s.history(),before);self.assertEqual(from_store(model=model,store=s,row_hash=row['row_hash']),r)
                            s.db.execute("UPDATE dossiers SET result='{}' WHERE seq=2")
                            with self.assertRaisesRegex(ValueError,'hash mismatch'):from_store(model=model,store=s,row_hash=row['row_hash'])


if __name__=='__main__':unittest.main()
