"""Native Tk smoke; hidden window and temporary synthetic DB only."""
import tkinter as tk
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from fede_local_opportunity_ui import OpportunityUI
from fede_local_opportunity_store import OpportunityStore,verified_payload
from test_fede_day33_opportunity_review import fixture

def main():
    with TemporaryDirectory() as tmp,OpportunityStore(Path(tmp)/"temp.sqlite3") as db:
        root=tk.Tk();root.withdraw()
        try:
            ui=OpportunityUI(root,db);root.update_idletasks()
            raw=verified_payload(fixture())[0]
            ui.vars["origin"].set("simulation");ui.vars["opportunity_id"].set("synthetic-1")
            ui._open();ui.populate(raw)
            assert len(ui.tabs.tabs())==4 and len(ui.fields)==18
            with patch("fede_local_opportunity_ui.messagebox.showerror",side_effect=AssertionError("Unexpected UI error")):
                ui.preview();assert db.list_records(origin="simulation")==[]
                with patch("fede_local_opportunity_ui.messagebox.askyesno",return_value=False):
                    ui.save();assert db.list_records(origin="simulation")==[]
                with patch("fede_local_opportunity_ui.messagebox.askyesno",return_value=True):
                    ui.save();assert len(db.list_records(origin="simulation"))==1
                    ui.vars["filter_origin"].set("simulation");ui.refresh()
                    assert len(ui.tree.get_children())==1
                    ui.vars["filter_origin"].set("personal_report")
                    assert not ui.tree.get_children()
                    ui.refresh();assert not ui.tree.get_children()
                    ui.show_history();assert '"revision": 1' in ui.get(ui.output)
                    w,at,ref=ui.fields["grade"];ui.put(w,"B")
                    assert ui.dirty();ui.vars["revision_reason"].set("smoke correction")
                    ui.save();assert db.list_records(origin="simulation")[0]["revision"]==2
                    assert not ui.dirty()
            root.update_idletasks()
            print("Native Tk opportunity smoke PASS",tk.TkVersion,flush=True)
        finally:root.destroy()

if __name__=="__main__":main()
