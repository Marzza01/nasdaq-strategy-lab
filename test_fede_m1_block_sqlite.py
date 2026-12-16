"""Real M1 evidence SQLite and block geometry; synthetic observer/core/bias adapters."""
import json
import sqlite3
import unittest
from contextlib import ExitStack, contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch
from fede_2026_bound_context_review import digest
from fede_live_observer_store import canonical
from fede_m1_evidence_store import M1EvidenceStore
from fede_m1_integrated_review import review, export
from fede_structure_liquidity_poi_tool import from_observer
from fede_block_geometry_tool import block_at
from test_fede_block_selection_replay import fixture, ORIGIN, MIN


@contextmanager
def scenario(root, tf, side):
    bars, _, pivot_id = fixture(tf, side)
    cut = ORIGIN+len(bars)*MIN
    cfg = {'fixture':'synthetic'}
    identity = dict(side=side,cut=cut.isoformat(),config_sha256=digest(cfg),cadence=60)
    record_id = digest(identity)
    rows=[]
    for b in bars:
        for j in (0,1):
            t=b['timestamp']+j*MIN/2
            rows.append(dict(start=t.isoformat(),received_at=(t+MIN/2).isoformat(),feed_id='fixture',contract='MNQU2026',**{k+'_ticks':int(b[k]*4) for k in ('open','high','low','close')}))
    payload=dict(cut=cut.isoformat(),received_at=cut.isoformat(),prefix_sha256=digest(rows),config_sha256=digest(cfg),input_kind='synthetic_test',observations=[dict(cadence=60,completed_bars=len(bars),candidate_geometry=[dict(record_id=record_id,identity=identity)])])
    output=dict(payload=payload,payload_sha256=digest(payload))
    core=dict(record_id=record_id,observer_payload_sha256=output['payload_sha256'],decision_cut=cut.isoformat(),source_conditions={'source_rule':None})
    db=sqlite3.connect(root/'observer.db',isolation_level=None)
    try:
        db.execute('CREATE TABLE observer_events(seq INTEGER PRIMARY KEY,bar_start TEXT,input TEXT,output TEXT,prev TEXT,row_hash TEXT)')
        prev=None
        for i,row in enumerate(rows,1):
            out=output if i==len(rows) else {};h=digest([i,row['start'],row,out,prev])
            db.execute('INSERT INTO observer_events VALUES(?,?,?,?,?,?)',(i,row['start'],canonical(row),canonical(out),prev,h));prev=h
        parent=SimpleNamespace(db=db,observer=SimpleNamespace(config=cfg,rows=rows),head=prev,count=len(rows),halt=None,poisoned=False,_meta=lambda:(prev,len(rows),None),_recovery_history=lambda:[])
        args=dict(output=output,prefix_rows=rows,record_id=record_id,block_pivot_id=pivot_id,block_selection_at=ORIGIN+5*tf*MIN)
        def core_review(out,*,prefix_rows,**kw):
            if out!=output or prefix_rows!=rows:raise ValueError('Fixture binding mismatch')
            return [core]
        with ExitStack() as stack:
            stack.enter_context(patch('fede_m1_integrated_review.observer_m1_review',side_effect=core_review))
            stack.enter_context(patch('fede_m1_integrated_review.bias_local',side_effect=lambda **kw:dict(payload=dict(inventory_sha256=kw['output']['payload_sha256']))))
            stack.enter_context(patch('fede_m1_integrated_review.abstention',side_effect=lambda **kw:dict(cut=cut.isoformat(),source_condition_states=core['source_conditions'])))
            yield parent,args,bars
    finally:db.close()


def save(s,parent,args,head):
    return s.save(kind='integrated_review',observer_seq=parent.count,observer_row_hash=parent.head,expected_head=head,**{k:v for k,v in args.items() if k not in ('output','prefix_rows')})


class BlockSQLiteTests(unittest.TestCase):
    def test_roundtrip_and_distinct_selection(self):
        for tf in (1,5,15):
            for side in (-1,1):
                with self.subTest(tf=tf,side=side),TemporaryDirectory() as tmp:
                    p=Path(tmp)
                    with scenario(p,tf,side) as (parent,args,bars):
                        parent_bytes=(p/'observer.db').read_bytes()
                        inv=from_observer(output=args['output'],prefix_rows=args['prefix_rows'],record_id=args['record_id'])
                        expected=block_at(output=inv,bars=bars,pivot_id=args['block_pivot_id'],selection_at=args['block_selection_at'])
                        with M1EvidenceStore(p/'evidence.db',parent) as s:
                            a=save(s,parent,args,None)
                            self.assertEqual(a['result']['sections']['block_selection_replay'],expected)
                            self.assertEqual(a['result']['section_sha256']['block_selection_replay'],digest(expected))
                            self.assertEqual(a['result'],review(**args))
                            later=dict(args,block_selection_at=ORIGIN+6*tf*MIN)
                            b=save(s,parent,later,a['row_hash'])
                            self.assertNotEqual(a['row_hash'],b['row_hash'])
                            self.assertEqual(a['result']['sections']['block_geometry'],b['result']['sections']['block_geometry'])
                            self.assertFalse(b['result']['execution_authorized'])
                            snapshot=s.history();raw=(p/'evidence.db').read_bytes()
                            dest=p/'block.json';report=export(dest,**args)
                            self.assertEqual(json.loads(dest.read_bytes()),a['result']);self.assertEqual(report,a['result'])
                            with self.assertRaises(FileExistsError):export(dest,**args)
                            with self.assertRaises(ValueError):save(s,parent,dict(args,block_selection_at=ORIGIN+4*tf*MIN),b['row_hash'])
                            self.assertEqual(s.history(),snapshot);self.assertEqual((p/'evidence.db').read_bytes(),raw)
                        with M1EvidenceStore(p/'evidence.db',parent) as s:
                            self.assertEqual(s.history(),snapshot)
                            s.db.execute("UPDATE evidence SET result='{}' WHERE seq=2")
                            with self.assertRaisesRegex(ValueError,'chain mismatch'):s.history()
                        self.assertEqual((p/'observer.db').read_bytes(),parent_bytes)

    def test_recovered_or_changed_observer_rejected(self):
        with TemporaryDirectory() as tmp:
            p=Path(tmp)
            with scenario(p,1,1) as (parent,args,_):
                with M1EvidenceStore(p/'evidence.db',parent) as s:
                    save(s,parent,args,None)
                    parent._recovery_history=lambda:[dict(payload=dict(first_seq=parent.count,last_seq=parent.count))]
                    with self.assertRaisesRegex(ValueError,'Recovered observation'):s.history()
                    parent._recovery_history=lambda:[]
                    parent.db.execute("UPDATE observer_events SET output='{}' WHERE seq=?",(parent.count,))
                    with self.assertRaisesRegex(ValueError,'anchor chain changed'):s.history()


if __name__=='__main__':unittest.main()
