"""Targeted native regression of M2 diagnostics in the existing August panel."""
import tkinter as tk
from tkinter import ttk
from pathlib import Path
import json
from test_fede_august_session_m2_diagnostic504 import DiagnosticTests
from fede_august_session_panel423 import AugustSessionPanel
from fede_local_journal_store import canonical
from fede_m2_dossier417 import M2Store
from copy import deepcopy
class Host:
    def __init__(self,root):
        self.root=root;self.tabs=ttk.Notebook(root);self.tabs.pack()
    def attempt(self,f):return f()
    def text_panel(self,page,readonly=True):
        t=tk.Text(page);t.pack()
        return t
    def put(self,t,s):
        t.delete('1.0','end');t.insert('1.0',s)
def main():
    fixture=DiagnosticTests();fixture.setUp();root=tk.Tk();root.withdraw()
    try:
        p=fixture.p;manifest=p/'session.json';manifest.write_text(canonical(fixture.manifest),encoding='utf-8')
        panel=AugustSessionPanel(Host(root));parent=panel.load_path(manifest)
        r=panel.show_diagnostic()
        assert json.loads(panel.output.get('1.0','end'))==r
        assert r['parent_session_sha256']==parent['review_sha256']
        assert r['status']=='retrospective_association'
        before=fixture.db.read_bytes()
        dest=p/'diagnostic.json';panel.export_diagnostic_path(dest)
        assert json.loads(dest.read_text(encoding='utf-8'))==r
        assert fixture.db.read_bytes()==before
        q=deepcopy(fixture.row['request'])
        q['review']['context']['opportunities']['M1']=dict(value='no_entry',available_at=q['review']['cut'],evidence_ref='synthetic')
        with M2Store(fixture.db) as s:s.save(dict(dossier_id='a',expected_head=fixture.row['row_hash'],request=q))
        try:panel.export_diagnostic_path(p/'stale.json')
        except ValueError:pass
        else:raise AssertionError('Superseded diagnostic exported')
        assert not (p/'stale.json').exists()
        print('Native M2 diagnostic panel PASS',tk.TkVersion,flush=True)
    finally:root.destroy();fixture.doCleanups()
if __name__=='__main__':main()
