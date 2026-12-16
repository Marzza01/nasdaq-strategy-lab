"""Real SQLite persistence of M2/M3 stop attachments with fixture replay adapters."""
import json
import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from fede_october_dossier413 import backup, restore, verify_archive
from fede_m2_dossier417 import M2Store
from fede_m3_dossier420 import M3Store
from fede_m23_stop_attachment import from_store, export, project
from test_fede_m23_stop_attachment import case


class SQLiteStopScoped(unittest.TestCase):
    def test_persistence_roundtrip(self):
        for model,cadence,v2 in [('M2',60,False),('M3',60,False),('M3',60,True),('M3',30,True)]:
            for side in (-1,1):
                q=case(model,side,cadence,v2)
                full=deepcopy(q['request']);legacy={k:v for k,v in full.items() if k!='economic_plan'}
                def replay(raw):
                    if raw==full:return deepcopy(q['result'])
                    if raw==legacy:return {'sequence':deepcopy(q['result']['sequence'])}
                    raise ValueError('Fixture request mismatch')
                def revise(a,b):
                    if a!=legacy or b!=full:raise ValueError('Fixture revision mismatch')
                Store=M2Store if model=='M2' else M3Store
                with self.subTest(model=model,cadence=cadence,v2=v2,side=side),TemporaryDirectory() as td,patch.object(Store,'replay',staticmethod(replay)),patch.object(Store,'revise',staticmethod(revise)):
                    p=Path(td);db=p/'db.sqlite';out=p/'sl.json';arc=p/'backup.json'
                    with Store(db,create=True) as s:
                        a=s.save(dict(dossier_id='test',expected_head=None,request=legacy))
                        b=s.save(dict(dossier_id='test',expected_head=a['row_hash'],request=full))
                        before=s.history();before_bytes=db.read_bytes()
                        with self.assertRaisesRegex(ValueError,'economics required'):from_store(model=model,store=s,row_hash=a['row_hash'])
                        with self.assertRaisesRegex(ValueError,'Unknown dossier'):from_store(model=model,store=s,row_hash='foreign')
                        r=export(model=model,store=s,row_hash=b['row_hash'],destination=out)
                        self.assertEqual(json.loads(out.read_bytes()),r);self.assertEqual(r['chronology'],project(**q)['chronology'])
                        self.assertEqual(r['dossier_revision'],2);self.assertTrue(r['persisted_record_verified'])
                        with self.assertRaises(FileExistsError):export(model=model,store=s,row_hash=b['row_hash'],destination=out)
                        self.assertEqual(s.history(),before);self.assertEqual(db.read_bytes(),before_bytes)
                    archive=backup(db,arc,store_type=Store);self.assertEqual(verify_archive(arc,store_type=Store),archive)
                    restore(arc,p/'restored.db',store_type=Store)
                    with Store(p/'restored.db') as s:
                        self.assertEqual(s.history(),before);self.assertEqual(from_store(model=model,store=s,row_hash=b['row_hash']),r)
                        s.db.execute('UPDATE dossiers SET result=? WHERE seq=2',('{}',))
                        with self.assertRaisesRegex(ValueError,'hash mismatch'):from_store(model=model,store=s,row_hash=b['row_hash'])


if __name__=='__main__':unittest.main()
