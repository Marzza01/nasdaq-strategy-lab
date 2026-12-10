"""Native Tk smoke, using temporary synthetic databases only."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import tkinter as tk
from fede_local_journal_review_ui import ReviewJournalUI
from fede_local_chart_assets import ChartAssets
from fede_local_journal_store import JournalStore
from fede_local_opportunity_store import OpportunityStore
from test_fede_historical_journal_review import fixture as jf
from test_fede_day33_opportunity_review import fixture as of,ev

def main():
    with TemporaryDirectory() as tmp:
        p=Path(tmp)
        with JournalStore(p/"j.db") as j,OpportunityStore(p/"o.db") as o:
            a=jf();a["context"]["mistake_tags"]=["fixture-tag"];j.save(record=a,expected_revision=0)
            b=of();b.update(day=a["day"],as_of=a["as_of"],disposition=ev("ideal_counterfactual"))
            o.save(record=b,expected_revision=0)
            before=j.list_records();ob=o.list_records(origin="simulation")
            root=tk.Tk();root.withdraw()
            try:
                ui=ReviewJournalUI(root,j,ChartAssets(p/"assets"),o)
                root.update_idletasks()
                assert len(ui.tabs.tabs())==6
                ui.error_vars["start"].set(a["day"].isoformat());ui.error_vars["end"].set(a["day"].isoformat())
                ui.run_errors()
                assert len(ui.error_tree.get_children())==1
                assert "fixture-tag" in ui.get(ui.error_detail)
                ui.refresh_actuals();ui.compare_vars["actual"].set(next(iter(ui.actuals)));ui.refresh_ideals()
                ui.compare_vars["ideal"].set(next(iter(ui.ideals)));ui.compare_vars["reason"].set("manual");ui.compare_vars["evidence"].set("fixture")
                r=ui.run_comparison();assert r["payload"]["actual_supplied"]["closed_net_usd"]==10
                assert r["payload"]["ideal_counterfactual"]["pnl_usd"] is None
                link=p/"link.json"
                with patch("fede_local_journal_review_ui.filedialog.asksaveasfilename",return_value=str(link)):ui.export_link()
                ui.compare_vars["reason"].set("changed");assert ui.last_comparison is None
                with patch("fede_local_journal_review_ui.filedialog.askopenfilename",return_value=str(link)):ui.open_link()
                assert ui.last_comparison["payload"]["link"]==r["payload"]["link"]
                assert before==j.list_records() and ob==o.list_records(origin="simulation")
                assert "Graficos locales" in root.nametowidget(root.cget("menu")).entrycget(1,"label")
                print("Native review tabs smoke PASS",tk.TkVersion,flush=True)
            finally:root.destroy()
if __name__=="__main__":main()
