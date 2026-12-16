"""Tk controls and real SQLite journal acceptance; synthetic supplied fills."""
import json
import tkinter as tk
from tkinter import ttk
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch
from fede_integrated_journal_ui import IntegratedJournalUI
from fede_partial_journal_store import PartialJournal
from fede_local_journal_store import JournalStore
from fede_saved_multi_order_risk import read_selection
from test_fede_partial_entry_review import fixture
from test_fede_mnq_multi_order_risk import order
from fede_2026_source_schedule import NY


class MultiRiskPanelTests(unittest.TestCase):
    def setUp(self):
        try:root=tk.Tk()
        except tk.TclError as exc:self.skipTest(str(exc))
        self.addCleanup(root.destroy);root.withdraw()
        tmp=TemporaryDirectory();self.addCleanup(tmp.cleanup);self.path=Path(tmp.name)
        legacy=self.path/'legacy.db';partial=self.path/'partial.db';q=fixture();cut=q['as_of']
        day=cut.astimezone(NY).date()
        with JournalStore(legacy) as j:
            parent=j.save(record=dict(day=day,session='NY_AM',as_of=cut,status='unresolved',reason=None,context={},trades=[],evidence_ref='fixture'),expected_revision=0)
        self.records=[];self.rows=[]
        with PartialJournal(partial,legacy) as j:
            for o in (order('a',1,1,3),order('b',-1,3,5)):
                record=dict(o,day=day,session='NY_AM',as_of=cut,parent_revision=1,parent_row_hash=parent['row_hash'],evidence_ref='fixture',notes=None)
                self.records.append(record);self.rows.append(j.save(record=record,expected_revision=0))
            self.before=j.inventory()
        self.packet=dict(account_scope='declared',scope_evidence_ref='fixture',as_of=cut.isoformat(),selections=[dict(trade_id=r['input']['trade_id'],row_hash=r['row_hash']) for r in self.rows])
        self.selection=self.path/'selection.json';self.selection.write_text(json.dumps(self.packet),encoding='utf-8')
        self.errors=[];self.result=None
        self.ui=SimpleNamespace(root=root,partial_record=None,companion_path=partial,legacy_path=legacy,
            companion=lambda:PartialJournal(self.ui.companion_path,self.ui.legacy_path),partial_text=tk.Text(root),partial_summary=ttk.Label(root),put=self.put,attempt=self.attempt)
        for name in ('partial_multi_risk_context','show_partial_multi_risk_catalog','choose_partial_multi_risk','show_partial_multi_risk','export_partial_multi_risk'):
            setattr(self.ui,name,getattr(IntegratedJournalUI,name).__get__(self.ui))
        IntegratedJournalUI.add_partial_multi_risk_actions(self.ui,root)
        self.buttons={b.cget('text'):b for f in root.winfo_children() if isinstance(f,ttk.Frame) for b in f.winfo_children() if isinstance(b,ttk.Button)}
    def put(self,w,text):w.delete('1.0','end');w.insert('1.0',text)
    def attempt(self,fn):
        try:self.result=fn()
        except Exception as exc:self.errors.append(exc)
    def click(self,label):self.buttons[label].invoke();self.ui.root.update_idletasks()
    def test_catalog_preview_export(self):
        before=self.ui.legacy_path.read_bytes();self.click('Catalogo riesgo multiorden');self.assertFalse(self.errors)
        self.assertEqual(self.result['groups'][0]['selections'],self.packet['selections'])
        target=self.path/'risk.json'
        with patch('fede_integrated_journal_ui.filedialog.askopenfilename',return_value=str(self.selection)),patch('fede_integrated_journal_ui.filedialog.asksaveasfilename',return_value=str(target)):
            self.click('Comparar riesgo multiorden');self.assertFalse(self.errors);r=self.result
            self.assertEqual(r['risk_review']['peak_gross_risk_lower_usd_exact'],'23/2')
            self.assertEqual(r['risk_review']['peak_gross_risk_upper_usd_exact'],'23')
            self.assertFalse(r['account_membership_authenticated']);self.assertEqual(json.loads(self.ui.partial_text.get('1.0','end')),r)
            self.click('Exportar riesgo multiorden');self.assertFalse(self.errors);self.assertEqual(json.loads(target.read_bytes()),r)
            self.click('Exportar riesgo multiorden');self.assertIsInstance(self.errors.pop(),FileExistsError)
        with self.ui.companion() as j:self.assertEqual(j.inventory(),self.before)
        self.assertEqual(self.ui.legacy_path.read_bytes(),before)
    def test_stale_and_draft_guards(self):
        with self.ui.companion() as j:j.save(record=dict(self.records[1],notes='correction'),expected_revision=1,revision_reason='notes')
        with patch('fede_integrated_journal_ui.filedialog.askopenfilename',return_value=str(self.selection)):
            self.click('Comparar riesgo multiorden');self.assertRegex(str(self.errors.pop()),'stale')
            self.assertEqual(self.ui.partial_text.get('1.0','end').strip(),'')
        self.ui.partial_record={'draft':True};self.put(self.ui.partial_text,'borrador')
        self.click('Catalogo riesgo multiorden');self.assertRegex(str(self.errors.pop()),'borrador')
        self.assertEqual(self.ui.partial_text.get('1.0','end').strip(),'borrador')
    def test_cancel_and_path_change(self):
        target=self.path/'risk.json'
        with patch('fede_integrated_journal_ui.filedialog.askopenfilename',return_value=''):
            self.click('Exportar riesgo multiorden');self.assertFalse(self.errors)
        other=self.path/'other.db';other.touch()
        def changed(**kw):self.ui.companion_path=other;return str(target)
        with patch('fede_integrated_journal_ui.filedialog.askopenfilename',return_value=str(self.selection)),patch('fede_integrated_journal_ui.filedialog.asksaveasfilename',side_effect=changed):
            self.click('Exportar riesgo multiorden');self.assertRegex(str(self.errors.pop()),'diarios cambiaron')
        self.assertFalse(target.exists())
    def test_selection_file_validation(self):
        for raw in ('{"as_of":"a","as_of":"b"}', '[]', json.dumps(dict(self.packet,as_of='2026-10-01T14:01:00')),json.dumps(dict(self.packet,account_scope=''))):
            self.selection.write_text(raw,encoding='utf-8')
            with self.assertRaises(ValueError):read_selection(self.selection)


if __name__=='__main__':unittest.main()
