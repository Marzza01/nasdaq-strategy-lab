"""Native hidden-window synthetic attachment and preview smoke."""
import tkinter as tk
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from fede_local_chart_assets import ChartAssets
from fede_local_chart_journal_ui import ChartJournalUI,ChartOpportunityUI,refs
from fede_local_journal_store import JournalStore,encode
from fede_local_opportunity_store import OpportunityStore,verified_payload
from test_fede_local_chart_assets import png
from test_fede_historical_journal_review import fixture as journal
from test_fede_day33_opportunity_review import fixture as opp

def main():
    with TemporaryDirectory() as tmp:
        p=Path(tmp);source=p/"chart.png";source.write_bytes(png())
        assets=ChartAssets(p/"assets")
        for cls,store,raw,field,group in (
            (ChartJournalUI,JournalStore,encode(journal()),"before_chart_refs",None),
            (ChartOpportunityUI,OpportunityStore,verified_payload(opp())[0],"after_chart_refs","5m")):
            with store(p/(cls.__name__+".sqlite3")) as db:
                root=tk.Tk();root.withdraw()
                try:
                    ui=cls(root,db,assets)
                    if cls is ChartJournalUI:
                        ui.vars["day"].set(raw["day"]);ui.vars["session"].set(raw["session"])
                    else:
                        ui.vars["origin"].set(raw["origin"]["value"]);ui.vars["opportunity_id"].set(raw["opportunity_id"])
                    ui._open();ui.populate(raw)
                    scope=ui.chart_scope();w=ui.chart_widget(field);before=ui.get(w)
                    with patch("fede_local_chart_journal_ui.filedialog.askopenfilename",return_value=str(source)):
                        with patch("fede_local_chart_journal_ui.messagebox.askyesno",return_value=False):
                            ui.attach(field,group)
                            assert ui.get(w)==before and not (assets.root/scope).exists()
                        with patch("fede_local_chart_journal_ui.messagebox.askyesno",return_value=True):
                            ui.attach(field,group)
                    reference=refs(ui.get(w),group)[-1]
                    assert reference.startswith("local-chart:"+scope+":")
                    win=ui.preview_reference(scope,reference);win.withdraw()
                    root.update_idletasks()
                    assert win._chart_images["image"].width()==2
                    win.destroy()
                    try:ui.preview_reference("personal_report",reference)
                    except ValueError:pass
                    else:raise AssertionError("Cross-origin preview accepted")
                    assert ui.dirty()
                    if cls is ChartJournalUI:assert ui.vars["evidence_ref"].get()==""
                    else:assert ui.fields[field][1].get()==ui.fields[field][2].get()==""
                finally:root.destroy()
    print("Native PNG attachment/preview smoke PASS",tk.TkVersion,flush=True)

if __name__=="__main__":main()
