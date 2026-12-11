import unittest,tempfile
from pathlib import Path
from datetime import date,timedelta
from fede_live_observer_store import ObserverStore,normalize_platform_bar
from test_fede_live_observer import row
CFG=dict(day=date(2026,10,1),session="NY_AM",feed_id="fixture",contract="MNQZ2026",input_kind="synthetic_test")
class StoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.path=Path(self.tmp.name)/"session.db"
    def test_restart_and_duplicate(self):
        with ObserverStore(self.path,**CFG) as s:
            a=row(s.observer,0);first=s.ingest(a)
            self.assertEqual(first["status"],"accepted")
            self.assertEqual(s.ingest(a)["status"],"duplicate_exact");before=s.status()
        with ObserverStore(self.path,**CFG) as s:
            self.assertEqual(before,s.status())
            self.assertEqual(s.ingest(a)["output"],first["output"])
            s.ingest(row(s.observer,1));self.assertEqual(s.count,2)
    def test_durable_halt(self):
        for i,duplicate in enumerate((True,False)):
            p=self.path.with_name(str(i)+".db")
            with ObserverStore(p,**CFG) as s:
                a=row(s.observer,0);s.ingest(a)
                q=row(s.observer,0 if duplicate else 2);q["volume"]=4
                with self.assertRaises(ValueError):s.ingest(q)
                self.assertIsNotNone(s.status()["halt"]);self.assertEqual(s.count,1)
            with ObserverStore(p,**CFG) as s:
                self.assertIsNotNone(s.halt)
                with self.assertRaisesRegex(ValueError,"Durable halt"):s.ingest(row(s.observer,1))
    def test_integrity_and_config(self):
        with ObserverStore(self.path,**CFG) as s:s.ingest(row(s.observer,0))
        with self.assertRaisesRegex(ValueError,"configuration"):ObserverStore(self.path,**dict(CFG,contract="MNQH2027"))
        with ObserverStore(self.path,**CFG) as s:s.db.execute("UPDATE observer_events SET output='{}'")
        with self.assertRaisesRegex(ValueError,"integrity"):ObserverStore(self.path,**CFG)
    def test_concurrent_writer(self):
        with ObserverStore(self.path,**CFG) as a,ObserverStore(self.path,**CFG) as b:
            a.ingest(row(a.observer,0))
            with self.assertRaisesRegex(ValueError,"Concurrent writer"):b.ingest(row(b.observer,0))
            self.assertTrue(b.poisoned)
    def test_platform_close_clock(self):
        with ObserverStore(self.path,**CFG) as s:
            r=row(s.observer,0);raw={k:v for k,v in r.items() if k!="start"}
            raw.update(close_at=(r["start"]+timedelta(seconds=30)).isoformat(),received_at=r["received_at"].isoformat(),seconds=30,finalized=True)
            self.assertEqual(normalize_platform_bar(raw,feed_id="fixture",contract="MNQZ2026"),r)
            s.ingest(normalize_platform_bar(raw,feed_id="fixture",contract="MNQZ2026"))
            for k,v in (("finalized",False),("seconds",60),("close_at","2026-10-01T12:00:00"),("contract","MNQH2027")):
                q=dict(raw);q[k]=v
                with self.assertRaises(ValueError):normalize_platform_bar(q,feed_id="fixture",contract="MNQZ2026")

    def test_transport_fault_and_stale_boundary(self):
        for reason in ("disconnected","stale_data","invalid_platform_message"):
            p=self.path.with_name(reason+".db")
            with ObserverStore(p,**CFG) as s:
                s.ingest(row(s.observer,0))
                next_close=s.observer.prefix_start+timedelta(seconds=60)
                self.assertEqual(s.check_health(now=next_close+timedelta(seconds=5),max_lag_seconds=5),"awaiting_bar")
                if reason=="stale_data":
                    self.assertEqual(s.check_health(now=next_close+timedelta(seconds=6),max_lag_seconds=5),"halted")
                elif reason=="invalid_platform_message":
                    with self.assertRaises(ValueError):s.ingest_platform({})
                else:s.halt_transport(reason)
                self.assertEqual(s.halt,"transport:"+reason)
            with ObserverStore(p,**CFG) as s:
                self.assertEqual(s.count,1)
                self.assertEqual(s.halt,"transport:"+reason)
                with self.assertRaisesRegex(ValueError,"Durable halt"):s.ingest(row(s.observer,1))

    def test_nested_output_roundtrip(self):
        from unittest.mock import patch
        with ObserverStore(self.path,**CFG) as s:
            a=row(s.observer,0)
            # Explicitly exercise nested tuples from geometry context in the store boundary.
            real=s.observer.ingest
            def nested(q):
                result=real(q);result["fixture_nested"]=[(1,2)];return result
            with patch.object(s.observer,"ingest",side_effect=nested):
                result=s.ingest(a)["output"]
            self.assertEqual(result["fixture_nested"],[[1,2]])
            self.assertEqual(result,s.ingest(a)["output"])

    def recovery_rows(self,s,indices,now):
        result=[]
        for i in indices:
            r=row(s.observer,i)
            raw={k:v for k,v in r.items() if k!="start"}
            raw.update(close_at=(r["start"]+timedelta(seconds=30)).isoformat(),received_at=now.isoformat(),seconds=30,finalized=True)
            result.append(raw)
        return result

    def test_atomic_recovery_and_restart(self):
        with ObserverStore(self.path,**CFG) as s:
            s.ingest(row(s.observer,0));s.halt_transport("disconnected")
            now=s.observer.prefix_start+timedelta(seconds=125)
            raw=self.recovery_rows(s,range(1,4),now);before=s.status()
            with self.assertRaises(ValueError):s.recover(raw[:-1],now=now,evidence_ref="fixture")
            bad=[dict(x) for x in raw];bad[1]["volume"]=0
            with self.assertRaises(ValueError):s.recover(bad,now=now,evidence_ref="fixture")
            self.assertEqual(before,s.status())
            self.assertEqual(s.db.execute("SELECT count(*) FROM observer_events").fetchone()[0],1)
            result=s.recover(raw,now=now,evidence_ref="fixture")
            self.assertEqual(result["payload"]["recovered_bars"],3)
            self.assertFalse(result["payload"]["retroactive_signals_authorized"])
            self.assertEqual(s.count,4);self.assertIsNone(s.halt)
        with ObserverStore(self.path,**CFG) as s:
            self.assertEqual(s._recovery_history(),[result])
            self.assertEqual(s.ingest(row(s.observer,4))["status"],"accepted")

    def test_recovery_never_clears_conflict_or_old_receipt(self):
        with ObserverStore(self.path,**CFG) as s:
            s.ingest(row(s.observer,0));s.halt_transport("stale_data")
            now=s.observer.prefix_start+timedelta(seconds=65)
            raw=self.recovery_rows(s,[1],now)
            raw[0]["received_at"]=(now-timedelta(seconds=1)).isoformat()
            with self.assertRaisesRegex(ValueError,"receipt"):s.recover(raw,now=now,evidence_ref="fixture")
            raw=self.recovery_rows(s,[1],now)
            s.recover(raw,now=now,evidence_ref="fixture")
            bad=row(s.observer,0);bad["volume"]=4
            with self.assertRaises(ValueError):s.ingest(bad)
            with self.assertRaisesRegex(ValueError,"recoverable"):s.recover([],now=now,evidence_ref="fixture")

    def test_recovery_integrity_and_v1_upgrade(self):
        with ObserverStore(self.path,**CFG) as s:
            s.ingest(row(s.observer,0))
            s.db.execute("DROP TABLE observer_recoveries")
            s.db.execute("PRAGMA user_version=1")
        with ObserverStore(self.path,**CFG) as s:
            self.assertEqual(s.count,1)
            self.assertEqual(s.db.execute("PRAGMA user_version").fetchone()[0],2)
            s.halt_transport("disconnected")
            now=s.observer.prefix_start+timedelta(seconds=65)
            s.recover(self.recovery_rows(s,[1],now),now=now,evidence_ref="fixture")
            s.db.execute("UPDATE observer_recoveries SET payload='{}'")
        with self.assertRaisesRegex(ValueError,"integrity"):ObserverStore(self.path,**CFG)
