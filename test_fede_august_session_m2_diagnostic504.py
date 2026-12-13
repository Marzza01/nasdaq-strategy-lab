import unittest,json
from pathlib import Path
from tempfile import TemporaryDirectory
from copy import deepcopy
from datetime import datetime,timedelta
from fede_august_session_m2_diagnostic504 import derive,verify,export
from fede_m2_dossier417 import M2Store
from test_fede_m2_dossier417 import request
from test_fede_2026_session_budget_review import fixture
from fede_2026_opportunity_ledger_review import bounds,NY
from fede_local_journal_store import canonical,encode
class DiagnosticTests(unittest.TestCase):
 def setUp(self):
    tmp=TemporaryDirectory();self.addCleanup(tmp.cleanup);self.p=Path(tmp.name)
    q=request();cut=datetime.fromisoformat(q['review']['cut']);z=fixture(model='M2')
    z['day']=cut.astimezone(NY).date();z['as_of']=cut;start=bounds(z['day'],z['session'])[0]
    for e,n in zip(z['events'],(15,17)):e.update(event_at=start+timedelta(minutes=n),known_at=start+timedelta(minutes=n))
    for c in z['coverage']:c.update(start=start,end=cut,known_at=cut)
    for k in ('budget_plan','day_suitability'):z[k]['known_at']=start
    self.db=self.p/'m2.db'
    with M2Store(self.db,create=True) as s:self.row=s.save(dict(dossier_id='a',expected_head=None,request=q))
    self.manifest=dict(ledger=encode(z),dossiers=dict(M1=None,M2=dict(database='m2.db',row_hash=self.row['row_hash']),M3=None))
 def test_export_and_replay(self):
    before=self.db.read_bytes();r=derive(self.manifest,self.p)
    self.assertEqual(r['status'],'retrospective_association')
    self.assertEqual(r['m2']['row_hash'],self.row['row_hash'])
    self.assertEqual(r['m2']['lifecycle']['first_inversion_close'],r['cut'])
    self.assertFalse(r['execution_authorized'])
    p=self.p/'diagnostic.json';export(self.manifest,r,p,self.p)
    self.assertTrue(verify(self.manifest,json.loads(p.read_text()),self.p))
    with self.assertRaises(FileExistsError):export(self.manifest,r,p,self.p)
    self.assertEqual(self.db.read_bytes(),before)
 def test_missing_opportunity(self):
    q=deepcopy(self.manifest);q['ledger']['events']=[]
    r=derive(q,self.p);self.assertEqual(r['status'],'no_matching_opportunity')
    self.assertEqual(r['m2']['opportunity_geometry']['opportunities'],[])
 def test_stale_revision(self):
    q=deepcopy(self.row['request'])
    q['review']['context']['opportunities']['M1']=dict(value='no_entry',available_at=q['review']['cut'],evidence_ref='synthetic')
    with M2Store(self.db) as s:s.save(dict(dossier_id='a',expected_head=self.row['row_hash'],request=q))
    with self.assertRaisesRegex(ValueError,'Superseded'):derive(self.manifest,self.p)
 def test_missing_dossier(self):
    q=deepcopy(self.manifest);q['dossiers']['M2']=None
    r=derive(q,self.p);self.assertEqual(r['status'],'no_m2_dossier');self.assertIsNone(r['m2'])
if __name__=='__main__':unittest.main()
