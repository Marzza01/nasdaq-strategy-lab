import unittest,tempfile
from pathlib import Path
from datetime import timedelta
from fede_live_observer_store import ObserverStore
from fede_live_transport_supervisor import Supervisor
from test_fede_live_observer_store import CFG
from test_fede_live_observer import row

class FakeTransport:
    def __init__(self,s):
        self.s=s;self.calls=[];self.queue=[];self.bars=[];self.identity={"feed_id":"fixture","contract":"MNQZ2026"}
    def connect(self):
        self.calls.append("connect");return self.identity
    def receive(self,timeout_seconds):
        self.calls.append(("receive",timeout_seconds))
        x=self.queue.pop(0) if self.queue else None
        if isinstance(x,Exception):raise x
        return x
    def fetch(self,start,end):
        self.calls.append(("fetch",start,end));return self.bars
    def bar(self,i):
        r=row(self.s.observer,i);r.pop("received_at");r["close_at"]=(r.pop("start")+timedelta(seconds=30)).isoformat()
        return dict(r,seconds=30,finalized=True)

class SupervisorTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.p=Path(self.tmp.name)/"obs.db";self.s=ObserverStore(self.p,**CFG);self.addCleanup(self.s.close)
        self.f=FakeTransport(self.s);self.t=self.s.observer.prefix_start
        self.sup=Supervisor(self.s,self.f,now=lambda:self.t)
    def at(self,n):self.t=self.s.observer.prefix_start+timedelta(seconds=n)
    def test_disconnect_backfill_and_resume(self):
        self.at(30);self.f.queue=[self.f.bar(0)]
        self.assertEqual(self.sup.step()["status"],"accepted")
        self.at(31);self.f.queue=[OSError("fixture")]
        self.assertEqual(self.sup.step()["status"],"disconnected")
        self.at(95);self.f.bars=[self.f.bar(1),self.f.bar(2)]
        r=self.sup.step();self.assertEqual(r["status"],"recovered")
        self.assertEqual(r["recovery"]["payload"]["recovered_bars"],2)
        self.assertIn(("fetch",self.s.observer.prefix_start+timedelta(seconds=30),self.s.observer.prefix_start+timedelta(seconds=90)),self.f.calls)
        self.at(120);self.f.queue=[self.f.bar(3)]
        self.assertEqual(self.sup.step()["status"],"accepted")
        self.assertEqual(self.s.count,4)
    def test_zero_gap_twice_and_restart(self):
        self.at(30);self.f.queue=[self.f.bar(0)];self.sup.step()
        for n in (31,32):
            self.at(n);self.f.queue=[OSError("fixture")];self.sup.step()
            r=self.sup.step();self.assertEqual(r["recovery"]["payload"]["recovered_bars"],0)
        self.assertEqual(self.s.count,1)
        with ObserverStore(self.p,**CFG) as other:
            self.assertEqual(len(other._recovery_history()),2);self.assertIsNone(other.halt)
        self.assertFalse(any(isinstance(x,tuple) and x[0]=="fetch" for x in self.f.calls))
    def test_incomplete_recovery_remains_halted(self):
        self.at(65);self.f.bars=[self.f.bar(0)]
        with self.assertRaisesRegex(ValueError,"every missing"):self.sup.step()
        self.assertEqual(self.s.count,0);self.assertIsNotNone(self.s.halt)
        self.f.bars.append(self.f.bar(1));self.assertEqual(self.sup.step()["status"],"recovered")
    def test_clock_moves_during_fetch(self):
        self.at(65);self.f.bars=[self.f.bar(0),self.f.bar(1)]
        old=self.f.fetch
        def fetch(a,b):
            result=old(a,b);self.at(91);return result
        self.f.fetch=fetch
        self.assertEqual(self.sup.step()["status"],"recovery_window_advanced")
        self.assertEqual(self.s.count,0);self.assertIsNotNone(self.s.halt)
        self.f.fetch=old;self.f.bars.append(self.f.bar(2))
        self.assertEqual(self.sup.step()["status"],"recovered")
    def test_wrong_identity_and_receipt(self):
        self.f.identity["contract"]="MNQH2027"
        with self.assertRaisesRegex(ValueError,"identity"):self.sup.step()
        self.assertEqual(self.s.halt,"transport:invalid_platform_message")
        self.assertEqual(self.sup.step()["status"],"manual_reconciliation_required")
    def test_receipt_from_transport_rejected(self):
        self.at(30);self.f.queue=[dict(self.f.bar(0),received_at=self.t.isoformat())]
        with self.assertRaisesRegex(ValueError,"receipt"):self.sup.step()
        self.assertEqual(self.s.count,0);self.assertEqual(self.s.halt,"transport:invalid_platform_message")

    def test_wrong_identity_during_recovery_escalates_halt(self):
        self.s.halt_transport("disconnected")
        self.f.identity["contract"]="MNQH2027"
        with self.assertRaisesRegex(ValueError,"identity"):self.sup.step()
        self.assertEqual(self.s.halt,"transport:invalid_platform_message")
        self.f.identity["contract"]="MNQZ2026"
        self.assertEqual(self.sup.step()["status"],"manual_reconciliation_required")
