"""Section 549: native Tk controls in the integrated app, synthetic dossiers only.
Run explicitly in a graphical session; no display or user data is assumed.
"""
import json
import unittest
from unittest.mock import patch
import tkinter as tk
from fede_integrated_journal_ui import IntegratedJournalUI,ChartAssets
from fede_local_journal_store import JournalStore
from fede_local_opportunity_store import OpportunityStore
import test_fede_session_poi_projection as fixture

class NativePanelTests(unittest.TestCase):
    def test_native_buttons_layout_export_and_stale_state(self):
        f=fixture.SessionPOITests();self.addCleanup(f.doCleanups)
        rootdir,manifest,path,config,hashes=f.session_fixture()
        with JournalStore(rootdir/"native-journal.db") as j,OpportunityStore(rootdir/"native-opp.db") as o:
            root=tk.Tk();root.withdraw()
            try:
                ui=IntegratedJournalUI(root,j,ChartAssets(rootdir/"assets"),o,
                    companion_path=rootdir/"partial.db",legacy_path=rootdir/"native-journal.db",
                    assets_path=rootdir/"assets")
                panel=ui.august_session_panel
                root.geometry("760x560")
                ui.tabs.select(panel.page)
                root.deiconify();root.update()
                self.assertTrue(panel.page.winfo_ismapped())
                self.assertEqual(len(panel.buttons),14)
                for label,b in panel.buttons.items():
                    self.assertTrue(b.winfo_ismapped(),label)
                    self.assertLessEqual(b.winfo_x()+b.winfo_width(),b.master.winfo_width(),label)
                    self.assertGreaterEqual(b.winfo_width(),b.winfo_reqwidth(),label)
                    self.assertEqual(b.instate(["disabled"]),label!="Importar solicitud",label)
                self.assertEqual(str(panel.output.cget("state")),"disabled")
                def invoke(label):
                    panel.buttons[label].invoke();root.update_idletasks()
                with patch("fede_august_session_panel423.filedialog.askopenfilename",return_value=str(path)):
                    invoke("Importar solicitud")
                self.assertIsNotNone(panel.result)
                r=panel.result
                shown=json.loads(ui.get(panel.output))
                self.assertEqual(shown["market_consistency"],r["market_consistency"])
                self.assertFalse(shown["comparison_ready"])
                self.assertFalse(shown["execution_authorized"])
                self.assertTrue(all(x["contract_status"]=="match" for x in shown["market_consistency"]["pairs"]))
                self.assertTrue(all(x["volume"]["60"]["status"]=="conflict" for x in shown["market_consistency"]["pairs"]))
                for model,h in hashes.items():self.assertEqual(shown["models"][model]["poi_selection"]["review_sha256"],h)
                for label,b in panel.buttons.items():
                    self.assertEqual(b.instate(["disabled"]),label.startswith("Exportar IFVG") or label=="Exportar recorridos",label)
                invoke("Recorridos FVG")
                paths=panel.path_diagnostic
                self.assertEqual(json.loads(ui.get(panel.output)),paths)
                self.assertEqual(paths["parent_session_sha256"],r["review_sha256"])
                self.assertEqual(paths["session_blockers"],r["blockers"])
                self.assertFalse(paths["comparison_ready"])
                self.assertFalse(paths["comparable_path_counts_across_models"])
                for model,c in paths["cases"].items():
                    self.assertEqual(c["row_hash"],r["cases"][model]["row_hash"])
                    self.assertEqual(c["status"],"geometry_only")
                    self.assertFalse(c["attachment"]["execution_authorized"])
                self.assertFalse(paths["cases"]["M3"]["attachment"]["native_30s_available"])
                self.assertFalse(panel.buttons["Exportar recorridos"].instate(["disabled"]))
                pdest=rootdir/"native-paths.json"
                with patch("fede_august_session_panel423.filedialog.asksaveasfilename",return_value=str(pdest)):
                    invoke("Exportar recorridos")
                self.assertEqual(json.loads(pdest.read_text(encoding="utf-8")),paths)
                with patch("fede_august_session_panel423.filedialog.asksaveasfilename",return_value=str(pdest)),patch("tkinter.messagebox.showerror") as error:
                    invoke("Exportar recorridos");error.assert_called_once()
                self.assertEqual(panel.path_diagnostic,paths)
                invoke("Detalle");self.assertEqual(json.loads(ui.get(panel.output)),r)
                invoke("Resumen");self.assertEqual(json.loads(ui.get(panel.output)),shown)
                invoke("Revalidar");self.assertEqual(panel.result,r)
                self.assertIsNone(panel.path_diagnostic)
                self.assertTrue(panel.buttons["Exportar recorridos"].instate(["disabled"]))
                dest=rootdir/"native-export.json"
                with patch("fede_august_session_panel423.filedialog.asksaveasfilename",return_value=str(dest)):
                    invoke("Exportar verificado")
                self.assertEqual(json.loads(dest.read_text(encoding="utf-8")),r)
                old=dest.read_bytes()
                with patch("fede_august_session_panel423.filedialog.asksaveasfilename",return_value=str(dest)),patch("tkinter.messagebox.showerror") as error:
                    invoke("Exportar verificado");error.assert_called_once()
                self.assertEqual(dest.read_bytes(),old)
                self.assertEqual(panel.result,r)
                manifest["dossiers"]["M2"]=None;f.write(path,manifest)
                stale=rootdir/"stale-native.json"
                with patch("fede_august_session_panel423.filedialog.asksaveasfilename",return_value=str(stale)),patch("tkinter.messagebox.showerror") as error:
                    invoke("Exportar verificado");error.assert_called_once()
                self.assertFalse(stale.exists());self.assertIsNone(panel.result)
                self.assertEqual(ui.get(panel.output),"")
                for label,b in panel.buttons.items():
                    self.assertEqual(b.instate(["disabled"]),label not in ("Importar solicitud","Revalidar"),label)
                invoke("Revalidar");self.assertIsNotNone(panel.result)
                self.assertIsNone(panel.result["cases"]["M2"])
                path.write_text("{invalid",encoding="utf-8")
                with patch("tkinter.messagebox.showerror") as error:
                    invoke("Revalidar");error.assert_called_once()
                self.assertIsNone(panel.result);self.assertTrue(panel.buttons["Exportar completo"].instate(["disabled"]))
                self.assertEqual(j.list_records(),[])
            finally:root.destroy()

if __name__=="__main__":unittest.main()
