"""CLI routing tests with an isolated store and attachment producer."""
import io
import json
import unittest
from contextlib import nullcontext, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch
from fede_m1_review_workflow import main, list_objectives
from test_fede_m1_target_offset_review import fixture, reseal


class TargetOffsetCliTests(unittest.TestCase):
    def setUp(self):
        self.store=Mock()
        self.store.history.return_value=[dict(kind="integrated_review",row_hash="dossier"),
            dict(kind="objective_risk",seq=2,row_hash="objective",input=dict(record_id="case"),
                 result=dict(objective_declaration_sha256="binding"))]
        self.attachment=fixture(1,2)
        self.attachment.update(evidence_row_hash="objective",observer_row_hash="observer",
            observer_seq=7,objective_declaration_sha256="binding",persisted_record_verified=True)
        reseal(self.attachment)
        def produce(*,store,row_hash):
            if row_hash!="objective":raise ValueError("Persisted objective risk record absent")
            return self.attachment
        for target,kwargs in (("fede_m1_review_workflow.read_packet",dict(return_value={})),
                ("fede_m1_review_workflow.open_pair",dict(return_value=nullcontext(self.store))),
                ("fede_m1_objective_path_attachment.from_store",dict(side_effect=produce))):
            p=patch(target,**kwargs);p.start();self.addCleanup(p.stop)

    def invoke(self,*args):
        out=io.StringIO()
        with patch("sys.argv",["workflow","--observer","o","--evidence","e","--config","c",*args]),redirect_stdout(out):
            main()
        return json.loads(out.getvalue())

    def test_catalog_excludes_integrated_review(self):
        expected=[dict(seq=2,row_hash="objective",record_id="case",objective_declaration_sha256="binding")]
        self.assertEqual(list_objectives(self.store),expected)
        self.assertEqual(self.invoke("list-objectives"),expected)
        self.store.save.assert_not_called()

    def test_export_and_wrong_row(self):
        with TemporaryDirectory() as tmp:
            path=Path(tmp)/"offset.json"
            args=("review-target-offset","--row-hash","objective","--output",str(path))
            result=self.invoke(*args)
            report=json.loads(path.read_bytes())
            self.assertEqual(result,dict(row_hash="objective",review_sha256=report["review_sha256"]))
            self.assertFalse(report["execution_authorized"])
            before=path.read_bytes()
            with self.assertRaises(FileExistsError):self.invoke(*args)
            self.assertEqual(path.read_bytes(),before)
            bad=path.with_name("bad.json")
            with self.assertRaisesRegex(ValueError,"objective risk record absent"):
                self.invoke("review-target-offset","--row-hash","dossier","--output",str(bad))
            self.assertFalse(bad.exists())
        self.store.save.assert_not_called()


if __name__=="__main__":unittest.main()
