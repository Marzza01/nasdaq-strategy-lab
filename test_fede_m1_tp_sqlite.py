"""Scoped SQLite and declaration/report hash-domain regression; fixture producers."""
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from fede_2026_bound_context_review import digest as source_digest
from fede_local_journal_store import digest
from fede_historical_target_path_review import gap_ref, PATH_TFS
from fede_m1_evidence_store import M1EvidenceStore
from fede_m1_objective_path_attachment import from_store as attachment
from fede_m1_target_offset_review import from_store, export, review
from test_fede_m1_stop_sqlite import build, ORIGIN, MIN


class M1TPSQLiteTests(unittest.TestCase):
    def test_roundtrip_and_hash_domains(self):
        for side in (-1,1):
            for evidence in ('plain ASCII','declaración ñ / Δ'):
                with self.subTest(side=side,evidence=evidence),TemporaryDirectory() as tmp:
                    p=Path(tmp);parent,kwargs,base_producer=build(p/'observer.db',side,False)
                    def producer(**kw):
                        b=base_producer(**kw);d=b['objective_declaration'];entry=b['declared_risk_review']['risk_plan']['entry_ticks']
                        d.update(evidence_ref=evidence,roles=dict(final=dict(level_id='final',price_ticks=entry+side*10),intermediate=None,contextual_dol=None),final_tp=dict(price_ticks=entry+side*14))
                        b['objective_declaration_sha256']=source_digest(d)
                        self.assertEqual(source_digest(d)==digest(d),evidence.isascii())
                        return b
                    def project(data,cut):
                        entry=100+side*4;pool={tf:[] for tf in PATH_TFS}
                        for lo,hi in ((2,4),(10,12)):
                            a,b=sorted((entry+side*lo,entry+side*hi))
                            pool[1].append(dict(tf=1,direction=-side,lower=a/4,upper=b/4,formed=ORIGIN+3*MIN,first_touch=None,first_edge=None))
                        return 'fixture-prefix',[],pool,[gap_ref(z) for z in pool[1]]
                    try:
                        before=(p/'observer.db').read_bytes()
                        with patch('fede_2026_m1_objective_risk_binding.review_objective_risk',side_effect=producer),patch('fede_m1_objective_path_attachment.review_objective_risk',side_effect=producer),patch('fede_m1_objective_path_attachment.project',side_effect=project):
                            with M1EvidenceStore(p/'evidence.db',parent) as s:
                                row=s.save(kind='objective_risk',observer_seq=parent.count,observer_row_hash=parent.head,expected_head=None,**kwargs)
                                snapshot=s.history();data=(p/'evidence.db').read_bytes()
                                a=attachment(store=s,row_hash=row['row_hash']);r=export(store=s,row_hash=row['row_hash'],destination=p/'tp.json')
                                self.assertEqual(a['objective_declaration_sha256'],row['result']['objective_declaration_sha256'])
                                self.assertEqual(a['attachment_sha256'],digest({k:v for k,v in a.items() if k!='attachment_sha256'}))
                                self.assertEqual(r['timeframes'],review(a)['timeframes'])
                                self.assertEqual(len(r['timeframes']['1']['added']),1)
                                self.assertEqual(len(r['timeframes']['1']['unchanged']),1)
                                self.assertIsNone(r['timeframes']['15']['added'])
                                self.assertEqual(r['directional_offset_ticks'],4)
                                self.assertEqual(json.loads((p/'tp.json').read_bytes()),r)
                                self.assertFalse(r['execution_authorized'])
                                with self.assertRaises(FileExistsError):export(store=s,row_hash=row['row_hash'],destination=p/'tp.json')
                                with self.assertRaisesRegex(ValueError,'absent'):from_store(store=s,row_hash='foreign')
                                self.assertEqual(s.history(),snapshot);self.assertEqual((p/'evidence.db').read_bytes(),data)
                            with M1EvidenceStore(p/'evidence.db',parent) as s:self.assertEqual(from_store(store=s,row_hash=row['row_hash']),r)
                        self.assertEqual((p/'observer.db').read_bytes(),before)
                    finally:parent.db.close()

if __name__=='__main__':unittest.main()
