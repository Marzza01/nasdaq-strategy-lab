"""Scoped persistence routing tests; attachment producers are mocked."""
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from fede_m23_target_offset_review import from_store, export, review, digest
from test_fede_m23_target_offset_review import fixture, seal


class OffsetStoreTests(unittest.TestCase):
    def setUp(self):
        self.store = object()
        self.attachments = {}
        self.producers = {}
        for model in ("M2", "M3"):
            a = fixture(model, -1, 2, native=model == "M3")
            a.update(evidence_row_hash=model+"-row", dossier_id=model+"-case",
                     dossier_revision=2, persisted_record_verified=True)
            self.attachments[model] = seal(a)
            p = patch(f"fede_{model.lower()}_objective_path_attachment.from_store", return_value=a)
            self.producers[model] = p.start()
            self.addCleanup(p.stop)

    def test_lineage_and_model_routing(self):
        for model in ("M2", "M3"):
            with self.subTest(model=model):
                a = self.attachments[model]
                r = from_store(model=model, store=self.store, row_hash=a["evidence_row_hash"])
                self.producers[model].assert_called_once_with(store=self.store, row_hash=a["evidence_row_hash"])
                self.assertEqual(r["comparisons"], review(a)["comparisons"])
                for k in ("attachment_sha256", "request_sha256", "economic_sha256", "dossier_id", "dossier_revision", "evidence_row_hash"):
                    self.assertEqual(r[k], a[k])
                self.assertEqual(r["review_sha256"], digest({k:v for k,v in r.items() if k!="review_sha256"}))
                self.assertFalse(r["execution_authorized"])

    def test_identity_and_wrong_model_guards(self):
        with self.assertRaisesRegex(ValueError, "Explicit M2 or M3"):
            from_store(model="M1", store=self.store, row_hash="row")
        self.producers["M2"].assert_not_called()
        self.producers["M3"].assert_not_called()
        for model in ("M2", "M3"):
            a = self.attachments[model]
            with self.assertRaisesRegex(ValueError, "identity mismatch"):
                from_store(model=model, store=self.store, row_hash="wrong")
            a["persisted_record_verified"] = False
            with self.assertRaisesRegex(ValueError, "identity mismatch"):
                from_store(model=model, store=self.store, row_hash=a["evidence_row_hash"])
            a["persisted_record_verified"] = True
            seal(a)
        self.producers["M2"].return_value = self.attachments["M3"]
        with self.assertRaisesRegex(ValueError, "identity mismatch"):
            from_store(model="M2", store=self.store, row_hash="M3-row")

    def test_exclusive_exports_and_reproduction_failure(self):
        with TemporaryDirectory() as tmp:
            for model in ("M2", "M3"):
                with self.subTest(model=model):
                    path = Path(tmp)/(model+".json")
                    args = dict(model=model, store=self.store, row_hash=model+"-row")
                    r = export(**args, destination=path)
                    self.assertEqual(json.loads(path.read_bytes()), r)
                    before = path.read_bytes()
                    with self.assertRaises(FileExistsError):export(**args, destination=path)
                    self.assertEqual(path.read_bytes(), before)
                    self.producers[model].side_effect = ValueError("Reproduction failed")
                    absent = path.with_suffix(".absent")
                    with self.assertRaisesRegex(ValueError,"Reproduction failed"):
                        export(**args, destination=absent)
                    self.assertFalse(absent.exists())


if __name__ == "__main__": unittest.main()
