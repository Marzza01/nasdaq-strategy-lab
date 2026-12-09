import csv
import hashlib
import json
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DOCS = ROOT / "docs"

class RepositoryBackupManifestTests(unittest.TestCase):
    def test_bundle_inventory(self):
        with (DOCS / "GIT_BUNDLE_REMOTE_REACHABILITY_2026-12-08.csv").open(encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 243)
        self.assertEqual(len({r["bundle"] for r in rows}), 118)
        self.assertTrue(all(r["reachable_from_remote"] == "True" for r in rows))
        self.assertIn("fe65daab7f11eb09a49959b248054db1e83a0b38", {r["oid"] for r in rows})

    def test_manifest_exact_repo_copies(self):
        with (DOCS / "LOCAL_ASSET_INTEGRITY_MANIFEST_2026-12-08.csv").open(encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 520)
        self.assertEqual(len({r["relative_path"] for r in rows}), 520)
        for r in rows:
            target = r["exact_repo_copy"]
            if not target:
                self.assertEqual(r["retention"], "local_only_review_required")
                continue
            path, sep, member = target.partition("::")
            p = ROOT / path
            if sep:
                with zipfile.ZipFile(p) as z:
                    raw = z.read(member)
            else:
                raw = p.read_bytes()
                # Git may normalize CRLF for tracked text on checkout.
                if hashlib.sha256(raw).hexdigest() != r["sha256"]:
                    normalized = raw.replace(b"\r\n", b"\n")
                    candidates = [normalized, normalized.replace(b"\n", b"\r\n")]
                    raw = next((x for x in candidates if hashlib.sha256(x).hexdigest() == r["sha256"]), raw)
            self.assertEqual(len(raw), int(r["bytes"]), target)
            self.assertEqual(hashlib.sha256(raw).hexdigest(), r["sha256"], target)
        unresolved = {r["sha256"] for r in rows if r["category"] == "raw_caption_cache" and not r["exact_repo_copy"] and r["relative_path"].endswith(".vtt")}
        self.assertEqual(len(unresolved), 7)

    def test_status_does_not_claim_off_device_backup(self):
        status = json.loads((DOCS / "REPOSITORY_BACKUP_STATUS_2026-12-08.json").read_text(encoding="utf-8"))
        self.assertTrue(status["all_bundle_refs_reachable"])
        self.assertFalse(status["raw_media_and_market_data_uploaded"])
        self.assertFalse(status["off_device_backup_verified"])
