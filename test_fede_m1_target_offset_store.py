"""Scoped offset export tests; producer is an explicitly simulated adapter."""
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from fede_m1_target_offset_review import from_store, export, review, digest
from test_fede_m1_target_offset_review import fixture, reseal


class TargetOffsetStoreTests(unittest.TestCase):
    def setUp(self):
        self.store = object()
        self.attachment = fixture(-1, 10)
        self.attachment.update(evidence_row_hash="row", observer_row_hash="observer",
                               observer_seq=7, objective_declaration_sha256="objective",
                               persisted_record_verified=True)
        reseal(self.attachment)
        p = patch("fede_m1_objective_path_attachment.from_store", return_value=self.attachment)
        self.producer = p.start()
        self.addCleanup(p.stop)

    def test_preserves_attachment_and_evidence_lineage(self):
        result = from_store(store=self.store, row_hash="row")
        self.producer.assert_called_once_with(store=self.store, row_hash="row")
        plain = review(self.attachment)
        self.assertEqual(result["timeframes"], plain["timeframes"])
        self.assertEqual(result["attachment_sha256"], self.attachment["attachment_sha256"])
        for key in ("evidence_row_hash", "observer_row_hash", "observer_seq", "objective_declaration_sha256"):
            self.assertEqual(result[key], self.attachment[key])
        self.assertEqual(result["review_sha256"], digest({k:v for k,v in result.items() if k!="review_sha256"}))
        self.assertFalse(result["execution_authorized"])

    def test_bad_lineage_and_tamper_rejected(self):
        for key, value in (("evidence_row_hash", "wrong"), ("persisted_record_verified", False)):
            original = self.attachment[key]
            self.attachment[key] = value
            reseal(self.attachment)
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, "identity mismatch"):
                from_store(store=self.store, row_hash="row")
            self.attachment[key] = original
            reseal(self.attachment)
        self.attachment["directional_offset_ticks"] += 1
        with self.assertRaisesRegex(ValueError, "integrity mismatch"):
            from_store(store=self.store, row_hash="row")

    def test_exclusive_export_and_reproduction_failure(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "offset.json"
            result = export(store=self.store, row_hash="row", destination=path)
            self.assertEqual(json.loads(path.read_bytes()), result)
            before = path.read_bytes()
            with self.assertRaises(FileExistsError):
                export(store=self.store, row_hash="row", destination=path)
            self.assertEqual(path.read_bytes(), before)
            self.producer.side_effect = ValueError("Evidence no longer reproducible")
            absent = path.with_name("absent.json")
            with self.assertRaisesRegex(ValueError, "no longer reproducible"):
                export(store=self.store, row_hash="row", destination=absent)
            self.assertFalse(absent.exists())


if __name__ == "__main__": unittest.main()
