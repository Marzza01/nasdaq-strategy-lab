import unittest
import json
from datetime import datetime,timedelta,timezone
from fede_2026_management_event_review import review,build,PUBLIC,ORDER

T=datetime(2026,8,19,13,47,tzinfo=timezone.utc)
def event(i,price,known=None):
    return {"at":T+timedelta(seconds=i),"known_at":T+timedelta(seconds=i if known is None else known),
            "evidence_ref":"synthetic-fixture","price":price}

def plan(side=1):
    return dict(as_of=T+timedelta(seconds=120),entry_fill=event(0,100),side=side,
        initial_stop=100-side*5,target=100+side*10,intermediate=100+side*4,contracts=3,
        commission_per_contract="1.51",modeled_exit_slippage_ticks=1,events={})

def chain(side=1,offset=0):
    return dict(zip(ORDER,[event(15,100+side*4),event(25,100+side*offset),
                            event(35,100+side*offset),event(45,100+side*offset)]))

class ManagementEventTests(unittest.TestCase):
    def test_stages_and_ack(self):
        for side in (-1,1):
            q=plan(side)
            for i,(k,v) in enumerate(chain(side).items()):
                q["events"][k]=v
                r=review(**q)
                self.assertEqual(r["status"],k)
                self.assertEqual(r["acknowledged_stop_reference"],100 if i==3 else q["initial_stop"])
                self.assertEqual(r["stop_change_acknowledged"],i==3)
                self.assertEqual(r["modeled_net_at_acknowledged_stop_usd"],-6.03 if i==3 else None)
                self.assertFalse(r["execution_authorized"])

    def test_cost_covering_vs_exit_fill(self):
        for side in (-1,1):
            q=plan(side);q["events"]=chain(side,1.25)
            r=review(**q)
            self.assertEqual(r["minimum_cost_covering_offset_ticks"],5)
            self.assertEqual(r["theoretical_cost_covering_reference"],100+side*1.25)
            self.assertEqual(r["modeled_net_at_acknowledged_stop_usd"],1.47)
            q["events"]["exit_fill"]=event(60,100+side*.75)
            r=review(**q)
            self.assertEqual(r["net_from_supplied_full_exit_fill_usd"],-.03)
            self.assertFalse(r["stop_amendment_authorized"])

    def test_exit_before_ack(self):
        q=plan();q["events"]=chain();q["events"].pop("amendment_acknowledged")
        q["events"]["exit_fill"]=event(40,95)
        r=review(**q)
        self.assertFalse(r["stop_change_acknowledged"])
        self.assertEqual(r["net_from_supplied_full_exit_fill_usd"],-34.53)
        q["events"]["amendment_acknowledged"]=event(45,100)
        with self.assertRaises(ValueError):review(**q)

    def test_missing_and_out_of_order(self):
        for key in ("intermediate_touch","move_decision","amendment_request"):
            q=plan();q["events"]=chain();q["events"].pop(key)
            with self.assertRaises(ValueError):review(**q)
        q=plan();q["events"]=chain();q["events"]["move_decision"]=event(15,100)
        with self.assertRaisesRegex(ValueError,"causally established"):review(**q)
        q=plan();q["events"]=chain();q["events"]["intermediate_touch"]=event(15,104,30)
        with self.assertRaisesRegex(ValueError,"causally established"):review(**q)

    def test_invalid_events(self):
        for key,val in (("intermediate_touch",event(15,103.75)),("amendment_request",event(35,100.25)),
                        ("move_decision",event(25,110)),("move_decision",event(25,94)),
                        ("amendment_acknowledged",event(45,100,121))):
            q=plan();q["events"]=chain();q["events"][key]=val
            with self.assertRaises(ValueError):review(**q)
        q=plan();q["events"]=chain();q["events"]["exit_fill"]=event(60,99,59)
        with self.assertRaises(ValueError):review(**q)

    def test_source_not_promoted(self):
        r=build()
        self.assertEqual(r,json.loads(PUBLIC.read_text(encoding="utf-8")))
        self.assertTrue(all(v is None for v in r["manual_actual_events"].values()))
        self.assertFalse(r["source_broker_records_available"])
        self.assertEqual((r["signals"],r["backtest_trades"]),(0,0))
