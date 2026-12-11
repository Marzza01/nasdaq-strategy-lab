import unittest,tempfile
from datetime import date,datetime,timedelta
from pathlib import Path
from fede_live_market_calendar import review,snapshot
from fede_live_observer_store import ObserverStore
from fede_live_transport_supervisor import Supervisor
from test_fede_live_transport_supervisor import FakeTransport
from fede_2026_bound_context_review import digest

class MarketCalendarTests(unittest.TestCase):
    def r(self,day,session="NY_AM",contract="MNQZ2026"):
        return review(date.fromisoformat(day),session,contract)
    def test_roll_december_and_prior_evening(self):
        self.assertTrue(self.r("2026-12-11")["calendar_permits_observation"])
        r=self.r("2026-12-13","ASIA_PM","MNQH2027")
        self.assertTrue(r["calendar_permits_observation"])
        self.assertEqual(r["nominal_trading_date"],"2026-12-14")
        self.assertIn("contract_not_selected_lead",self.r("2026-12-14")["blockers"])
        self.assertTrue(self.r("2026-12-14",contract="MNQH2027")["calendar_permits_observation"])
    def test_expiration_exception(self):
        r=self.r("2026-06-18",contract="MNQM2026")
        self.assertEqual(r["listed_expiration_date"],"2026-06-18")
        self.assertIn("expiration_date_or_later",r["blockers"])
    def test_weekend_holiday_and_coverage(self):
        for d,s in (("2026-12-12","NY_AM"),("2026-12-11","ASIA_PM")):
            self.assertIn("regular_weekend_closed",self.r(d,s)["blockers"])
        self.assertIn("holiday_product_hours_unverified",self.r("2026-12-23","ASIA_PM","MNQH2027")["blockers"])
        self.assertIn("calendar_outside_snapshot",self.r("2028-01-03",contract="MNQH2028")["blockers"])
        self.assertEqual(self.r("2026-12-10")["calendar_sha256"],digest(snapshot()))
    def test_dst_and_windows(self):
        for d,offset in (("2026-10-30",13),("2026-11-02",14)):
            r=self.r(d)
            self.assertEqual(datetime.fromisoformat(r["start"]).hour,offset)
            self.assertEqual(datetime.fromisoformat(r["end"])-datetime.fromisoformat(r["prefix_start"]),timedelta(minutes=210))
    def test_supervisor_blocks_before_transport(self):
        for day,session,contract in (("2026-12-24","NY_AM","MNQH2027"),("2026-12-14","NY_AM","MNQZ2026")):
            with TemporaryStore(day,session,contract) as s:
                t=FakeTransport(s)
                q=Supervisor(s,t,now=lambda:s.observer.start)
                self.assertEqual(q.step()["status"],"calendar_blocked")
                self.assertEqual(t.calls,[]);self.assertEqual(s.count,0);self.assertIsNone(s.halt)
    def test_supervisor_waits_for_prefix(self):
        with TemporaryStore("2026-12-10","NY_AM","MNQZ2026") as s:
            t=FakeTransport(s)
            q=Supervisor(s,t,now=lambda:s.observer.prefix_start-timedelta(seconds=1))
            self.assertEqual(q.step()["status"],"awaiting_session_prefix")
            self.assertEqual(t.calls,[])
    def test_supervisor_permits_normal_session(self):
        with TemporaryStore("2026-12-10","NY_AM","MNQZ2026") as s:
            t=FakeTransport(s);t.identity={"feed_id":"fixture","contract":"MNQZ2026"}
            t.queue=[t.bar(0)]
            q=Supervisor(s,t,now=lambda:s.observer.prefix_start+timedelta(seconds=30))
            self.assertEqual(q.step()["status"],"accepted")

class TemporaryStore:
    def __init__(self,day,session,contract):self.day=day;self.session=session;self.contract=contract
    def __enter__(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.s=ObserverStore(Path(self.tmp.name)/"obs.db",day=date.fromisoformat(self.day),session=self.session,contract=self.contract,feed_id="fixture",input_kind="external_unverified")
        return self.s
    def __exit__(self,*args):self.s.close();self.tmp.cleanup()
