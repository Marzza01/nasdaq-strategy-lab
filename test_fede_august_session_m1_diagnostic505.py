import unittest,json
from datetime import datetime,timedelta
from unittest.mock import patch
from fede_august_session_m1_diagnostic505 import derive,export,receipt_at
from fede_live_observer_store import ObserverStore
from fede_m1_evidence_store import M1EvidenceStore
from fede_m1_review_workflow import save_review
from fede_local_journal_store import canonical,encode
from test_fede_live_observer_store import CFG
import test_fede_m1_evidence_store as fixtures
from test_fede_live_observer import row
class ReceiptTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
    f=fixtures.EvidenceTests();cls.f=f
    def delayed(*args,**kwargs):
        r=row(*args,**kwargs);r['received_at']+=timedelta(seconds=3);return r
    with patch.object(fixtures,'row',delayed):f.setUp()
    cls.p=f.parent.parent
    with ObserverStore(f.parent,**CFG) as o,M1EvidenceStore(f.path,o) as e:
        a=save_review(e,dict(**f.anchor,expected_head=None,review_inputs=dict(record_id=f.risk['record_id'],context_packet=f.risk['context_packet'])))
        config=o.observer.config
    (cls.p/'config.json').write_text(canonical(config),encoding='utf-8')
    q=f.risk['context_packet']['ledger_inputs'];cut=q['as_of']
    q=dict(q,events=[dict(opportunity_id=f.risk['record_id'],model='M1',state=state,event_at=t,known_at=t,evidence_ref='synthetic') for state,t in [('observed',cut-timedelta(seconds=1)),('available',cut)]])
    cls.manifest=dict(ledger=encode(q),dossiers=dict(M1=dict(observer=f.parent.name,evidence=f.path.name,config='config.json',row_hash=a['row_hash']),M2=None,M3=None))
    cls.result=derive(cls.manifest,cls.p)
 @classmethod
 def tearDownClass(cls):cls.f.doCleanups()
 def test_receipt_separate(self):
    d=self.result['m1'];self.assertEqual(d['receipt_delay_seconds'],3)
    self.assertEqual(d['association_status'],'retrospective_association')
    t=d['declared_transitions'][-1]
    self.assertFalse(t['anchor_received_by_event'])
    self.assertFalse(t['anchor_received_by_evidence'])
    self.assertTrue(any(v['completed_by_event'] and not v['receipt_by_event'] for v in t['observations'].values()))
    self.assertFalse(self.result['execution_authorized'])
 def test_export(self):
    before=(self.f.parent.read_bytes(),self.f.path.read_bytes())
    p=self.p/'diagnostic.json';export(self.manifest,self.result,p,self.p)
    self.assertEqual(json.loads(p.read_text()),self.result)
    self.assertEqual(before,(self.f.parent.read_bytes(),self.f.path.read_bytes()))
 def test_wrong_selection(self):
    from copy import deepcopy
    q=deepcopy(self.manifest);q['dossiers']['M1']['row_hash']='foreign'
    with self.assertRaises(ValueError):derive(q,self.p)
 def test_recovery_clock(self):
    rows=[dict(start='2026-10-01T13:30:00+00:00',received_at='2026-10-01T13:30:30+00:00')]
    r=dict(first_seq=1,last_seq=1,recovered_bars=1,observed_at='2026-10-01T13:35:00+00:00')
    self.assertEqual(receipt_at(rows,'2026-10-01T13:30:30+00:00',[r]),r['observed_at'])
 def test_no_m1(self):
    q=dict(self.manifest,dossiers=dict.fromkeys(('M1','M2','M3')))
    self.assertEqual(derive(q,self.p)['status'],'no_m1_dossier')
if __name__=='__main__':unittest.main()
