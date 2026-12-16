"""Scoped real M1 evidence SQLite test: synthetic observer and objective producer."""
import json
import sqlite3
import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch
from datetime import timedelta
from fede_2026_bound_context_review import digest
from fede_2026_model_review_contract import htf_history_plan
from fede_live_observer_store import canonical
from fede_m1_evidence_store import M1EvidenceStore
from fede_m1_stop_attachment import from_store, export
from test_fede_m1_stop_attachment import fixture, ORIGIN, MIN


def build(path, side, expanded):
    known=ORIGIN+timedelta(seconds=150) if expanded else None
    q=fixture(side,expanded,known);d=q['declaration'];cut=ORIGIN+6*MIN
    d.update(record_id='candidate',risk_plan_sha256='risk')
    config={'fixture':'synthetic'};cfg=digest(config)
    rows=[]
    for b in q['bars']:
        for j in (0,1):
            start=b['timestamp']+j*MIN/2
            rows.append(dict(start=start.isoformat(),received_at=(start+MIN/2).isoformat(),feed_id='fixture',contract='MNQU2026',**{k+'_ticks':b[k] for k in ('open','high','low','close')}))
    payload=dict(cut=cut.isoformat(),received_at=cut.isoformat(),prefix_sha256=digest(rows),config_sha256=cfg,input_kind='synthetic_test',observations=[dict(cadence=60,completed_bars=6,candidate_geometry=[dict(record_id='candidate')])])
    output=dict(payload=payload,payload_sha256=digest(payload))
    history=None
    if expanded:
        ranges=htf_history_plan(ORIGIN)['ranges']
        h=dict(config_sha256=cfg,input_kind='synthetic_test',feed_id='fixture',contract='MNQU2026',provenance='synthetic_test',available_at=known.isoformat(),prefix_start=ORIGIN.isoformat(),minutes=[[ (a+i*MIN).isoformat(),104,105,103,104] for a,b in ranges for i in range((b-a)//MIN)])
        history=dict(payload=h,payload_sha256=digest(h));d['history_sha256']=history['payload_sha256'];d['structural_stop']['history_sha256']=history['payload_sha256']
    base=dict(objective_declaration=d,objective_declaration_sha256=digest(d),declared_risk_review=dict(risk_plan=q['risk']),execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
    db=sqlite3.connect(path,isolation_level=None)
    db.execute('CREATE TABLE observer_events(seq INTEGER PRIMARY KEY,bar_start TEXT,input TEXT,output TEXT,prev TEXT,row_hash TEXT)')
    prev=None
    for i,row in enumerate(rows,1):
        out=output if i==len(rows) else {};h=digest([i,row['start'],row,out,prev]);db.execute('INSERT INTO observer_events VALUES(?,?,?,?,?,?)',(i,row['start'],canonical(row),canonical(out),prev,h));prev=h
    parent=SimpleNamespace(db=db,observer=SimpleNamespace(config=config,rows=rows),head=prev,count=len(rows),halt=None,poisoned=False,_meta=lambda:(prev,len(rows),None),_recovery_history=lambda:[])
    kwargs=dict(record_id='candidate',context_packet={},plan={},selection={},htf_history=history)
    def producer(**kw):
        if kw!=dict(output=output,prefix_rows=rows,**kwargs):raise ValueError('Fixture binding mismatch')
        return deepcopy(base)
    return parent,kwargs,producer


class M1StopSQLiteTests(unittest.TestCase):
    def test_local_and_htf_roundtrip(self):
        for side in (-1,1):
            for expanded in (False,True):
                with self.subTest(side=side,expanded=expanded),TemporaryDirectory() as tmp:
                    p=Path(tmp);parent,kwargs,producer=build(p/'observer.db',side,expanded)
                    try:
                        before=(p/'observer.db').read_bytes()
                        with patch('fede_2026_m1_objective_risk_binding.review_objective_risk',side_effect=producer):
                            with M1EvidenceStore(p/'evidence.db',parent) as s:
                                row=s.save(kind='objective_risk',observer_seq=parent.count,observer_row_hash=parent.head,expected_head=None,**kwargs)
                                snapshot=s.history();data=(p/'evidence.db').read_bytes();dest=p/'sl.json'
                                report=export(store=s,row_hash=row['row_hash'],destination=dest)
                                self.assertEqual(json.loads(dest.read_bytes()),report)
                                self.assertEqual(report['observer_row_hash'],parent.head);self.assertTrue(report['persisted_record_verified'])
                                self.assertEqual(report['analysis']['after_declared_availability']['risk_distance_ticks'],6)
                                self.assertEqual(report['analysis']['observation_start_at'],(ORIGIN+(3 if expanded else 1)*MIN).isoformat())
                                self.assertFalse(report['prior_complete_sessions_used_for_stop_observation'])
                                self.assertFalse(report['stop_fill_confirmed'])
                                with self.assertRaises(FileExistsError):export(store=s,row_hash=row['row_hash'],destination=dest)
                                with self.assertRaisesRegex(ValueError,'absent'):from_store(store=s,row_hash='foreign')
                                self.assertEqual(s.history(),snapshot);self.assertEqual((p/'evidence.db').read_bytes(),data)
                            with M1EvidenceStore(p/'evidence.db',parent) as s:
                                self.assertEqual(from_store(store=s,row_hash=row['row_hash']),report)
                                s.db.execute("UPDATE evidence SET result='{}'")
                                s.db.commit()
                                with self.assertRaisesRegex(ValueError,'chain mismatch'):from_store(store=s,row_hash=row['row_hash'])
                        self.assertEqual((p/'observer.db').read_bytes(),before)
                    finally:parent.db.close()

    def test_observer_chain_tamper_and_recovery(self):
        with TemporaryDirectory() as tmp:
            p=Path(tmp);parent,kwargs,producer=build(p/'observer.db',1,False)
            try:
                with patch('fede_2026_m1_objective_risk_binding.review_objective_risk',side_effect=producer):
                    with M1EvidenceStore(p/'evidence.db',parent) as s:
                        row=s.save(kind='objective_risk',observer_seq=parent.count,observer_row_hash=parent.head,expected_head=None,**kwargs)
                        parent._recovery_history=lambda:[dict(payload=dict(first_seq=parent.count,last_seq=parent.count))]
                        with self.assertRaisesRegex(ValueError,'Recovered observation'):from_store(store=s,row_hash=row['row_hash'])
                        parent._recovery_history=lambda:[]
                        parent.db.execute("UPDATE observer_events SET output='{}' WHERE seq=?",(parent.count,))
                        with self.assertRaisesRegex(ValueError,'anchor chain changed'):from_store(store=s,row_hash=row['row_hash'])
            finally:parent.db.close()

if __name__=='__main__':unittest.main()
