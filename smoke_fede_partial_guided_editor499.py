"""Windows native guided-fill smoke: manual fields, preview, save, stale revision."""
from pathlib import Path
from tempfile import TemporaryDirectory
import tkinter as tk
from tkinter import ttk
from fede_partial_guided_editor499 import GuidedPartialEditor,flatten
from fede_partial_journal_store import PartialJournal
from fede_local_journal_store import JournalStore,encode
from test_fede_partial_entry_review import fixture,event
from fede_2026_source_schedule import NY
from fede_integrated_journal_ui import IntegratedJournalUI
class Host:
    open_guided_partial=IntegratedJournalUI.open_guided_partial
    companion=IntegratedJournalUI.companion
    def __init__(self,root,store,p):
        self.root=root;self.store=store;self.legacy_path=p/'legacy.db';self.companion_path=p/'partial.db'
        self.partial_choice=tk.StringVar(root);self.refreshed=0
    def attempt(self,f):return f()
    def text_panel(self,page,readonly=True):
        t=tk.Text(page,height=6);t.pack(fill='both',expand=True)
        if readonly:t.configure(state='disabled')
        return t
    def put(self,t,s):
        t.configure(state='normal');t.delete('1.0','end');t.insert('1.0',s);t.configure(state='disabled')
    def refresh_partial(self):self.refreshed+=1
    def show_history(self):
        with self.companion() as j:return j.history(self.partial_choice.get())
def reject(f):
    try:f()
    except ValueError:return
    except Exception as e:
        if type(e).__name__=='ConflictError':return
        raise
    raise AssertionError('Expected rejection')
def main():
    with TemporaryDirectory() as d:
        p=Path(d);root=tk.Tk();root.withdraw()
        try:
            q=fixture();day=q['as_of'].astimezone(NY).date()
            with JournalStore(p/'legacy.db') as j:
                a=j.save(record=dict(day=day,session='NY_AM',as_of=q['as_of'],status='unresolved',reason=None,context={},trades=[],evidence_ref='fixture'),expected_revision=0)
                ui=Host(root,j,p);ed=ui.open_guided_partial()
                assert ui.open_guided_partial() is ed
                raw=encode(dict(q,day=day,session='NY_AM',trade_id='guided',order_id='guided-order',parent_revision=1,parent_row_hash=a['row_hash'],evidence_ref='fixture',notes=None))
                ed.parent_choice.set(next(iter(ed.parents)));ed.select_parent()
                for k,v in flatten(raw).items():
                    if k not in ('day','session','parent_revision','parent_row_hash'):ed.vars[k].set(v)
                for e in raw['events']:
                    for k,v in dict(e['fill'],fill_id=e['fill_id'],kind=e['kind']).items():ed.ev[k].set(str(v))
                    ed.add()
                assert len(ed.tree.get_children())==4
                reject(ed.save)
                result=ed.preview();assert result['fill_review']['payload']['remaining_contracts']==1
                assert not ui.companion_path.exists()
                ed.vars['notes'].set('manual correction');reject(ed.save)
                ed.preview();r1=ed.save();assert r1['revision']==1
                ed.existing.set('guided');ed.load_existing()
                ed.vars['trade_id'].set('another');reject(ed.preview);ed.vars['trade_id'].set('guided')
                # Editing a fill requires an explicit replace; preserve ordering.
                ed.tree.selection_set('3');ed.edit_selected();ed.ev['price'].set('103.25');ed.replace()
                ed.reason.set('correct supplied price');ed.preview();r2=ed.save();assert r2['revision']==2
                ed.existing.set('guided');ed.load_existing();ed.vars['notes'].set('draft');ed.reason.set('draft');ed.preview()
                with ui.companion() as c:
                    from fede_partial_journal_store import decode
                    r=decode(r2['input']);r['notes']='concurrent correction'
                    r3=c.save(record=r,expected_revision=2,revision_reason='concurrent correction')
                reject(ed.save)
                with ui.companion() as c:assert c.history('guided')==[r1,r2,r3]
                assert j.list_records()==[a]
                assert ui.refreshed==2
                from unittest.mock import patch
                with patch.object(ed,'confirm_discard',return_value=True):ed.new_draft()
                assert not ed.events and ed.expected.get()=='0' and ed.loaded_identity is None
                ed.window.destroy()
                print('Guided native Tk smoke PASS',tk.TkVersion,flush=True)
        finally:root.destroy()
if __name__=='__main__':main()
