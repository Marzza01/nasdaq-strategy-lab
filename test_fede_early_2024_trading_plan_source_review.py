from pathlib import Path
import hashlib
import json
import unittest

ROOT = Path(__file__).resolve().parent
DOCS = ROOT / "Fede/Research_Package_v14/Docs Modelo de Fede"
SRC = ROOT / "Fede/Source_Library/IFVG_Playlist_2024"

class Early2024TradingPlanReviewTests(unittest.TestCase):
    def test_source_integrity(self):
        v = next(v for v in json.loads((SRC / "manifest.json").read_text(encoding="utf-8"))["videos"] if v["video_id"] == "IENxxlTLcpU")
        raw = (SRC / "IENxxlTLcpU.es-orig.vtt").read_bytes()
        self.assertEqual(len(raw), v["bytes"])
        self.assertEqual(hashlib.sha256(raw).hexdigest(), v["sha256"])
        self.assertEqual(sum("-->" in l for l in raw.decode("utf-8-sig").splitlines()), 777)
    def test_all_playlist_rows_and_evidence_files(self):
        inv = (DOCS / "Fede_IFVG_27_Video_Playlist_Source_Inventory_v1_2026-12-08.md").read_text(encoding="utf-8")
        rows = [l for l in inv.splitlines() if "| ASR_REVIEWED |" in l]
        self.assertEqual(len(rows), 27)
        self.assertEqual(len({l.split("|")[2].strip() for l in rows}), 27)
        self.assertNotIn("| CROSS_SOURCE_TERM_REVIEW_ONLY |", inv)
        self.assertIn("| ASR content review | 27 |", inv)
        self.assertIn("| Cross-source terminology only | 0 |", inv)
        for row in rows:
            name = row.split("|")[-2].strip()
            self.assertTrue((DOCS / name).is_file() or (ROOT / name).is_file(), row)
    def test_version_and_gate_boundaries(self):
        review = (DOCS / "FEDE_EARLY_2024_TRADING_PLAN_PRIMARY_REVIEW_2026-12-08.md").read_text(encoding="utf-8")
        for phrase in ("25/25/50", "tRmmte23LN4", "Forex Factory", "not independently adjudicated", "BPR not defined"):
            self.assertIn(phrase, review)
        for name in ("Fede_Methodology_Status_Matrix_v43_2026-12-08.md", "Fede_Source_Coverage_Matrix_v39_2026-12-08.md", "FEDE_EARLY_2024_TRADING_PLAN_PRIMARY_REVIEW_2026-12-08.md"):
            t = (DOCS / name).read_text(encoding="utf-8")
            self.assertIn("IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026=False", t)
            self.assertIn("B-2026 backtest remains blocked", t)
