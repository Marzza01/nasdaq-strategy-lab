"""Saved block chronology routing; store and graphical widgets are isolated adapters."""
import unittest
from contextlib import nullcontext
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import Mock, patch

from fede_m1_review_workflow import save_review, read_block_replay
from fede_integrated_journal_ui import IntegratedJournalUI


class BlockWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.store=Mock()
        self.at=datetime(2026,8,17,13,35,tzinfo=timezone.utc)
        self.packet=dict(observer_seq=1,observer_row_hash="parent",expected_head=None,
                         review_inputs=dict(record_id="candidate",block_pivot_id="pivot",block_selection_at=self.at))
        self.replay=dict(format="fede_block_selection_review/v1",execution_authorized=False)
        self.row=dict(kind="integrated_review",row_hash="row",result=dict(identity={"record_id":"candidate"},
            sections=dict(block_selection_replay=self.replay),section_sha256=dict(block_selection_replay="section")))
        self.store.history.return_value=[self.row]
        self.store.save.return_value=self.row

    def test_save_routes_optional_cutoff_and_preserves_legacy(self):
        self.assertEqual(save_review(self.store,self.packet),self.row)
        self.store.save.assert_called_once_with(kind="integrated_review",observer_seq=1,observer_row_hash="parent",
            expected_head=None,record_id="candidate",block_pivot_id="pivot",block_selection_at=self.at)
        self.store.save.reset_mock()
        self.packet["review_inputs"].pop("block_selection_at")
        save_review(self.store,self.packet)
        self.assertNotIn("block_selection_at",self.store.save.call_args.kwargs)

    def test_invalid_requests_not_saved(self):
        self.packet["review_inputs"].pop("block_pivot_id")
        with self.assertRaisesRegex(ValueError,"requires a pivot ID"):save_review(self.store,self.packet)
        self.packet["review_inputs"]["unexpected"]=True
        with self.assertRaisesRegex(ValueError,"Invalid review inputs"):save_review(self.store,self.packet)
        self.store.save.assert_not_called()

    def test_read_saved_section_and_reject_absence(self):
        result=read_block_replay(self.store,"row")
        self.assertEqual(result,dict(row_hash="row",identity={"record_id":"candidate"},
            section_sha256="section",block_selection_replay=self.replay))
        with self.assertRaisesRegex(ValueError,"Unknown saved review"):read_block_replay(self.store,"missing")
        self.row["result"]["sections"]={}
        with self.assertRaisesRegex(ValueError,"no contiene cronologia"):read_block_replay(self.store,"row")
        self.store.save.assert_not_called()

    def test_ui_reads_selected_row_and_clears_stale_view(self):
        ui=SimpleNamespace(m1_pair=("observer","evidence",{}),m1_choice=Mock(),m1_output=object(),
                           invalidate_m1_poi=Mock(),put=Mock())
        ui.m1_choice.get.return_value="row"
        with patch("fede_m1_review_workflow.open_pair",return_value=nullcontext(self.store)) as opening:
            r=IntegratedJournalUI.show_m1_block_replay(ui)
            opening.assert_called_once_with(*ui.m1_pair)
            self.assertEqual(r["block_selection_replay"],self.replay)
            ui.invalidate_m1_poi.assert_called_once()
            self.assertEqual(ui.put.call_args_list[0].args,(ui.m1_output,""))
            self.assertEqual(ui.put.call_count,2)
            ui.put.reset_mock();ui.m1_choice.get.return_value="missing"
            with self.assertRaises(ValueError):IntegratedJournalUI.show_m1_block_replay(ui)
            ui.put.assert_called_once_with(ui.m1_output,"")
        self.store.save.assert_not_called()


if __name__=="__main__":unittest.main()
