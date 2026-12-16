"""Scoped M1 dossier binding: real block geometry, synthetic observer adapters."""
import unittest
from copy import deepcopy
from types import SimpleNamespace
from unittest.mock import patch
from fede_m1_integrated_review import review,verify
from fede_block_geometry_tool import block_at
from fede_2026_bound_context_review import digest
from fede_structure_liquidity_poi_tool import MIN
from test_fede_block_selection_replay import fixture,ORIGIN


class M1BlockReplayBindingTests(unittest.TestCase):
    def setUp(self):
        self.bars,self.inv,self.rid=fixture(1,1)
        self.cut=(ORIGIN+len(self.bars)*MIN).isoformat()
        p=dict(cut=self.cut,prefix_sha256="synthetic",observations=[dict(cadence=60,
            completed_bars=len(self.bars),candidate_geometry=[dict(record_id="test",identity=dict(side=1))])])
        self.out=dict(payload=p,payload_sha256=digest(p))
        self.args=dict(output=self.out,prefix_rows=[],record_id="test")
        core=dict(record_id="test",observer_payload_sha256=self.out["payload_sha256"],
                  decision_cut=self.cut,source_conditions={"source_rule":None})
        minute=[SimpleNamespace(start=b["timestamp"],**{k:b[k] for k in ("open","high","low","close")}) for b in self.bars]
        adapters=dict(observer_m1_review=lambda *a,**k:[core],bound_minute_prefix=lambda *a,**k:minute,
                      structural=lambda **k:self.inv,bias_local=lambda **k:dict(payload=dict(inventory_sha256=self.inv["payload_sha256"])),
                      abstention=lambda **k:dict(cut=self.cut,source_condition_states=core["source_conditions"]))
        for name,func in adapters.items():
            p=patch("fede_m1_integrated_review."+name,side_effect=func)
            p.start();self.addCleanup(p.stop)

    def test_optional_replay_preserves_legacy_geometry_and_abstention(self):
        args=dict(self.args,block_pivot_id=self.rid)
        legacy=review(**args)
        self.assertNotIn("block_selection_replay",legacy["sections"])
        self.assertNotIn("block_selection_replay",review(**self.args)["sections"])
        for k in (5,6,7):
            with self.subTest(cut=k):
                at=ORIGIN+k*MIN
                r=review(**args,block_selection_at=at)
                expected=block_at(output=self.inv,bars=self.bars,pivot_id=self.rid,selection_at=at)
                self.assertEqual(r["sections"]["block_selection_replay"],expected)
                self.assertEqual({k:v for k,v in r["sections"].items() if k!="block_selection_replay"},legacy["sections"])
                self.assertEqual(r["identity"],legacy["identity"])
                self.assertEqual(r["source_conditions"],legacy["source_conditions"])
                self.assertEqual(r["missing_optional_geometry"],legacy["missing_optional_geometry"])
                self.assertEqual(r["section_sha256"],{k:digest(v) for k,v in r["sections"].items()})
                self.assertEqual(r["review_sha256"],digest({k:v for k,v in r.items() if k!="review_sha256"}))
                self.assertEqual(r["status"],"abstain_or_review")
                for field in ("source_model_certified","execution_authorized","trade_signal","backtest_trade","live_order"):
                    self.assertFalse(r[field])
                self.assertTrue(verify(result=r,**args,block_selection_at=at))
                bad=deepcopy(r);bad["sections"]["block_selection_replay"]["source_selection_confirmed"]=True
                with self.assertRaisesRegex(ValueError,"reproduction mismatch"):
                    verify(result=bad,**args,block_selection_at=at)

    def test_selection_requires_pivot_and_available_clock(self):
        with self.assertRaisesRegex(ValueError,"requires a pivot ID"):
            review(**self.args,block_selection_at=ORIGIN+5*MIN)
        for k in (0,3,4,8):
            with self.subTest(cut=k),self.assertRaises(ValueError):
                review(**self.args,block_pivot_id=self.rid,block_selection_at=ORIGIN+k*MIN)
        with self.assertRaises(ValueError):
            review(**self.args,block_pivot_id="bad",block_selection_at=ORIGIN+5*MIN)


if __name__=="__main__":unittest.main()
