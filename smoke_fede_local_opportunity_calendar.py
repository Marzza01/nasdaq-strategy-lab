"""Opt-in native Tk calendar smoke: synthetic records and hidden window."""
import tkinter as tk
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from fede_local_opportunity_calendar import CalendarOpportunityUI
from fede_local_opportunity_store import OpportunityStore
from fede_local_chart_assets import ChartAssets
from test_fede_day33_opportunity_review import fixture,ev

def main():
    with TemporaryDirectory() as tmp,OpportunityStore(Path(tmp)/"test.sqlite3") as db:
        q=fixture();db.save(record=q,expected_revision=0)
        q["opportunity_id"]="second";db.save(record=q,expected_revision=0)
        q["origin"]=ev("personal_report");db.save(record=q,expected_revision=0)
        root=tk.Tk();root.withdraw()
        try:
            ui=CalendarOpportunityUI(root,db,ChartAssets(Path(tmp)/"assets"))
            root.update_idletasks()
            assert len(ui.tabs.tabs())==5
            ui.cal_vars["origin"].set("simulation");ui.cal_vars["year"].set("2025");ui.cal_vars["month"].set("3")
            ui.refresh_calendar();assert ui.cal_data["record_count"]==2
            ui.select_day(11);assert len(ui.cal_tree.get_children())==0
            ui.select_day(10);assert len(ui.cal_tree.get_children())==2
            ui.cal_tree.selection_set(ui.cal_tree.get_children()[0])
            ui.open_calendar_selected();assert ui.editor.loaded_key[0]=="simulation"
            ui.put(ui.fields["grade"][0],"B")
            assert ui.dirty()
            ui.cal_tree.selection_set(ui.cal_tree.get_children()[-1])
            prior=ui.editor.loaded_key
            with patch("fede_local_opportunity_ui.messagebox.askyesno",return_value=False):ui.open_calendar_selected()
            assert ui.editor.loaded_key==prior and ui.dirty()
            ui.cal_vars["origin"].set("personal_report")
            assert ui.cal_data is None and not ui.cal_tree.get_children()
            ui.refresh_calendar();assert ui.cal_data["record_count"]==1
            ui.shift(-1);assert ui.cal_data["month"]==2 and ui.cal_data["record_count"]==0
            root.update_idletasks()
            print("Native opportunity calendar smoke PASS",tk.TkVersion,flush=True)
        finally:root.destroy()
if __name__=="__main__":main()
