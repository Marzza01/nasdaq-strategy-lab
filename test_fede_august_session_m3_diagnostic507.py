import unittest,json
from pathlib import Path
from tempfile import TemporaryDirectory
from copy import deepcopy
from datetime import datetime,timedelta
from fede_august_session_m3_diagnostic507 import derive,export,lifecycle
from fede_m3_dossier420 import M3Store
from fede_m3_sequence419 import case,half_review
from test_fede_m3_halfminute434 import market_fixture
from test_fede_2026_session_budget_review import fixture
from fede_2026_opportunity_ledger_review import bounds,NY
from fede_local_journal_store import encode

def make_manifest(p,q):
    cut=datetime.fromisoformat(q['review']['cut']);z=fixture(model='M3')
    z['day']=cut.astimezone(NY).date();z['as_of']=cut
    start,end=bounds(z['day'],z['session'])
    if not start+timedelta(seconds=2)<=cut<=end:raise ValueError('Fixture outside session')
    for e,n in zip(z['events'],(1,2)):e.update(event_at=start+timedelta(seconds=n),known_at=start+timedelta(seconds=n))
    for c in z['coverage']:c.update(start=start,end=cut,known_at=cut)
    for k in ('budget_plan','day_suitability'):z[k]['known_at']=start
    db=p/'m3.db'
    with M3Store(db,create=True) as s:row=s.save(dict(dossier_id='a',expected_head=None,request=q))
    return dict(ledger=encode(z),dossiers=dict(M1=None,M2=None,M3=dict(database='m3.db',row_hash=row['row_hash']))),row

def missing_request():return dict(instrument='MNQ',feed_id='local historical sample',review=encode(case('MNQ')))

def synthetic_requests():
    from fede_2026_m3_destination_poi_review import inventory
    from fede_2026_ifvg import detect_fvgs
    start=datetime.fromisoformat('2026-08-20T12:00:00+00:00')
    rows=[]
    for i in range(231):
     px=100+((i%40)//5 if i%40<20 else (39-i%40)//5)*3
     rows.append(dict(timestamp=start+timedelta(seconds=30*i),open=px,high=px+0.25,low=px-0.25,close=px))
    minute=[dict(timestamp=a['timestamp'],open=a['open'],high=max(a['high'],b['high']),low=min(a['low'],b['low']),close=b['close']) for a,b in zip(rows[0:230:2],rows[1:230:2])]
    basecut=start+timedelta(minutes=115)
    _,zones=inventory(bars=minute,decision=basecut,direction=1)
    react=next(z for z in zones if z['direction']==1);dest=next(z for z in zones if z['direction']==-1)
    gap=next(g for g in detect_fvgs(rows[:230]) if g.direction==-1)
    for version in (1,2):
     q=dict(bars=minute,cut=basecut+timedelta(seconds=30*(version-1)),side=1,
        selection=dict(liquidity_bar=minute[0]['timestamp'],width=1,reaction_id=react['id'],destination_id=dest['id'],trigger_formation=rows[gap.created_index]['timestamp']),
        context=case('MNQ')['context'],tape=dict(feed_id='synthetic',provenance='synthetic_test',bars=rows[:229+version]))
     packet=dict(instrument='MNQ',feed_id='synthetic',review=encode(q))
     if version==2:packet['review_version']=2
     yield version,packet

class DiagnosticTests(unittest.TestCase):
 def test_missing_export_and_stale(self):
    with TemporaryDirectory() as d:
     p=Path(d);q=missing_request();m,row=make_manifest(p,q);db=p/'m3.db';before=db.read_bytes()
     r=derive(m,p);self.assertEqual(r['status'],'missing');self.assertIsNone(r['m3']['lifecycle'])
     self.assertIn('native_30s_prefix_unavailable',r['m3']['geometry_blockers'])
     self.assertEqual(r['m3']['association_status'],'retrospective_association')
     dest=p/'export.json';export(m,r,dest,p);self.assertEqual(json.loads(dest.read_text()),r)
     self.assertEqual(db.read_bytes(),before)
     with self.assertRaises(FileExistsError):export(m,r,dest,p)
     q['review']['context']['opportunities']['M1']=dict(value='no_entry',available_at=q['review']['cut'],evidence_ref='synthetic')
     with M3Store(db) as s:s.save(dict(dossier_id='a',expected_head=row['row_hash'],request=q))
     with self.assertRaisesRegex(ValueError,'Superseded'):export(m,r,p/'stale.json',p)
 def test_no_dossier(self):
    with TemporaryDirectory() as d:
     p=Path(d);m,_=make_manifest(p,missing_request());m['dossiers']['M3']=None
     self.assertEqual(derive(m,p)['status'],'no_m3_dossier')
 def test_half_minute_saved(self):
    q=market_fixture()
    # Use the real sample only in project(), without inventing a source-session association.
    from fede_august_session_m3_diagnostic507 import project
    pck=dict(instrument='MNQ',feed_id=q['tape']['feed_id'],review_version=2,review=encode(q))
    with TemporaryDirectory() as d:
     with M3Store(Path(d)/'v2.db',create=True) as s:
      a=s.save(dict(dossier_id='half',expected_head=None,request=pck))
      r=project(s.history()[0],dict(event_history_by_id={}))
      self.assertEqual(r['lifecycle']['first_strict_close'],a['result']['sequence']['cut'])
      self.assertFalse(r['trigger']['trailing_half_independently_reconciled'])
      self.assertFalse(r['receipt_authenticated'])
      self.assertEqual(r['tape_status'],'declared_observed')
 def test_synthetic_dossiers_both_versions(self):
    for version,packet in synthetic_requests():
     with TemporaryDirectory() as d:
      p=Path(d);manifest,row=make_manifest(p,packet);r=derive(manifest,p)
      self.assertEqual(r['status'],'synthetic')
      self.assertIn('synthetic_data_only',r['m3']['geometry_blockers'])
      self.assertEqual(r['m3']['trigger']['prefix_sha256'],row['result']['sequence']['trigger']['prefix_sha256'])
      self.assertFalse(r['execution_authorized'])
 def test_lifecycle_synthetic(self):
    start=datetime.fromisoformat('2026-08-20T13:30:00+00:00')
    values=[(112,115,110,111),(111,112,99,100),(99,100,95,96),(96,111,95,106),(106,112,105,111),(111,113,110,112)]
    rows=[dict(timestamp=start+timedelta(seconds=30*i),open=o,high=h,low=l,close=c) for i,(o,h,l,c) in enumerate(values)]
    mins=[dict(timestamp=a['timestamp'],open=a['open'],high=max(a['high'],b['high']),low=min(a['low'],b['low']),close=b['close']) for a,b in zip(rows[::2],rows[1::2])]
    tape=dict(feed_id='synthetic',provenance='synthetic_test',bars=rows);cut=start+timedelta(minutes=3)
    t=half_review(mins,cut,1,tape,rows[2]['timestamp'])
    q=dict(cut=cut,side=1,tape=tape,selection=dict(trigger_formation=rows[2]['timestamp']))
    r=lifecycle(q,t)
    self.assertEqual(r['first_strict_close'],t['close']);self.assertEqual(r['state'],'historical')
    bad=deepcopy(t);bad['prefix_sha256']='bad'
    with self.assertRaisesRegex(ValueError,'prefix mismatch'):lifecycle(q,bad)
if __name__=='__main__':unittest.main()
