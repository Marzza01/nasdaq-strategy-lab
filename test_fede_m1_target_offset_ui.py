"""Headless routing of M1 objective actions, not a native Tk acceptance test."""
import unittest
from contextlib import nullcontext
from types import SimpleNamespace
from unittest.mock import Mock, patch
from fede_integrated_journal_ui import IntegratedJournalUI


class TargetOffsetUiTests(unittest.TestCase):
    def setUp(self):
        self.ui=SimpleNamespace(m1_pair=("o","e",{}),root=object(),m1_output=object(),
                                invalidate_m1_poi=Mock(),put=Mock())
        self.store=object();self.report=dict(execution_authorized=False)
        for name,kwargs in (("fede_m1_review_workflow.open_pair",dict(return_value=nullcontext(self.store))),
                ("fede_m1_review_workflow.list_objectives",dict(return_value=[{"row_hash":"objective"}])),
                ("fede_m1_target_offset_review.from_store",dict(return_value=self.report)),
                ("fede_m1_target_offset_review.export",dict(return_value=self.report)),
                ("fede_integrated_journal_ui.simpledialog.askstring",dict(return_value=" objective ")),
                ("fede_integrated_journal_ui.filedialog.asksaveasfilename",dict(return_value="report.json"))):
            p=patch(name,**kwargs);setattr(self,name.rsplit(".",1)[-1],p.start());self.addCleanup(p.stop)

    def test_catalog_and_preview(self):
        self.assertEqual(IntegratedJournalUI.show_m1_objectives(self.ui),[{"row_hash":"objective"}])
        self.list_objectives.assert_called_once_with(self.store)
        self.assertEqual(IntegratedJournalUI.review_m1_target_offset(self.ui),self.report)
        self.from_store.assert_called_once_with(store=self.store,row_hash="objective")
        self.assertEqual(self.ui.put.call_args_list[0].args,(self.ui.m1_output,""))
        self.assertEqual(self.ui.put.call_args_list[2].args,(self.ui.m1_output,""))

    def test_cancel_and_invalid_preview(self):
        self.askstring.return_value=None
        self.assertIsNone(IntegratedJournalUI.review_m1_target_offset(self.ui))
        self.from_store.assert_not_called();self.open_pair.assert_not_called()
        self.askstring.return_value="dossier"
        self.from_store.side_effect=ValueError("Persisted objective risk record absent")
        with self.assertRaises(ValueError):IntegratedJournalUI.review_m1_target_offset(self.ui)
        self.ui.put.assert_called_once_with(self.ui.m1_output,"")

    def test_export_explicit_row_and_cancel(self):
        self.assertEqual(IntegratedJournalUI.export_m1_target_offset(self.ui),self.report)
        self.export.assert_called_once_with(store=self.store,row_hash="objective",destination="report.json")
        self.export.reset_mock();self.asksaveasfilename.return_value=""
        self.assertIsNone(IntegratedJournalUI.export_m1_target_offset(self.ui))
        self.export.assert_not_called()
        self.ui.m1_pair=None
        with self.assertRaises(ValueError):IntegratedJournalUI.export_m1_target_offset(self.ui)


if __name__=="__main__":unittest.main()
