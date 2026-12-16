"""Real Tk controls for saved BE routing, with a simulated partial journal."""
import json
import tkinter as tk
from tkinter import ttk
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from contextlib import nullcontext
from types import SimpleNamespace
from unittest.mock import Mock,patch
from fede_integrated_journal_ui import IntegratedJournalUI
from fede_partial_journal_store import PartialJournal
from fede_partial_entry_review import review as account
from test_fede_partial_entry_review import fixture


class PartialBEPanelTests(unittest.TestCase):
    def setUp(self):
        try:root=tk.Tk()
        except tk.TclError as exc:self.skipTest(str(exc))
        self.addCleanup(root.destroy);root.withdraw()
        tmp=TemporaryDirectory();self.addCleanup(tmp.cleanup);self.path=Path(tmp.name)
        q=fixture();raw=json.loads(json.dumps(dict(q,trade_id="trade",order_id="order",parent_row_hash="parent",day="2026-10-01"),default=lambda x:x.isoformat()))
        self.row=dict(revision=1,row_hash="row",input=raw,review=dict(fill_review=account(**q)))
        self.j=Mock(spec=PartialJournal);self.j.transaction.return_value=nullcontext()
        self.j._history.return_value=[self.row];self.j.parent.return_value=dict(row_hash="parent",review=dict(reported_status="unresolved"))
        for name in ("partial.db","legacy.db"):(self.path/name).touch()
        self.errors=[];self.result=None
        self.ui=SimpleNamespace(root=root,partial_record=None,partial_rows={"trade":self.row},partial_choice=tk.StringVar(root,value="trade"),
            companion_path=self.path/"partial.db",legacy_path=self.path/"legacy.db",companion=Mock(return_value=nullcontext(self.j)),
            partial_summary=ttk.Label(root),partial_text=tk.Text(root),put=self.put,attempt=self.attempt)
        for name in ("partial_be_selection","show_partial_break_even","export_partial_break_even"):
            setattr(self.ui,name,getattr(IntegratedJournalUI,name).__get__(self.ui))
        IntegratedJournalUI.add_partial_be_actions(self.ui,root)
        self.buttons={b.cget("text"):b for f in root.winfo_children() if isinstance(f,ttk.Frame) for b in f.winfo_children() if isinstance(b,ttk.Button)}

    def put(self,w,text):
        w.delete("1.0","end");w.insert("1.0",text)
    def attempt(self,fn):
        try:self.result=fn()
        except Exception as exc:self.errors.append(exc)
    def click(self,label):
        self.buttons[label].invoke();self.ui.root.update_idletasks()
    def test_preview_and_stale_revision(self):
        self.click("Comparar Break Even");self.assertFalse(self.errors)
        r=json.loads(self.ui.partial_text.get("1.0","end"))
        self.assertEqual(r,self.result);self.assertEqual(r["comparison"]["weighted_entry_ticks_exact"],"404")
        self.assertIsNone(r["current_broker_stop_ticks"]);self.assertFalse(r["execution_authorized"])
        self.j._history.return_value=[self.row,dict(self.row,row_hash="new")]
        self.click("Comparar Break Even");self.assertRegex(str(self.errors.pop()),"stale")
        self.assertEqual(self.ui.partial_text.get("1.0","end").strip(),"")
        self.assertIn("Sin comparacion",self.ui.partial_summary.cget("text"))
        self.j.save.assert_not_called()
    def test_export_and_selection_guard(self):
        target=self.path/"be.json"
        with patch("fede_integrated_journal_ui.filedialog.asksaveasfilename",return_value=str(target)):
            self.click("Exportar Break Even");self.assertFalse(self.errors)
            self.assertEqual(json.loads(target.read_bytes()),self.result)
            before=target.read_bytes();self.click("Exportar Break Even")
            self.assertIsInstance(self.errors.pop(),FileExistsError);self.assertEqual(target.read_bytes(),before)
        self.ui.companion.reset_mock()
        with patch("fede_integrated_journal_ui.filedialog.asksaveasfilename",return_value=""):
            self.click("Exportar Break Even");self.ui.companion.assert_not_called()
        def changed(**kw):
            self.ui.partial_rows["trade"]=dict(self.row,row_hash="new");return str(target.with_suffix(".new"))
        with patch("fede_integrated_journal_ui.filedialog.asksaveasfilename",side_effect=changed):
            self.click("Exportar Break Even")
        self.assertRegex(str(self.errors.pop()),"seleccion cambio");self.ui.companion.assert_not_called()
        self.assertFalse(target.with_suffix(".new").exists())
    def test_draft_and_missing_database(self):
        self.ui.partial_record={"draft":True};self.put(self.ui.partial_text,"borrador")
        self.click("Comparar Break Even");self.assertRegex(str(self.errors.pop()),"borrador")
        self.assertEqual(self.ui.partial_text.get("1.0","end").strip(),"borrador")
        self.click("Exportar Break Even");self.assertRegex(str(self.errors.pop()),"borrador")
        self.ui.partial_record=None;self.ui.companion_path.unlink()
        self.click("Comparar Break Even");self.assertRegex(str(self.errors.pop()),"Seleccione")
        self.ui.companion.assert_not_called()


if __name__=="__main__":unittest.main()
