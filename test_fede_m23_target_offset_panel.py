"""Tk panel acceptance with real widgets and simulated dossier producers."""
import json
import unittest
import tkinter as tk
from tkinter import ttk
from contextlib import nullcontext
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock,patch
from fede_m2_dossier_panel import M2Panel,M3Panel
from test_fede_m23_target_offset_review import fixture,seal


class Host:
    def __init__(self,root):
        self.root=root;self.tabs=ttk.Notebook(root);self.tabs.pack()
        self.errors=[];self.result=None
    def text_panel(self,page,readonly=True):
        w=tk.Text(page,state="disabled");w.pack();return w
    def put(self,w,text):
        w.configure(state="normal");w.delete("1.0","end");w.insert("1.0",text);w.configure(state="disabled")
    def attempt(self,fn):
        try:self.result=fn()
        except Exception as exc:self.errors.append(exc)


def button(root,text):
    for child in root.winfo_children():
        if isinstance(child,ttk.Button) and child.cget("text")==text:return child
        found=button(child,text)
        if found is not None:return found
    return None


class OffsetPanelTests(unittest.TestCase):
    def setUp(self):
        try:root=tk.Tk()
        except tk.TclError as exc:self.skipTest(str(exc))
        self.addCleanup(root.destroy);root.withdraw();self.host=Host(root)
        folder=TemporaryDirectory();self.addCleanup(folder.cleanup);self.folder=Path(folder.name)
        self.panels={};self.producers={};self.stores={}
        for panel_type in (M2Panel,M3Panel):
            panel=panel_type(self.host);model=panel.model;self.panels[model]=panel
            panel.path=self.folder/(model+".db");panel.box.configure(values=(model+"-old",model+"-row"));panel.choice.set(model+"-row")
            store=object();self.stores[model]=store;panel.store_type=Mock(return_value=nullcontext(store))
            def reproduce(*,store,row_hash,model=model):
                if row_hash!=model+"-row":raise ValueError("Dossier absent")
                a=fixture(model,-1,2,native=model=="M3")
                a.update(evidence_row_hash=row_hash,dossier_id=model+"-case",dossier_revision=2,persisted_record_verified=True)
                return seal(a)
            p=patch(f"fede_{model.lower()}_objective_path_attachment.from_store",side_effect=reproduce)
            self.producers[model]=p.start();self.addCleanup(p.stop)
    def click(self,panel,label):
        b=button(panel.output.master,label);self.assertIsNotNone(b);b.invoke()
        self.host.root.update_idletasks()
    def test_preview_and_model_routing(self):
        for model,panel in self.panels.items():
            with self.subTest(model=model):
                self.click(panel,"Comparar TP")
                self.assertFalse(self.host.errors)
                r=json.loads(panel.output.get("1.0","end"));self.assertEqual(r,self.host.result)
                self.assertEqual(r["model"],model);self.assertFalse(r["execution_authorized"])
                self.producers[model].assert_called_once_with(store=self.stores[model],row_hash=model+"-row")
                panel.choice.set(model+"-old");self.click(panel,"Comparar TP")
                self.assertIsInstance(self.host.errors.pop(),ValueError)
                self.assertEqual(panel.output.get("1.0","end").strip(),"")
    def test_export_cancel_overwrite_and_changed_selection(self):
        for model,panel in self.panels.items():
            with self.subTest(model=model):
                path=self.folder/(model+".json")
                with patch("fede_m2_dossier_panel.filedialog.asksaveasfilename",return_value=str(path)):
                    self.click(panel,"Exportar comparacion TP");self.assertFalse(self.host.errors)
                    self.assertEqual(json.loads(path.read_bytes()),self.host.result)
                    before=path.read_bytes();self.click(panel,"Exportar comparacion TP")
                    self.assertIsInstance(self.host.errors.pop(),FileExistsError);self.assertEqual(path.read_bytes(),before)
                producer=self.producers[model];producer.reset_mock()
                with patch("fede_m2_dossier_panel.filedialog.asksaveasfilename",return_value=""):
                    self.click(panel,"Exportar comparacion TP");producer.assert_not_called()
                def changed(**kwargs):
                    panel.choice.set(model+"-old");return str(path.with_suffix(".new"))
                with patch("fede_m2_dossier_panel.filedialog.asksaveasfilename",side_effect=changed):
                    self.click(panel,"Exportar comparacion TP")
                self.assertIsInstance(self.host.errors.pop(),ValueError);producer.assert_not_called()
                self.assertFalse(path.with_suffix(".new").exists())
    def test_no_selection_or_database(self):
        for model,panel in self.panels.items():
            panel.choice.set("");self.click(panel,"Comparar TP")
            self.assertIsInstance(self.host.errors.pop(),ValueError)
            panel.path=None;self.click(panel,"Exportar comparacion TP")
            self.assertIsInstance(self.host.errors.pop(),ValueError)
            self.producers[model].assert_not_called()


if __name__=="__main__":unittest.main()
