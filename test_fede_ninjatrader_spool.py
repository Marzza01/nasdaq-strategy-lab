import unittest,tempfile
from datetime import date,timedelta
from pathlib import Path
from fede_live_observer_store import ObserverStore
from fede_live_transport_supervisor import Supervisor
from fede_ninjatrader_spool import NinjaTraderSpool,FEED

class SpoolTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name);self.s=ObserverStore(self.root/"obs.db",day=date(2026,12,10),session="NY_AM",feed_id=FEED,contract="MNQZ2026",input_kind="external_unverified");self.addCleanup(self.s.close)
        self.t=self.s.observer.prefix_start
        self.p=dict(kind="declared_provider_permission",feed_id=FEED,contract="MNQZ2026",expires_at=self.s.observer.end.isoformat(),evidence_ref="synthetic_fixture_only",local_export=True,local_storage=True,programmatic_analysis=True,no_real_orders=True)
        self.a=NinjaTraderSpool(self.s,self.root,permission=self.p,now=lambda:self.t)
    def write(self,i,mode,volume=3):
        t=self.s.observer.prefix_start+timedelta(seconds=30*(i+1));k=t.strftime("%Y%m%dT%H%M%SZ")
        p=self.root/f"MNQZ2026_{k}.{mode}.bar"
        p.write_text(f"MNQZ2026,{k},400,404,396,400,{volume}",encoding="utf-8")
        return p
    def test_integrated_history_realtime(self):
        self.write(0,"historical");self.write(1,"historical");self.t+=timedelta(seconds=65)
        q=Supervisor(self.s,self.a,now=lambda:self.t)
        self.assertEqual(q.step()["status"],"recovered");self.assertEqual(self.s.count,2)
        self.write(2,"realtime");self.t+=timedelta(seconds=25)
        self.assertEqual(q.step()["status"],"accepted");self.assertEqual(self.s.count,3)
    def test_conflict_and_fault(self):
        self.write(0,"historical");self.write(0,"realtime",4);self.t+=timedelta(seconds=30)
        q=Supervisor(self.s,self.a,now=lambda:self.t)
        with self.assertRaisesRegex(ValueError,"Conflicting"):q.step()
        self.assertEqual(self.s.count,0)
        (self.root/"FAULT").write_text("fixture")
        with self.assertRaisesRegex(ValueError,"fault"):self.a.connect()
    def test_permission_scope(self):
        for p in (dict(self.p,local_storage=False),dict(self.p,expires_at=self.t.isoformat()),dict(self.p,contract="MNQH2027")):
            with self.assertRaises(ValueError):NinjaTraderSpool(self.s,self.root,permission=p,now=lambda:self.t)
    def test_incomplete_backfill(self):
        self.write(0,"historical");self.t+=timedelta(seconds=65)
        q=Supervisor(self.s,self.a,now=lambda:self.t)
        with self.assertRaisesRegex(ValueError,"every missing"):q.step()
        self.assertEqual(self.s.count,0);self.assertIsNotNone(self.s.halt)
    def test_historical_not_normal_receipt(self):
        self.write(0,"historical");self.t+=timedelta(seconds=30)
        self.assertIsNone(self.a.receive(1))
        self.assertEqual(self.s.count,0)

    def test_conflicting_backfill_blocks_recovery(self):
        self.write(0,"historical");self.write(0,"realtime",4)
        self.t+=timedelta(seconds=65)
        q=Supervisor(self.s,self.a,now=lambda:self.t)
        with self.assertRaisesRegex(ValueError,"Conflicting"):q.step()
        self.assertEqual(self.s.halt,"transport:invalid_platform_message")
        self.assertEqual(q.step()["status"],"manual_reconciliation_required")
