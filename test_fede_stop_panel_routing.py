"""Headless tests of stop panel routing; persistence and dialogs are adapters."""
import unittest
from contextlib import nullcontext
from types import SimpleNamespace
from unittest.mock import Mock, patch
from fede_integrated_journal_ui import IntegratedJournalUI
from fede_m2_dossier_panel import M2Panel, M3Panel


class StopPanelRoutingTests(unittest.TestCase):
    def test_m1_preview_and_failed_lookup(self):
        ui=SimpleNamespace(m1_pair=("o","e",{}),root=object(),m1_output=object(),invalidate_m1_poi=Mock(),put=Mock())
        store=object();report={"execution_authorized":False}
        with patch("fede_m1_review_workflow.open_pair",return_value=nullcontext(store)), patch("fede_integrated_journal_ui.simpledialog.askstring",return_value=" row "), patch("fede_m1_stop_attachment.from_store",return_value=report) as producer:
            self.assertEqual(IntegratedJournalUI.review_m1_stop(ui),report)
            producer.assert_called_once_with(store=store,row_hash="row")
            ui.put.reset_mock();producer.side_effect=ValueError("Missing stop")
            with self.assertRaises(ValueError):IntegratedJournalUI.review_m1_stop(ui)
            ui.put.assert_called_once_with(ui.m1_output,"")

    def test_m1_export_cancellation_and_changed_pair(self):
        ui=SimpleNamespace(m1_pair=("o","e",{}),root=object())
        store=object();report={"execution_authorized":False}
        with patch("fede_m1_review_workflow.open_pair",return_value=nullcontext(store)) as opening, patch("fede_integrated_journal_ui.simpledialog.askstring",return_value="row") as ask, patch("fede_integrated_journal_ui.filedialog.asksaveasfilename",return_value="out.json") as dialog, patch("fede_m1_stop_attachment.export",return_value=report) as export:
            self.assertEqual(IntegratedJournalUI.export_m1_stop(ui),report)
            export.assert_called_once_with(store=store,row_hash="row",destination="out.json")
            export.reset_mock();opening.reset_mock();ask.return_value=None
            self.assertIsNone(IntegratedJournalUI.export_m1_stop(ui))
            ask.return_value="row";dialog.return_value=""
            self.assertIsNone(IntegratedJournalUI.export_m1_stop(ui))
            def changed(**kwargs):
                ui.m1_pair=("other","e",{});return "out.json"
            dialog.side_effect=changed
            with self.assertRaisesRegex(ValueError,"par cambio"):IntegratedJournalUI.export_m1_stop(ui)
            export.assert_not_called();opening.assert_not_called()

    def test_m23_preview_and_failed_lookup(self):
        for cls in (M2Panel,M3Panel):
            with self.subTest(model=cls.model):
                store=object();report={"model":cls.model,"execution_authorized":False}
                panel=SimpleNamespace(model=cls.model,ui=SimpleNamespace(put=Mock()),output=object(),require=Mock(return_value="db"),choice=Mock(),store_type=Mock(return_value=nullcontext(store)),display=Mock(return_value=report))
                panel.choice.get.return_value="row"
                with patch("fede_m23_stop_attachment.from_store",return_value=report) as producer:
                    self.assertEqual(cls.show_stop_chronology(panel),report)
                    producer.assert_called_once_with(model=cls.model,store=store,row_hash="row")
                    producer.side_effect=ValueError("Missing stop");panel.display.reset_mock();panel.ui.put.reset_mock()
                    with self.assertRaises(ValueError):cls.show_stop_chronology(panel)
                    panel.ui.put.assert_called_once_with(panel.output,"");panel.display.assert_not_called()

    def test_m23_export_selection_guard(self):
        for cls in (M2Panel,M3Panel):
            with self.subTest(model=cls.model):
                store=object();report={"model":cls.model}
                panel=SimpleNamespace(model=cls.model,ui=SimpleNamespace(root=object()),path="db",require=Mock(return_value="db"),choice=Mock(),store_type=Mock(return_value=nullcontext(store)))
                panel.choice.get.return_value="row"
                with patch("fede_m2_dossier_panel.filedialog.asksaveasfilename",return_value="out.json") as dialog, patch("fede_m23_stop_attachment.export",return_value=report) as export:
                    self.assertEqual(cls.export_stop_chronology(panel),report)
                    export.assert_called_once_with(model=cls.model,store=store,row_hash="row",destination="out.json")
                    export.reset_mock();dialog.return_value=""
                    self.assertIsNone(cls.export_stop_chronology(panel))
                    def changed(**kwargs):
                        panel.choice.get.return_value="other";return "out.json"
                    dialog.side_effect=changed
                    with self.assertRaisesRegex(ValueError,"seleccion cambio"):cls.export_stop_chronology(panel)
                    export.assert_not_called()


if __name__=="__main__":unittest.main()
