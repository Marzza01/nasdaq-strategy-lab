import unittest,json
from fede_review_manifest_integrity import verify_current
from datetime import datetime,timedelta,timezone
from fede_day17_19_execution_review import review_invalidation,review_fills,build,PUBLIC,STOP_KINDS
T=datetime(2026,8,19,13,47,tzinfo=timezone.utc)
def ref(price,offset=0):
    return {"price":price,"available_at":T+timedelta(seconds=offset),"evidence_ref":"synthetic"}
def fill(i,px,n,fee):
    return {"at":T+timedelta(seconds=i),"known_at":T+timedelta(seconds=i),"evidence_ref":"synthetic","price":px,"contracts":n,"commission_usd":fee}
def scenario(side=1):
    return dict(as_of=T+timedelta(seconds=90),side=side,
      order={"type":"market","requested_at":T,"limit_price":None,"contracts":4,"evidence_ref":"synthetic"},
      entry_fill=fill(1,100,4,"2"),exit_fills=[fill(10,100+side*5,1,"0.5"),fill(20,100+side*2,2,"1")])

class Day17Day19ExecutionTests(unittest.TestCase):
    def test_invalidation_variants(self):
        for side in (-1,1):
            for kind in STOP_KINDS:
                q=dict(decision=T,side=side,entry_reference=100,stop_kind=kind,
                  stop_reference=ref(100-side*2),stop_price=100-side*2.25,buffer_ticks=1,
                  target_reference=ref(100+side*4.5))
                r=review_invalidation(**q)
                self.assertEqual((r["stop_distance_ticks"],r["target_distance_ticks"],r["gross_reward_to_risk"]),(9,18,2))
                self.assertFalse(r["selection_verified"])
                self.assertFalse(r["execution_authorized"])
                for change in ({"stop_reference":ref(100-side*2,1)},{"stop_price":100-side*2},{"target_reference":ref(100)},{"buffer_ticks":0}):
                    with self.assertRaises(ValueError):review_invalidation(**(q|change))

    def test_partial_fee_allocation(self):
        for side in (-1,1):
            q=scenario(side);r=review_fills(**q)
            self.assertEqual((r["closed_contracts"],r["remaining_contracts"],r["closed_net_usd"]),(3,1,15))
            self.assertEqual((r["paid_fees_usd"],r["closed_allocated_fee_usd"],r["unallocated_entry_fee_usd"]),(3.5,3,.5))
            self.assertEqual(r["closed_gross_less_all_paid_fees_usd"],14.5)
            q["exit_fills"].append(fill(30,100-side,1,".5"))
            r=review_fills(**q)
            self.assertEqual((r["status"],r["remaining_contracts"],r["closed_net_usd"],r["paid_fees_usd"]),("closed_supplied_position",0,12,4))
            self.assertFalse(r["execution_authorized"])
            self.assertFalse(r["unrealized_pnl_computed"])

    def test_no_exit(self):
        q=scenario();q["exit_fills"]=[]
        r=review_fills(**q)
        self.assertEqual((r["remaining_contracts"],r["closed_net_usd"],r["unallocated_entry_fee_usd"]),(4,0,2))

    def test_limit_direction(self):
        for side in (-1,1):
            q=scenario(side);q["order"].update(type="limit",limit_price=100+side*.25)
            self.assertEqual(review_fills(**q)["entry_order_type"],"limit")
            q["order"]["limit_price"]=100-side*.25
            with self.assertRaisesRegex(ValueError,"limit"):review_fills(**q)
        q=scenario();q["order"]["limit_price"]=100
        with self.assertRaises(ValueError):review_fills(**q)

    def test_quantity_chronology_cost_and_tick(self):
        for invalid in (fill(30,100,2,0),fill(20,100,1,0),fill(100,100,1,0),
                        fill(30,100.000000001,1,0),fill(30,100,1,-1),fill(30,100,True,0)):
            q=scenario();q["exit_fills"].append(invalid)
            with self.assertRaises(ValueError):review_fills(**q)
        q=scenario();q["entry_fill"]["contracts"]=3
        with self.assertRaises(ValueError):review_fills(**q)
        q=scenario();q["entry_fill"]["known_at"]=T
        with self.assertRaises(ValueError):review_fills(**q)

    def test_reproduce_inventory(self):
        r=verify_current(build,PUBLIC)
        self.assertEqual(len(r["coverage"]),8)
        self.assertEqual(r["source_version"],"HISTORICAL_2025_ONLY")
        self.assertFalse(r["source_2026_rule_promoted"])
        self.assertEqual((r["signals"],r["backtest_trades"]),(0,0))
