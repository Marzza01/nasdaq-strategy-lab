import csv
import json
import unittest

from fede_b2026_liquidity_hierarchy_inventory import REPORTS, SOURCES, OUTPUT, build, combine


class LiquidityHierarchyInventoryTests(unittest.TestCase):
    def setUp(self):
        self.data=[]
        for n in SOURCES:
            p=REPORTS/n
            if p.suffix==".json":
                self.data.append(json.loads(p.read_text(encoding="utf-8-sig")))
            else:
                with p.open(encoding="utf-8-sig",newline="") as f:
                    self.data.append(list(csv.DictReader(f)))

    def test_reproducible_six_event_inventory(self):
        r=build()
        self.assertEqual(r,json.loads(OUTPUT.read_text(encoding="utf-8")))
        self.assertEqual(r["summary"],{
            "unique_events":6,"events_with_daily_fvg_ahead":5,
            "events_with_daily_fvg_on_proxy_path":4,"events_with_htf_point_before_proxy":5,
            "events_with_previously_touched_proxy":1})
        self.assertEqual(len({e["sweep_group_id"] for e in r["events"]}),6)
        self.assertEqual([e["summary"]["daily_fvgs"] for e in r["events"]],[0,11,13,21,22,23])

    def test_preserve_same_price_provenance_and_no_selection(self):
        r=build()
        for k in ("point_inventory_complete","daily_lifecycle_verified","automatic_ranking_authorized"):
            self.assertFalse(r[k])
        self.assertEqual((r["signals"],r["backtest_trades"]),(0,0))
        shared=False
        for e in r["events"]:
            self.assertIsNone(e["selected_target"])
            self.assertIsNone(e["selected_external_range"])
            self.assertIsNone(e["selected_protected_swing"])
            self.assertFalse(e["trade_authorized"])
            points=e["directional_point_candidates"]
            self.assertEqual(len({p["price"] for p in points}),len(points))
            for p in points:
                if len(p["references"])>1:
                    shared=True
                for ref in p["references"]:
                    if ref["kind"]=="htf_pivot_candidate":
                        self.assertIsNone(ref["touched_in_observed_session"])
            for z in e["daily_fvg_candidates"]:
                self.assertTrue(z["id"].startswith("MNQ|"))
                self.assertFalse(z["lifecycle_adjudicated"])
        self.assertTrue(shared)

    def test_future_daily_zone_rejected(self):
        z=next(z for z in self.data[1] if z["symbol"]=="MNQ")
        z["formed_at_et"]="2099-01-01T00:00:00-05:00"
        with self.assertRaisesRegex(ValueError,"Future"):
            combine(*self.data)

    def test_future_htf_pivot_rejected(self):
        z=self.data[3][0]["at_decision"]["low"][0]
        z["available_et"]="2099-01-01T00:00:00-05:00"
        with self.assertRaisesRegex(ValueError,"Future"):
            combine(*self.data)

    def test_missing_daily_inventory_rejected(self):
        i=next(i for i,z in enumerate(self.data[1]) if z["symbol"]=="MNQ")
        self.data[1].pop(i)
        with self.assertRaisesRegex(ValueError,"count mismatch"):
            combine(*self.data)

    def test_incomplete_htf_inventory_rejected(self):
        self.data[3].pop(0)
        with self.assertRaisesRegex(ValueError,"Incomplete HTF"):
            combine(*self.data)
