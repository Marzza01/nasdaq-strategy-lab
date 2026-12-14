import json
from pathlib import Path
import tempfile
import unittest

from fede_review_manifest_integrity import MANIFEST, historical_bytes, lf, sha, verify_current


class ReviewManifestIntegrityTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / "source.py"
        self.source.write_bytes(b"x = 1\n")
        self.report = self.root / "archive.json"
        historical = {"input_hashes": {"source.py": sha(b"x = 0\r\n")}, "signals": 0}
        self.report.write_bytes(json.dumps(historical).encode("utf-8"))
        manifest = {"reports": {"archive.json": {
            "historical_lf_sha256": sha(lf(self.report.read_bytes())),
            "hashes": {"input_hashes": {"source.py": {
                "path": "source.py",
                "historical_sha256": historical["input_hashes"]["source.py"],
                "current_lf_sha256": sha(b"x = 1\n")
            }}}
        }}}
        dest = self.root / MANIFEST
        dest.parent.mkdir()
        dest.write_text(json.dumps(manifest), encoding="utf-8")

    def build(self):
        return {"input_hashes": {"source.py": sha(self.source.read_bytes())}, "signals": 0}

    def verify(self, build=None):
        return verify_current(build or self.build, self.report, root=self.root)

    def test_lf_crlf_parity_with_raw_hashes(self):
        a = self.verify()
        self.source.write_bytes(b"x = 1\r\n")
        b = self.verify()
        self.assertNotEqual(a["input_hashes"], b["input_hashes"])
        self.assertEqual(lf(b"x = 1\r\n"), b"x = 1\n")

    def test_current_content_tamper_rejected(self):
        self.source.write_bytes(b"x = 2\n")
        with self.assertRaisesRegex(ValueError, "Current input content changed"):
            self.verify()

    def test_forged_builder_hash_rejected(self):
        with self.assertRaisesRegex(ValueError, "Builder did not hash actual bytes"):
            self.verify(lambda: {"input_hashes": {"source.py": "0"*64}, "signals": 0})

    def test_historical_report_tamper_rejected(self):
        self.report.write_bytes(self.report.read_bytes()+b" ")
        with self.assertRaisesRegex(ValueError, "Historical report content changed"):
            self.verify()

    def test_nonhash_result_change_rejected(self):
        with self.assertRaisesRegex(ValueError, "Review result changed"):
            self.verify(lambda: dict(self.build(), signals=1))

    def test_byte_modes_are_explicit_and_preserve_other_bytes(self):
        self.assertEqual(historical_bytes(b"x\n", "raw"), b"x\n")
        self.assertEqual(historical_bytes(b"x\n", "CRLF"), b"x\r\n")
        self.assertNotEqual(lf(b"x \n"), lf(b"x\n"))
        with self.assertRaises(ValueError):
            historical_bytes(b"x\n", "unknown")


if __name__ == "__main__":
    unittest.main()
