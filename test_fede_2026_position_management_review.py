import unittest,json
from fede_review_manifest_integrity import verify_current
from datetime import timedelta
from copy import deepcopy
from fede_2026_position_management_review import review,build,PUBLIC
from test_fede_2026_management_event_review import T,event,chain

def execution(i,price,contracts,fee="0.75",known=None):
    return {**event(i,price,known), "contracts":contracts,"commission_usd":fee}

def fixture(side=1):
    return dict(as_of=T+timedelta(seconds=120),side=side,
        order={"type":"market","requested_at":T-timedelta(seconds=1),"limit_price":None,"contracts":3,"evidence_ref":"synthetic"},
        entry_fill=execution(0,100,3,"2.25"),exit_fills=[],
        plan={"initial_stop":100-side*5,"final_target":100+side*10,"intermediate":100+side*4,
              "known_at":T-timedelta(seconds=1),"evidence_ref":"synthetic"},
        events={})

class PositionTests(unittest.TestCase):
    def test_optional_management_no_intermediate(self):
        q=fixture();q["plan"]["intermediate"]=None
        r=review(**q)
        self.assertEqual(r["reported_remaining_contracts"],3)
        self.assertEqual(r["open_position_stop_reference_ticks"],380)
        self.assertIsNone(r["source_requires_move_at_intermediate"])
        self.assertIsNone(r["broker_protected_contracts"])
        self.assertFalse(r["execution_authorized"])
    def test_partial_before_and_after_amendment(self):
        for side in (-1,1):
            q=fixture(side);q["events"]=chain(side)
            q["exit_fills"]=[execution(20,100+side*4,1),execution(50,100+side*6,1)]
            r=review(**q)
            self.assertEqual([x["remaining_reported_contracts"] for x in r["management_timeline"]],[3,2,2,2])
            self.assertEqual(r["reported_remaining_contracts"],1)
            self.assertEqual(r["open_position_stop_reference_ticks"],400)
            self.assertTrue(r["stop_change_reported_acknowledged"])
            self.assertEqual(r["fill_accounting"]["closed_net_usd"],17)
            self.assertIsNone(r["broker_protected_contracts"])
            self.assertFalse(r["source_partial_schedule_confirmed"])
    def test_full_exit_before_ack(self):
        q=fixture();q["events"]=chain();q["events"].pop("amendment_acknowledged")
        q["exit_fills"]=[execution(40,95,3,"2.25")]
        r=review(**q)
        self.assertEqual(r["status"],"closed_supplied_position")
        self.assertIsNone(r["open_position_stop_reference_ticks"])
        self.assertEqual(r["last_reported_stop_reference_ticks"],380)
        self.assertFalse(r["stop_change_reported_acknowledged"])
        q["events"]=chain()
        with self.assertRaisesRegex(ValueError,"after full exit"):review(**q)
    def test_same_clock_and_late_exit_evidence(self):
        q=fixture();q["events"]=chain()
        q["exit_fills"]=[execution(25,104,1)]
        with self.assertRaisesRegex(ValueError,"Same-clock"):review(**q)
        q["exit_fills"]=[execution(20,104,1,known=26)]
        with self.assertRaisesRegex(ValueError,"not known"):review(**q)
    def test_partial_exit_does_not_trigger_stop_move(self):
        q=fixture();q["exit_fills"]=[execution(20,104,1)]
        r=review(**q)
        self.assertEqual(r["management_timeline"],[])
        self.assertFalse(r["stop_change_reported_acknowledged"])
        self.assertEqual(r["open_position_stop_reference_ticks"],380)
    def test_touch_and_request_not_ack(self):
        q=fixture();q["events"]=chain();q["events"].pop("amendment_acknowledged")
        r=review(**q)
        self.assertEqual(r["open_position_stop_reference_ticks"],380)
        self.assertFalse(r["stop_change_reported_acknowledged"])
    def test_plan_and_reference_required(self):
        q=fixture();q["plan"]["known_at"]=T+timedelta(seconds=1)
        with self.assertRaisesRegex(ValueError,"not available"):review(**q)
        q=fixture();q["plan"]["intermediate"]=None;q["events"]=chain()
        with self.assertRaisesRegex(ValueError,"explicit intermediate"):review(**q)
        q=fixture();q["plan"]["intermediate"]=111
        with self.assertRaisesRegex(ValueError,"Invalid intermediate"):review(**q)
    def test_quantity_overflow(self):
        q=fixture();q["exit_fills"]=[execution(20,104,2),execution(30,106,2)]
        with self.assertRaises(ValueError):review(**q)
    def test_no_mutation_or_source_promotion(self):
        q=fixture();before=deepcopy(q);review(**q);self.assertEqual(q,before)
        r=verify_current(build,PUBLIC)
        self.assertTrue(all(x is None for x in r["actual_event_inputs"].values()))
        self.assertEqual(r["source_rules_promoted"],0)
        self.assertEqual(r["actual_trades_inferred"],0)
