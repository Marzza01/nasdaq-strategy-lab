import unittest,tempfile,json
from pathlib import Path
from copy import deepcopy
import pandas as pd
from fede_m3_intake_handoff506 import prepare,export,attach,START,CUT,END,hash_file
from fede_m3_sparse_intake import request as sparse_request
from fede_m3_sequence419 import case
from fede_local_journal_store import encode
class HandoffTests(unittest.TestCase):
 def setUp(self):
    t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup);self.p=Path(t.name)
    self.raw=self.p/'raw.csv';self.base=self.p/'base.csv'
    self.rows=pd.DataFrame([dict(timestamp=x.isoformat(),raw_symbol='MNQU6',open=100,high=101,low=99,close=100.25,volume=2) for x in pd.date_range(START,CUT,freq='30s',inclusive='left')])
    self.rows.to_csv(self.raw,index=False)
    pd.DataFrame([dict(timestamp=x.isoformat(),open=100,high=101,low=99,close=100.25,volume=4) for x in pd.date_range(START,CUT,freq='min',inclusive='left')]).to_csv(self.base,index=False)
    self.m=dict(route='dense_csv',permission_ref='synthetic fixture',provenance='synthetic_test',
      delivery=dict(symbol='MNQU6',seconds=30,provider='synthetic',delivery_ref='fixture',input_sha256=hash_file(self.raw)))
 def test_dense(self):
    h=prepare(self.raw,self.m,self.base)
    self.assertEqual(len(h['tape']['bars']),230);self.assertEqual(len(h['minute_context']),115)
    self.assertEqual(h['tape']['provenance'],'synthetic_test');self.assertFalse(h['execution_authorized'])
    dest=self.p/'private.json';export(self.raw,self.m,dest,self.base)
    self.assertEqual(h,json.loads(dest.read_text()))
    with self.assertRaises(FileExistsError):export(self.raw,self.m,dest,self.base)
 def test_gaps_volume_hash(self):
    self.rows.iloc[1:].to_csv(self.raw,index=False)
    with self.assertRaisesRegex(ValueError,'identity'):prepare(self.raw,self.m,self.base)
    self.m['delivery']['input_sha256']=hash_file(self.raw)
    with self.assertRaisesRegex(ValueError,'Incomplete'):prepare(self.raw,self.m,self.base)
    self.rows.to_csv(self.raw,index=False);self.m['delivery']['input_sha256']=hash_file(self.raw)
    b=pd.read_csv(self.base);b.loc[0,'volume']=5;b.to_csv(self.base,index=False)
    with self.assertRaisesRegex(ValueError,'Incomplete'):prepare(self.raw,self.m,self.base)
 def test_sparse(self):
    d=sparse_request('MNQU6');d.pop('symbols');d.update(symbol='MNQU6',provider='Databento',delivery_ref='synthetic',normalized_sha256=hash_file(self.raw),original_delivery_sha256='0'*64,declared_record_count=230,unlimited_request=True)
    m=dict(self.m,route='sparse_1s',delivery=d)
    h=prepare(self.raw,m,self.base)
    self.assertEqual(len(h['tape']['bars']),230)
    self.assertEqual(h['audit']['prefix_dense_30s_buckets'],0)
    self.assertFalse(h['audit']['missing_seconds_certified_no_trade'])
 def test_tick(self):
    p=self.p/'Last.txt';t=pd.date_range(START,CUT,freq='30s',inclusive='left')
    p.write_text(''.join(x.strftime('%Y%m%d %H%M%S')+';100.25;2\n' for x in t),encoding='utf-8')
    pd.DataFrame([dict(timestamp=x.isoformat(),open=100.25,high=100.25,low=100.25,close=100.25,volume=4) for x in t[::2]]).to_csv(self.base,index=False)
    d=dict(symbol='MNQU6',provider='synthetic',permission_ref=self.m['permission_ref'],delivery_ref='fixture',clock_basis='platform_tick_clock_unknown',format='second',input_sha256=hash_file(p),start=START.isoformat(),end=END.isoformat(),declared_rows=230)
    h=prepare(p,dict(self.m,route='nt_last_ticks',delivery=d),self.base)
    self.assertEqual(len(h['tape']['bars']),230);self.assertFalse(h['provider_authenticated'])
 def test_attach_and_save_synthetic(self):
    from fede_2026_m3_destination_poi_review import inventory
    from fede_2026_ifvg import detect_fvgs
    from fede_m3_dossier420 import M3Store
    # Generate independent synthetic 30s observations first, then aggregate.
    rows=self.rows.astype({k:float for k in ("open","high","low","close")})
    for i in range(len(rows)):
     price=100+((i%40)//5 if i%40<20 else (39-i%40)//5)*3
     rows.loc[i,['open','high','low','close']]=[price,price+0.25,price-0.25,price]
    rows.to_csv(self.raw,index=False);self.m['delivery']['input_sha256']=hash_file(self.raw)
    minute=[]
    for i in range(0,len(rows),2):
     a,b=rows.iloc[i],rows.iloc[i+1]
     minute.append(dict(timestamp=a.timestamp,open=a.open,high=max(a.high,b.high),low=min(a.low,b.low),close=b.close,volume=4))
    pd.DataFrame(minute).to_csv(self.base,index=False)
    h=prepare(self.raw,self.m,self.base)
    from datetime import datetime
    bars=[dict(b,timestamp=datetime.fromisoformat(b['timestamp'])) for b in h['minute_context']]
    _,zones=inventory(bars=bars,decision=CUT.to_pydatetime(),direction=1)
    react=next(z for z in zones if z['direction']==1)
    dest=next(z for z in zones if z['direction']==-1)
    gap=next(g for g in detect_fvgs(h['tape']['bars']) if g.direction==-1)
    q=case('MNQ');q.update(bars=bars,cut=CUT.to_pydatetime(),selection=dict(liquidity_bar=bars[0]['timestamp'],width=1,reaction_id=react['id'],destination_id=dest['id'],trigger_formation=None))
    r=attach(self.raw,self.m,dict(instrument='MNQ',feed_id='synthetic template',review=encode(q)),h['tape']['bars'][gap.created_index]['timestamp'],self.base)
    self.assertIn('synthetic_data_only',r['review']['sequence']['geometry_review']['blockers'])
    self.assertFalse(r['execution_authorized'])
    with M3Store(self.p/'new.db',create=True) as s:
     saved=s.save(dict(dossier_id='synthetic',expected_head=None,request=r['request']))
     self.assertEqual(saved['result'],r['review'])
 def test_attach_mismatch(self):
    q=dict(instrument='MNQ',feed_id='fixture',review=encode(case('MNQ')))
    with self.assertRaisesRegex(ValueError,'Template minute context mismatch'):attach(self.raw,self.m,q,START.isoformat(),self.base)
 def test_kibot_handoff_and_attach(self):
    from datetime import datetime
    from fede_2026_m3_destination_poi_review import inventory
    from fede_2026_ifvg import detect_fvgs
    from fede_m3_dossier420 import M3Store
    from fede_kibot_tick_intake601 import audit
    p=self.p/'NQU26.txt'
    rows=[];lines=[]
    for i,t in enumerate(pd.date_range(START,CUT,freq='30s',inclusive='left')):
     price=100+((i%40)//5 if i%40<20 else (39-i%40)//5)*3
     rows.append(dict(timestamp=t.isoformat(),open=price,high=price+0.25,low=price-0.25,close=price))
     for j,v in enumerate((price,price+0.25,price-0.25,price)):
      u=t+pd.Timedelta(seconds=j)
      lines.append(u.strftime('%m/%d/%Y,%H:%M:%S')+','+str(v)+',1')
    p.write_text(chr(10).join(lines)+chr(10),encoding='utf-8')
    minute=[]
    for i in range(0,len(rows),2):
     a,b=rows[i:i+2]
     minute.append(dict(timestamp=a['timestamp'],open=a['open'],high=max(a['high'],b['high']),low=min(a['low'],b['low']),close=b['close'],volume=8))
    pd.DataFrame(minute).to_csv(self.base,index=False)
    d=dict(symbol='NQU26',provider='Kibot',permission_ref=self.m['permission_ref'],delivery_ref='fixture',timezone='UTC',format='trade',input_sha256=hash_file(p),start=START.isoformat(),end=END.isoformat(),declared_rows=len(lines),unadjusted=True)
    m=dict(self.m,route='kibot_ticks',delivery=d)
    h=prepare(p,m,self.base,include_volume=True,include_contract=True)
    self.assertEqual(h['tape']['bars'],rows)
    self.assertEqual(h['input_sha256'],hash_file(p))
    self.assertEqual(h['audit'],audit(p,d,self.base))
    self.assertEqual(h['instrument'],'NQ')
    self.assertEqual(h['raw_contract'],'NQU6')
    self.assertIn('volume_evidence',h);self.assertIn('contract_evidence',h)
    self.assertFalse(h['source_contract_authenticated'])
    bars=[dict(b,timestamp=datetime.fromisoformat(b['timestamp'])) for b in h['minute_context']]
    _,zones=inventory(bars=bars,decision=CUT.to_pydatetime(),direction=1)
    react=next(z for z in zones if z['direction']==1)
    dest=next(z for z in zones if z['direction']==-1)
    gap=next(g for g in detect_fvgs(h['tape']['bars']) if g.direction==-1)
    q=case('NQ');q.update(bars=bars,cut=CUT.to_pydatetime(),selection=dict(liquidity_bar=bars[0]['timestamp'],width=1,reaction_id=react['id'],destination_id=dest['id'],trigger_formation=None))
    template=dict(instrument='NQ',feed_id='synthetic template',review=encode(q))
    r=attach(p,m,template,h['tape']['bars'][gap.created_index]['timestamp'],self.base,include_volume=True,include_contract=True)
    self.assertEqual(r['handoff_sha256'],h['handoff_sha256'])
    self.assertIn('synthetic_data_only',r['review']['sequence']['geometry_review']['blockers'])
    self.assertFalse(r['execution_authorized'])
    with M3Store(self.p/'kibot.db',create=True) as store:
     saved=store.save(dict(dossier_id='synthetic',expected_head=None,request=r['request']))
     self.assertEqual(saved['result'],r['review'])
    with self.assertRaisesRegex(ValueError,'Permission declaration mismatch'):
     prepare(p,dict(m,permission_ref='different'),self.base)
    bad=pd.read_csv(self.base);bad.loc[0,'volume']=9;bad.to_csv(self.base,index=False)
    with self.assertRaisesRegex(ValueError,'Incomplete'):
     prepare(p,m,self.base)
if __name__=='__main__':unittest.main()
