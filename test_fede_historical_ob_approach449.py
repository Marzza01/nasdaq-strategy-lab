import unittest,json
from copy import deepcopy
from pathlib import Path
from fede_historical_ob_roles446 import approach_fixture,approach_documentary,approach_review,reject_wick_review,build_approach,build,PUBLIC,MIN
class ApproachTests(unittest.TestCase):
    def test_source(self):
        r=approach_documentary()
        self.assertEqual(len(r["anchors"]),4);self.assertFalse(r["mandatory_inducement"])
    def test_contact_order(self):
        q=approach_fixture();r=approach_review(**q)
        self.assertEqual(r["fvg_contact_vs_block_contact"],"before")
        self.assertEqual(r["liquidity"][0]["sweep_vs_block_contact"],"same_completed_minute")
        self.assertIn("liquidity_sweep_not_strictly_before_block_contact",r["diagnostics"])
        self.assertFalse(r["source_model_certified"])
    def test_no_future_or_foreign(self):
        q=approach_fixture()
        with self.assertRaises(ValueError):approach_review(**dict(q,cut=q["cut"]-MIN))
        with self.assertRaises(ValueError):approach_review(**dict(q,liquidity_ids=["foreign"]))
        with self.assertRaises(ValueError):approach_review(**dict(q,liquidity_ids=q["liquidity_ids"]*2))
    def test_reject_wick(self):
        q=approach_fixture();a=q["bars"][0]["timestamp"]
        r=reject_wick_review(bars=q["bars"],cut=q["cut"],side=1,candle_start=a+7*MIN,timeframe=1)
        self.assertEqual(r["zone"]["lower_ticks"],420)
        self.assertEqual(r["zone"]["upper_ticks"],424)
        self.assertGreater(r["lifecycle"]["first_overlap_at"],r["zone"]["available_at"])
        self.assertIsNone(r["source_reject_block_selected"])
        with self.assertRaises(ValueError):reject_wick_review(bars=q["bars"],cut=q["cut"],side=1,candle_start=a+12*MIN,timeframe=1)
    def test_legacy_and_new_report(self):
        self.assertEqual(build(),json.loads(PUBLIC.read_text(encoding="utf-8")))
        p=PUBLIC.parent/"fede_historical_ob_approach_section449_2026-12-12.json"
        self.assertEqual(build_approach(),json.loads(p.read_text(encoding="utf-8")))
