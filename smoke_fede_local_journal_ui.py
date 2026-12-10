"""Opt-in native Tk smoke using temporary synthetic records only."""
import tkinter as tk
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from fede_local_journal_ui import JournalUI,pretty
from fede_local_journal_store import JournalStore,encode
from test_fede_historical_journal_review import fixture

def main():
    with TemporaryDirectory() as tmp:
        with JournalStore(Path(tmp)/"smoke.sqlite3") as db:
            root=tk.Tk();root.withdraw()
            try:
                ui=JournalUI(root,db);root.update_idletasks()
                raw=encode(fixture())
                ui.vars["day"].set(raw["day"]);ui.vars["session"].set(raw["session"])
                ui._open();ui.populate(raw)
                assert len(ui.tabs.tabs())==4
                with patch("fede_local_journal_ui.messagebox.showerror",side_effect=AssertionError("Unexpected error")):
                    ui.preview();assert not db.list_records()
                    with patch("fede_local_journal_ui.messagebox.askyesno",return_value=False):
                        ui.save();assert not db.list_records()
                    with patch("fede_local_journal_ui.messagebox.askyesno",return_value=True):
                        ui.save();assert len(db.list_records())==1
                        ui.refresh();assert len(ui.tree.get_children())==1
                        ui.show_history();assert '"revision": 1' in ui.get(ui.output)
                        ui.put(ui.context["analysis_notes"],"corrected")
                        assert ui.dirty()
                        ui.vars["revision_reason"].set("smoke correction")
                        ui.save();assert db.list_records()[0]["revision"]==2
                        assert not ui.dirty()
                root.update_idletasks()
                print("Native Tk smoke PASS",tk.TkVersion,"four tabs, preview, cancel, save, list, history, correction")
            finally:root.destroy()

if __name__=="__main__":main()
