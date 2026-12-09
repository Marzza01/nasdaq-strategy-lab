import json
import unittest
from fede_cisd_anchor_sensitivity import ANCHORS, CHRON, OUTPUT, read, compare, build

class CisdAnchorSensitivityTests(unittest.TestCase):
    def setUp(self):
        self.rows=read(ANCHORS)
        self.chron=read(CHRON)

    def test_reproducible_observations(self):
        r=build()
        self.assertEqual(r,json.loads(OUTPUT.read_text(encoding="utf-8")))
        self.assertEqual(r["summary"],{
            "anchor_rows":56,"event_timeframe_groups":14,"event_variants":7,"unique_sweeps":6,
            "close_next_open_differ":12,"close_next_open_unavailable":1,
            "different_postfreeze_observations":8,"first_close_by_freeze":12,
            "postfreeze_phase_counts":{"same_reclaim_availability":12,"after_reclaim":21,"not_observed":22,"unavailable":1}})
    def test_no_semantic_promotion(self):
        r=build()
        for k in ("canonical_anchor_confirmed","invalidation_expiry_confirmed","definitive_2026_rule_confirmed"):
            self.assertFalse(r[k])
        self.assertEqual((r["signals"],r["backtest_trades"]),(0,0))
        for c in r["cases"]:
            self.assertIsNone(c["selected_anchor"])
            self.assertFalse(c["cisd_confirmed"])
            self.assertFalse(c["execution_authorized"])

    def test_future_close_rejected(self):
        self.rows[0]["first_postfreeze_close_beyond_available_et"]="2099-01-01T00:00:00-05:00"
        with self.assertRaisesRegex(ValueError,"Noncausal"):
            compare(self.rows,self.chron)

    def test_future_anchor_rejected(self):
        self.rows[0]["candidate_available_et"]="2099-01-01T00:00:00-05:00"
        with self.assertRaisesRegex(ValueError,"chronology"):
            compare(self.rows,self.chron)

    def test_missing_or_duplicate_anchor_rejected(self):
        for rows in (self.rows[1:],self.rows+[self.rows[0]]):
            with self.assertRaisesRegex(ValueError,"anchor variant"):
                compare(rows,self.chron)

    def test_unadjudicated_only(self):
        self.rows[0]["source_cisd_anchor_adjudication"]="confirmed"
        with self.assertRaisesRegex(ValueError,"adjudication"):
            compare(self.rows,self.chron)
