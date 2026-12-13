"""Native panel regression: flagged management actions, exports and unchanged parent rows."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import tkinter as tk
from tkinter import ttk
from fede_october_full_panel460 import FullOctoberPanel
from fede_october_full_context459 import FullContextStore
from fede_october_management_reference_audit495 import fixtures
from fede_october_diagnostic_views496 import verify,MODES
from fede_local_journal_store import canonical
class Host:
    def __init__(self,root):
        self.root=root;self.tabs=ttk.Notebook(root);self.tabs.pack()
    def attempt(self,f):return f()
    def text_panel(self,page,readonly=True):
        t=tk.Text(page);t.pack()
        if readonly:t.configure(state='disabled')
        return t
    def put(self,t,s):
        t.configure(state='normal');t.delete('1.0','end');t.insert('1.0',s);t.configure(state='disabled')
def run():
    expected={'baseline':[], 'matching_stop':[],
        'unrelated_stop_confirmation':['confirmation_not_bound_to_same_structural_selection','stop_reference_observed_after_confirmation'],
        'aliased_addition':['reference_reused_for_addition'],
        'crossed_protected_reference':['geometry_not_reproduced_at_action']}
    results=[]
    with TemporaryDirectory() as tmp:
        p=Path(tmp);root=tk.Tk();root.withdraw()
        try:
            panel=FullOctoberPanel(Host(root));db=p/'test.db';panel.load_path(db,create=True)
            head=None;rows=[]
            for name,q in fixtures():
                f=p/(name+'.json')
                f.write_text(canonical(dict(dossier_id=name,expected_head=head,request=dict(campaign=q,structure=None,second_opportunity=None))),encoding='utf-8')
                row=panel.save_path(f);head=row['row_hash'];rows.append(row)
                panel.mode.set(MODES[1]);panel.show();root.update_idletasks()
                shown=json.loads(panel.output.get('1.0','end'))
                flags=[flag for a in shown['acciones'] for flag in a['diagnostic_flags']]
                assert flags==expected[name],(name,flags)
                assert shown['acciones_con_alertas']==int(bool(flags))
                assert shown['parent_row_hash']==head
                panel.mode.set(MODES[0]);panel.show()
                risk=json.loads(panel.output.get('1.0','end'))
                assert risk['parent_row_hash']==head
                assert len(risk['conciliacion'])==len(q['management']['events'])
                dest=p/(name+'-diagnostic.json');before=db.read_bytes()
                r=panel.export_diagnostics_path(dest)
                assert verify(row,json.loads(dest.read_text(encoding='utf-8')))
                assert db.read_bytes()==before
                assert not r['execution_authorized']
                results.append(dict(scenario=name,flags=flags,events=len(risk['conciliacion']),export_verified=True,parent_bytes_unchanged=True))
            panel.choice.set(rows[0]['row_hash'])
            try:panel.export_diagnostics_path(p/'stale.json');raise AssertionError('Stale selection exported')
            except ValueError:pass
            assert not (p/'stale.json').exists()
            panel.show()
            assert json.loads(panel.output.get('1.0','end'))['parent_row_hash']==rows[0]['row_hash']
            with FullContextStore(db) as s:assert s.history()==rows
            return dict(section=497,synthetic=True,tk_version=str(tk.TkVersion),scenarios=results,stale_selection_rejected=True,original_rows_preserved=True,execution_authorized=False,trade_signals=0,live_orders=0)
        finally:root.destroy()
if __name__=='__main__':
    r=run()
    out=Path(__file__).resolve().parent/'reports/fede_october_flagged_panel_section497_2026-12-13.json'
    if out.exists():raise FileExistsError(out)
    out.write_bytes((json.dumps(r,sort_keys=True,indent=2)+'\n').encode())
    print(json.dumps(r,indent=2),flush=True)
