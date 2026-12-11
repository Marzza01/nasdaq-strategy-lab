import unittest,tempfile,json,sys
from datetime import date,datetime,timezone,timedelta
from pathlib import Path
from unittest.mock import patch
from fede_ninjatrader_preflight import inspect,ROOT
from fede_ninjatrader_spool import FEED
from fede_ninjatrader_capture import main

class PreflightTests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup)
        self.root=Path(t.name);self.spool=self.root/"spool";self.spool.mkdir()
        self.now=datetime(2026,12,10,12,0,tzinfo=timezone.utc)
        self.p=dict(kind="declared_provider_permission",feed_id=FEED,contract="MNQZ2026",
            expires_at="2026-12-11T00:00:00+00:00",evidence_ref="synthetic_only",
            local_export=True,local_storage=True,programmatic_analysis=True,no_real_orders=True)
        self.permission=self.root/"permission.json";self.permission.write_text(json.dumps(self.p))
        self.db=self.root/"capture.db"
        self.args=dict(day=date(2026,12,10),session="NY_AM",contract="MNQZ2026",db=self.db,
            spool=self.spool,permission_path=self.permission,permission=self.p,now=self.now)
    def test_read_only(self):
        r=inspect(**self.args)
        self.assertTrue(r["local_startup_checks_passed"])
        self.assertEqual(r["phase"],"before_prefix")
        for k in ("provider_entitlement_verified","native_exporter_verified","demo_account_verified","execution_authorized"):
            self.assertFalse(r[k])
        self.assertFalse(self.db.exists())
    def test_blockers(self):
        (self.spool/"FAULT").touch()
        r=inspect(**self.args)
        self.assertIn("exporter_fault_present",r["blockers"])
        self.assertFalse(r["local_startup_checks_passed"])
        (self.spool/"FAULT").unlink()
        r=inspect(**dict(self.args,permission=dict(self.p,expires_at="2026-12-10T15:00:00+00:00")))
        self.assertIn("declared_permission_expires_before_session_end",r["blockers"])
        r=inspect(**dict(self.args,day=date(2026,12,12)))
        self.assertIn("regular_weekend_closed",r["blockers"])
        r=inspect(**dict(self.args,now=self.now+timedelta(hours=5)))
        self.assertIn("session_ended_without_existing_database",r["blockers"])
    def test_paths_permissions(self):
        for change in (dict(db=ROOT/"unused.db"),dict(db=self.spool/"capture.db"),
            dict(db=self.permission),dict(db=self.root/"missing"/"capture.db"),
            dict(permission=dict(self.p,local_export=False)),dict(permission=[])):
            with self.assertRaises(ValueError):inspect(**dict(self.args,**change))
        self.assertFalse(self.db.exists())
    def test_cli_no_capture(self):
        argv=["capture","--db",str(self.db),"--spool",str(self.spool),"--permission",str(self.permission),
            "--day","2026-12-10","--session","NY_AM","--contract","MNQZ2026"]
        with patch("fede_ninjatrader_capture.datetime") as dt,patch("fede_ninjatrader_capture.ObserverStore") as store,patch("builtins.print"):
            dt.now.return_value=self.now
            with patch.object(sys,"argv",argv+["--preflight"]):self.assertEqual(main(),0)
            (self.spool/"FAULT").touch()
            with patch.object(sys,"argv",argv+["--preflight"]):self.assertEqual(main(),2)
            with patch.object(sys,"argv",argv+["--steps","1"]):
                with self.assertRaisesRegex(ValueError,"Local startup blocked"):main()
            (self.spool/"FAULT").unlink()
            self.permission.write_text(json.dumps(dict(self.p,local_storage=False)))
            with patch.object(sys,"argv",argv+["--steps","1"]):
                with self.assertRaises(ValueError):main()
            store.assert_not_called()
        self.assertFalse(self.db.exists())
