import csv
import hashlib
from pathlib import Path
import tempfile
import unittest
import zipfile

from backup_local_assets import MANIFEST, asset_path, build, restore, verify


class PrivateAssetPackTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        base = Path(self.tmp.name)
        self.source = base / "source" / "repo"
        self.target = base / "target" / "repo"
        self.archive = base / "private" / "pack.zip"
        files = {"data/a.bin": b"same", "data/b.bin": b"same", "../parent.zip": b"archive"}
        self.rows = []
        for rel, data in files.items():
            p = asset_path(self.source, rel)
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(data)
            self.rows.append({"relative_path":rel, "bytes":str(len(data)),
                "sha256":hashlib.sha256(data).hexdigest(), "category":"fixture",
                "exact_repo_copy":"", "retention":"local_only_review_required"})
        for root in (self.source, self.target):
            manifest = root / MANIFEST
            manifest.parent.mkdir(parents=True, exist_ok=True)
            with manifest.open("w", encoding="utf-8", newline="") as f:
                w = csv.DictWriter(f, fieldnames=list(self.rows[0]))
                w.writeheader()
                w.writerows(self.rows)

    def test_deduplicate_verify_restore(self):
        result = build(self.source, self.archive)
        self.assertEqual(result, {"paths":3, "unique_payloads":2, "payload_bytes":11})
        self.assertEqual(verify(self.archive, self.target), result)
        self.assertEqual(restore(self.target, self.archive)["restored"], 3)
        self.assertEqual(restore(self.target, self.archive)["already_present"], 3)
        for row in self.rows:
            self.assertEqual(asset_path(self.target,row["relative_path"]).read_bytes(),
                             asset_path(self.source,row["relative_path"]).read_bytes())

    def test_conflicts_are_not_overwritten(self):
        build(self.source,self.archive)
        dest = asset_path(self.target,"data/a.bin")
        dest.parent.mkdir(parents=True)
        dest.write_bytes(b"conflict")
        with self.assertRaises(ValueError):
            restore(self.target,self.archive)
        self.assertEqual(dest.read_bytes(),b"conflict")

    def test_bad_payload_and_extra_entries_are_rejected(self):
        build(self.source,self.archive)
        with zipfile.ZipFile(self.archive,"a") as z:
            z.writestr("unexpected.txt",b"extra")
        with self.assertRaises(ValueError):
            verify(self.archive,self.target)

    def test_traversal_and_repo_internal_archive_rejected(self):
        for path in ("../../escape","data/../../escape","/absolute","C:/absolute"):
            with self.assertRaises(ValueError):
                asset_path(self.source,path)
        with self.assertRaises(ValueError):
            build(self.source,self.source/"pack.zip")


if __name__ == "__main__":
    unittest.main()
