"""Ensure legacy v14 guard clock classification matches root source clock."""
import unittest,sys
from pathlib import Path
from datetime import datetime,timedelta,timezone
from fede_2026_source_schedule import review_source_schedule,NY,SOURCE_WINDOWS

class ClockAlignmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.directory=Path(__file__).resolve().parent/"Fede/Research_Package_v14/Docs Modelo de Fede"
        sys.path.insert(0,str(cls.directory))
        from fede_2026_strategy_guard import Definitive2026StrategyGuard,SESSION_WINDOWS,Session,SessionPhase
        cls.guard=Definitive2026StrategyGuard
        cls.windows=SESSION_WINDOWS;cls.Session=Session;cls.Phase=SessionPhase
    @classmethod
    def tearDownClass(cls):sys.path.remove(str(cls.directory))
    def test_windows_match_source(self):
        for session,name in ((self.Session.ASIA,"asia_pm_2000_2130"),(self.Session.NY_AM,"ny_am_0930_1100")):
            w=self.windows[session]
            self.assertEqual((w.start,w.end),SOURCE_WINDOWS[name])
            self.assertEqual(w.preparation_minutes,15)
    def test_minute_alignment_summer_winter_dst_transition(self):
        for day in ((2026,8,20),(2026,12,6),(2026,3,8),(2026,11,1)):
            start=datetime(*day,tzinfo=timezone.utc)
            for minute in range(48*60):
                ts=start+timedelta(minutes=minute)
                expected=review_source_schedule(ts)
                for session,name in ((self.Session.ASIA,"asia_pm_2000_2130"),(self.Session.NY_AM,"ny_am_0930_1100")):
                    result=self.guard.evaluate_session_timing(session,ts)
                    self.assertEqual(result.local_timestamp,ts.astimezone(NY))
                    if expected["source_window"]==name:
                        phase=self.Phase.ACTIVE if expected["phase"]=="operating_window" else self.Phase.PREPARATION
                        self.assertEqual(result.phase,phase)
                    else:self.assertIn(result.phase,(self.Phase.OUTSIDE,self.Phase.CLOSED))
    def test_evening_clock_does_not_admit_or_reserve_trade(self):
        guard=self.guard()
        ts=datetime(2026,8,21,0,15,tzinfo=timezone.utc)
        try:
            result=guard.request_trade(trade_id="synthetic",session=self.Session.ASIA,timestamp=ts,
                instrument="MNQ",risk_fraction="0.005",model_adjudication=None,clear_target=True,day_conditions_good=True)
            self.assertFalse(result.allowed)
            self.assertEqual(result.code,"ASIA_INTEGRATION_BLOCKED")
            self.assertIsNone(guard.snapshot(session=self.Session.ASIA,timestamp=ts).trade_id)
        finally:guard.close()
