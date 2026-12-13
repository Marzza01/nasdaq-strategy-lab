import unittest,json
from pathlib import Path
from copy import deepcopy
from tempfile import TemporaryDirectory
from fede_october_diagnostic_views496 import derive,verify,export,section,synthetic_row,build,OUT,MODES,digest
from fede_october_full_context459 import FullContextStore,fixture
class DiagnosticViewTests(unittest.TestCase):
 def test_report(self):self.assertEqual(build(),json.loads(OUT.read_text(encoding='utf-8')))
 def test_parent_and_views(self):
    row=synthetic_row();r=derive(row)
    self.assertTrue(verify(row,r))
    for mode in MODES:
     v=section(r,mode)
     self.assertEqual(v['parent_row_hash'],row['row_hash'])
     self.assertFalse(v['ejecucion_autorizada'])
 def test_tamper(self):
    row=synthetic_row();r=derive(row)
    r['reference_audit']['flagged_actions']+=1
    with self.assertRaises(ValueError):verify(row,r)
    row['result']['execution_authorized']=True
    with self.assertRaisesRegex(ValueError,'hash'):derive(row)
    row['row_hash']=digest({k:v for k,v in row.items() if k!='row_hash'})
    with self.assertRaisesRegex(ValueError,'replay'):derive(row)
 def test_store_unchanged_and_export(self):
    with TemporaryDirectory() as d:
     p=Path(d);db=p/'original.db';dest=p/'diagnostics.json'
     with FullContextStore(db,create=True) as s:row=s.save(dict(dossier_id='x',expected_head=None,request=fixture()))
     before=db.read_bytes()
     r=export(row,dest)
     self.assertTrue(verify(row,json.loads(dest.read_text(encoding='utf-8'))))
     with self.assertRaises(FileExistsError):export(row,dest)
     self.assertEqual(db.read_bytes(),before)
     with FullContextStore(db) as s:self.assertEqual(s.history(),[row])
if __name__=='__main__':unittest.main()
