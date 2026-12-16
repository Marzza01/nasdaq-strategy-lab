import unittest
from copy import deepcopy
from fede_m1_target_offset_review import digest, review, TFS


def fixture(side, offset, available=True):
    entry, ref = 400, 420 if side == 1 else 380
    tp = ref + side * offset
    def path(target):
        lo, hi = sorted((entry, target))
        rows = []
        for name, start, end in (("inner", 2, 6), ("edge", 18, 23), ("outer", 24, 28)):
            a, b = sorted((entry + side * start, entry + side * end))
            overlap = min(hi, b) - max(lo, a)
            if overlap > 0:
                rows.append(dict(reference_id=name, lower_ticks=a, upper_ticks=b,
                                 path_overlap_ticks=overlap, direction_relation="opposing"))
        return dict(anchor_ticks=entry, target_ticks=target, distance_ticks=side*(target-entry),
                    status="geometry_only", timeframes={tf:dict(complete_bars=4 if available else 2,
                    inventory_available=available,zones=deepcopy(rows) if available else None) for tf in TFS})
    body=dict(format="fede_m1_objective_path_attachment/v1",direction=side,record_id="synthetic",
              cut="2026-08-17T13:35:00+00:00",directional_offset_ticks=offset,
              paths=dict(entry_to_reference=path(ref),entry_to_declared_tp=path(tp)),
              execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
    return dict(body,attachment_sha256=digest(body))


def reseal(a):
    a["attachment_sha256"]=digest({k:v for k,v in a.items() if k!="attachment_sha256"})
    return a


class TargetOffsetTests(unittest.TestCase):
    def test_both_directions_and_offset_signs(self):
        for side in (-1,1):
            for offset in (-10,-2,0,2,10):
                with self.subTest(side=side,offset=offset):
                    a=fixture(side,offset);before=deepcopy(a);r=review(a)
                    self.assertEqual(a,before)
                    self.assertEqual(r["review_sha256"],digest({k:v for k,v in r.items() if k!="review_sha256"}))
                    for tf in TFS:
                        x=r["timeframes"][tf]
                        self.assertEqual([z["reference_id"] for z in x["added"]],["outer"] if offset==10 else [])
                        self.assertEqual([z["reference_id"] for z in x["removed"]],["edge"] if offset<=-2 else [])
                        self.assertEqual([z["delta_ticks"] for z in x["resized"]],[min(offset,3)] if offset>0 else [])
                        self.assertIn("inner",x["unchanged"])
                    self.assertFalse(r["execution_authorized"])
                    self.assertFalse(r["source_obstacle_rule_confirmed"])
    def test_insufficient_inventory_is_not_zero(self):
        for side in (-1,1):
            r=review(fixture(side,2,False))
            for x in r["timeframes"].values():
                self.assertFalse(x["inventory_available"])
                self.assertIsNone(x["added"]);self.assertIsNone(x["removed"])
    def test_tamper_and_inconsistent_evidence_rejected(self):
        a=fixture(1,2);a["directional_offset_ticks"]=3
        with self.assertRaisesRegex(ValueError,"integrity"):review(a)
        with self.assertRaisesRegex(ValueError,"offset"):review(reseal(a))
        a=fixture(1,2);a["paths"]["entry_to_declared_tp"]["anchor_ticks"]=399
        with self.assertRaisesRegex(ValueError,"anchors"):review(reseal(a))
        a=fixture(1,2);a["paths"]["entry_to_declared_tp"]["timeframes"]["1"]["zones"][0]["path_overlap_ticks"]+=1
        with self.assertRaisesRegex(ValueError,"overlap"):review(reseal(a))
        a=fixture(1,2);a["paths"]["entry_to_declared_tp"]["timeframes"]["1"]["zones"][0]["direction_relation"]="aligned"
        with self.assertRaisesRegex(ValueError,"evidence"):review(reseal(a))
        a=fixture(1,2);a["paths"]["entry_to_declared_tp"]["timeframes"]["1"]["zones"].pop(0)
        with self.assertRaisesRegex(ValueError,"nested"):review(reseal(a))
        a=fixture(1,2);a["execution_authorized"]=True
        with self.assertRaisesRegex(ValueError,"Research"):review(reseal(a))

if __name__=="__main__":unittest.main()
