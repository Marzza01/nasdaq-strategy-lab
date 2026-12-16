"""Exercise block replay export through the existing structure CLI."""
import csv
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from fede_structure_liquidity_poi_tool import main, inventory, MIN
from fede_block_geometry_tool import block, block_at
from test_fede_block_selection_replay import fixture, ORIGIN


class BlockReplayCliTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.source = self.root / "bars.csv"
        self.rows, _, _ = fixture(1, 1)
        self.cut = ORIGIN + len(self.rows) * MIN
        self.inv = inventory(bars=self.rows, cut=self.cut)
        self.rid = next(r["reference_id"] for r in self.inv["payload"]["liquidity"]
                        if r["timeframe"] == 1 and r["width"] == 1 and r["side"] == 1
                        and r["bar_start"] == (ORIGIN + MIN).isoformat())
        with self.source.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(self.rows[0]))
            writer.writeheader()
            writer.writerows(self.rows)

    def invoke(self, path, *extra):
        args = ["structure", "--csv", str(self.source), "--start", ORIGIN.isoformat(),
                "--cut", self.cut.isoformat(), "--output", str(path), *extra]
        with patch("sys.argv", args):
            main()

    def test_legacy_and_replay_exports_match_api(self):
        path = self.root / "legacy.json"
        self.invoke(path, "--block-pivot-id", self.rid)
        self.assertEqual(json.loads(path.read_text()), block(output=self.inv, bars=self.rows, pivot_id=self.rid))
        for k in (5, 6, 7):
            path = self.root / f"replay{k}.json"
            selection = ORIGIN + k * MIN
            args = ("--block-pivot-id", self.rid, "--selection-at", selection.isoformat())
            self.invoke(path, *args)
            expected = block_at(output=self.inv, bars=self.rows, pivot_id=self.rid, selection_at=selection)
            self.assertEqual(json.loads(path.read_text()), expected)
            original = path.read_bytes()
            with self.assertRaises(FileExistsError):
                self.invoke(path, *args)
            self.assertEqual(path.read_bytes(), original)

    def test_invalid_selection_and_conflicting_modes_do_not_export(self):
        path = self.root / "invalid.json"
        at = (ORIGIN + 5 * MIN).isoformat()
        for extra in (("--selection-at", at),
                      ("--overlap-first-id", "a", "--overlap-second-id", "b", "--selection-at", at),
                      ("--block-pivot-id", self.rid, "--liquidity-id", "a", "--poi-id", "b", "--selection-at", at)):
            with self.subTest(extra=extra), self.assertRaises(SystemExit):
                self.invoke(path, *extra)
            self.assertFalse(path.exists())
        for k in (3, 8):
            with self.subTest(k=k), self.assertRaises(ValueError):
                self.invoke(path, "--block-pivot-id", self.rid, "--selection-at", (ORIGIN + k * MIN).isoformat())
            self.assertFalse(path.exists())


if __name__ == "__main__":
    unittest.main()
