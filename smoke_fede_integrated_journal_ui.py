"""Native Tk smoke with synthetic records and actual backup/restore."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from datetime import timedelta
import tkinter as tk
from fede_integrated_journal_ui import IntegratedJournalUI,ChartAssets
from fede_local_journal_store import JournalStore,canonical,encode
from fede_local_opportunity_store import OpportunityStore
from fede_joint_journal_backup import inspect
from fede_2026_source_schedule import NY
from test_fede_partial_entry_review import fixture,event
def main():
    with TemporaryDirectory() as tmp:
        p=Path(tmp);old=p/"j.db";comp=p/"partial.db";assets=p/"assets"
        with JournalStore(old) as j,OpportunityStore(p/"o.db") as o:
            q=fixture();day=q["as_of"].astimezone(NY).date()
            a=j.save(record=dict(day=day,session="NY_AM",as_of=q["as_of"],status="unresolved",reason=None,context={},trades=[],evidence_ref="fixture"),expected_revision=0)
            record=dict(**q,day=day,session="NY_AM",trade_id="partial-1",order_id="order-1",parent_revision=1,parent_row_hash=a["row_hash"],evidence_ref="fixture",notes=None)
            f=p/"input.json";f.write_text(canonical(encode(record)),encoding="utf-8")
            root=tk.Tk();root.withdraw()
            try:
                ui=IntegratedJournalUI(root,j,ChartAssets(assets),o,companion_path=comp,legacy_path=old,assets_path=assets)
                root.update_idletasks();assert len(ui.tabs.tabs())==7
                ui.refresh_partial();assert not comp.exists()
                ui.load_partial(f);assert ui.save_partial()["revision"]==1
                record["events"].append(event(5,"exit",104,1));record["as_of"]+=timedelta(seconds=1)
                f.write_text(canonical(encode(record)),encoding="utf-8")
                ui.load_partial(f);ui.partial_reason.set("additional fill");assert ui.save_partial()["revision"]==2
                assert len(ui.show_history())==2
                archive=p/"joint.zip"
                with patch("fede_integrated_journal_ui.filedialog.asksaveasfilename",return_value=str(archive)):m=ui.backup_joint()
                with patch("fede_integrated_journal_ui.filedialog.askopenfilename",return_value=str(archive)):assert ui.verify_joint()==m
                with patch("fede_integrated_journal_ui.filedialog.askopenfilename",return_value=str(archive)),patch("fede_integrated_journal_ui.filedialog.askdirectory",return_value=str(p)),patch("tkinter.simpledialog.askstring",return_value="restored"):assert ui.restore_joint()==m
                assert inspect(old,comp)==inspect(p/"restored/journal.sqlite3",p/"restored/partial.sqlite3")
                assert j.list_records()==[a]
                print("Integrated native Tk smoke PASS",tk.TkVersion,flush=True)
            finally:root.destroy()
if __name__=="__main__":main()
