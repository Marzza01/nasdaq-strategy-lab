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

    def history_fixture(self):
        from fede_2026_model_review_contract import htf_history_ranges
        from fede_2026_bound_context_review import digest
        from fede_live_observer import Observer
        o=Observer(day=self.args["day"],session="NY_AM",feed_id=FEED,
            contract="MNQZ2026",input_kind="external_unverified")
        p=dict(config_sha256=o.config_sha256,input_kind="external_unverified",feed_id=FEED,
            contract="MNQZ2026",provenance="declared_same_contract_unverified",
            prefix_start=o.prefix_start.isoformat(),available_at=(o.start+timedelta(seconds=1)).isoformat(),minutes=[])
        for start,end in htf_history_ranges(o.prefix_start):
            for i in range((end-start)//timedelta(minutes=1)):
                p["minutes"].append([(start+timedelta(minutes=i)).isoformat(),400,404,396,400])
        return o,dict(payload=p,payload_sha256=digest(p))

    def test_history_validation_before_capture(self):
        from copy import deepcopy
        from fede_2026_bound_context_review import digest
        o,h=self.history_fixture();path=self.root/"history.json"
        path.write_text(json.dumps(h))
        args=dict(self.args,history_path=path,now=o.start+timedelta(seconds=2))
        r=inspect(**args)
        self.assertTrue(r["history_content_validated"])
        self.assertEqual(r["history_sha256"],h["payload_sha256"])
        self.assertEqual(r["history_minutes"],len(h["payload"]["minutes"]))
        self.assertFalse(r["provider_entitlement_verified"])
        with self.assertRaisesRegex(ValueError,"unavailable"):inspect(**dict(args,now=o.start))
        for key,value in (("contract","MNQH2027"),("config_sha256","other"),("provenance","synthetic_test"),
                ("minutes",h["payload"]["minutes"][:-1]),("minutes",h["payload"]["minutes"]+[h["payload"]["minutes"][-1]])):
            bad=deepcopy(h);bad["payload"][key]=value;bad["payload_sha256"]=digest(bad["payload"])
            path.write_text(json.dumps(bad))
            with self.assertRaises(ValueError):inspect(**args)
        h["payload_sha256"]="bad";path.write_text(json.dumps(h))
        with self.assertRaisesRegex(ValueError,"integrity"):inspect(**args)
        self.assertFalse(self.db.exists())

    def test_history_capture_cutoff(self):
        o,h=self.history_fixture();path=self.root/"history.json";path.write_text(json.dumps(h))
        argv=["capture","--db",str(self.db),"--spool",str(self.spool),"--permission",str(self.permission),
            "--day","2026-12-10","--session","NY_AM","--contract","MNQZ2026","--htf-history",str(path),"--steps","2"]
        outputs=[dict(status="accepted",observation=dict(payload=dict(cut=t.isoformat()))) for t in
            (o.start,o.start+timedelta(minutes=1))]
        with patch("fede_ninjatrader_capture.datetime") as dt,patch("fede_ninjatrader_capture.ObserverStore") as store,patch("fede_ninjatrader_capture.NinjaTraderSpool"),patch("fede_ninjatrader_capture.Supervisor") as sup,patch("fede_ninjatrader_capture.observer_m1_review",return_value=[]) as review,patch("builtins.print"),patch("fede_ninjatrader_capture.time.sleep"),patch.object(sys,"argv",argv):
            dt.now.return_value=o.start+timedelta(seconds=2)
            dt.fromisoformat.side_effect=datetime.fromisoformat
            s=store.return_value.__enter__.return_value;s.count=0;s.halt=None
            sup.return_value.step.side_effect=outputs
            main()
            self.assertIsNone(review.call_args_list[0].kwargs["htf_history"])
            self.assertEqual(review.call_args_list[1].kwargs["htf_history"],h)

    def test_changed_history_blocks_database_open(self):
        o,h=self.history_fixture();path=self.root/"history.json";path.write_text(json.dumps(h))
        argv=["capture","--db",str(self.db),"--spool",str(self.spool),"--permission",str(self.permission),
            "--day","2026-12-10","--session","NY_AM","--contract","MNQZ2026","--htf-history",str(path),"--steps","1"]
        def mutate(**kw):
            r=inspect(**kw);path.write_text("{}");return r
        with patch("fede_ninjatrader_capture.datetime") as dt,patch("fede_ninjatrader_capture.ObserverStore") as store,patch("fede_ninjatrader_preflight.inspect",side_effect=mutate),patch.object(sys,"argv",argv):
            dt.now.return_value=o.start+timedelta(seconds=2)
            with self.assertRaisesRegex(ValueError,"changed after preflight"):main()
            store.assert_not_called()
        self.assertFalse(self.db.exists())

    def make_database(self):
        from fede_live_observer_store import ObserverStore
        with ObserverStore(self.db,day=self.args["day"],session="NY_AM",feed_id=FEED,
                contract="MNQZ2026",input_kind="external_unverified") as s:
            t=s.observer.prefix_start
            s.ingest(dict(start=t,received_at=t+timedelta(seconds=30),feed_id=FEED,
                contract="MNQZ2026",open_ticks=400,high_ticks=404,low_ticks=396,close_ticks=400,volume=3))
            s.halt_transport("stale_data")
            close=t+timedelta(seconds=60)
            s.recover([dict(close_at=close.isoformat(),received_at=close.isoformat(),feed_id=FEED,
                contract="MNQZ2026",open_ticks=400,high_ticks=404,low_ticks=396,close_ticks=400,
                volume=3,seconds=30,finalized=True)],now=close,evidence_ref="synthetic_only")
            return s.resume_snapshot(),close
    def test_database_readonly_recovery_and_clock(self):
        expected,close=self.make_database()
        before=self.db.read_bytes()
        r=inspect(**dict(self.args,now=close))
        self.assertTrue(r["database_content_validated"])
        self.assertEqual(r["database_snapshot"],expected)
        self.assertEqual(expected["accepted_bars"],2)
        self.assertEqual(expected["recovery_count"],1)
        self.assertEqual(self.db.read_bytes(),before)
        self.assertEqual(list(self.root.glob("capture.db*")),[self.db])
        r=inspect(**dict(self.args,now=close-timedelta(seconds=1)))
        self.assertIn("database_receipt_clock_ahead",r["blockers"])
        self.assertEqual(self.db.read_bytes(),before)
    def test_database_corruption_foreign_and_sidecar(self):
        import sqlite3
        _,close=self.make_database()
        args=dict(self.args,now=close)
        with self.assertRaisesRegex(ValueError,"configuration mismatch"):
            inspect(**dict(args,day=date(2026,12,9)))
        side=self.root/"capture.db-journal";side.touch()
        with self.assertRaisesRegex(ValueError,"sidecar"):inspect(**args)
        side.unlink()
        from contextlib import closing
        with closing(sqlite3.connect(self.db)) as c:
            with c:c.execute("UPDATE observer_events SET row_hash='bad' WHERE seq=1")
        before=self.db.read_bytes()
        with self.assertRaisesRegex(ValueError,"journal integrity"):inspect(**args)
        self.assertEqual(self.db.read_bytes(),before)
    def test_database_halt_and_changed_checkpoint(self):
        from fede_live_observer_store import ObserverStore
        _,close=self.make_database()
        cfg=dict(day=self.args["day"],session="NY_AM",feed_id=FEED,contract="MNQZ2026",input_kind="external_unverified")
        argv=["capture","--db",str(self.db),"--spool",str(self.spool),"--permission",str(self.permission),
            "--day","2026-12-10","--session","NY_AM","--contract","MNQZ2026","--steps","1"]
        def mutate(**kw):
            r=inspect(**kw)
            with ObserverStore(self.db,**cfg) as s:s.halt_transport("invalid_platform_message")
            return r
        with patch("fede_ninjatrader_capture.datetime") as dt,patch("fede_ninjatrader_capture.NinjaTraderSpool") as spool,patch("fede_ninjatrader_preflight.inspect",side_effect=mutate),patch.object(sys,"argv",argv):
            dt.now.return_value=close
            with self.assertRaisesRegex(ValueError,"checkpoint changed"):main()
            spool.assert_not_called()
        r=inspect(**dict(self.args,now=close))
        self.assertIn("database_requires_manual_reconciliation",r["blockers"])

    def test_expanded_capture_output_and_recovery_exclusion(self):
        from fede_2026_bound_context_review import digest
        o,h=self.history_fixture();path=self.root/"history.json";path.write_text(json.dumps(h))
        argv=["capture","--db",str(self.db),"--spool",str(self.spool),"--permission",str(self.permission),
            "--day","2026-12-10","--session","NY_AM","--contract","MNQZ2026","--htf-history",str(path),
            "--steps","3","--expanded-m1"]
        accepted=lambda t:dict(status="accepted",observation=dict(payload=dict(cut=t.isoformat())))
        review_row=dict(record_id="fixture",status="abstain_or_review",source_model=None,execution_authorized=False,trade_signal=False)
        with patch("fede_ninjatrader_capture.datetime") as dt,patch("fede_ninjatrader_capture.ObserverStore") as store,patch("fede_ninjatrader_capture.NinjaTraderSpool"),patch("fede_ninjatrader_capture.Supervisor") as sup,patch("fede_ninjatrader_capture.observer_m1_review",return_value=[review_row]) as review,patch("builtins.print") as printed,patch("fede_ninjatrader_capture.time.sleep"),patch.object(sys,"argv",argv):
            dt.now.return_value=o.start+timedelta(seconds=2)
            dt.fromisoformat.side_effect=datetime.fromisoformat
            s=store.return_value.__enter__.return_value;s.count=0;s.halt=None
            sup.return_value.step.side_effect=[accepted(o.start),dict(status="recovered"),accepted(o.start+timedelta(minutes=1))]
            main()
            self.assertEqual(review.call_count,2)
            self.assertFalse(review.call_args_list[0].kwargs["include_trigger_context"])
            self.assertTrue(review.call_args_list[1].kwargs["include_trigger_context"])
            reports=[json.loads(c.args[0]) for c in printed.call_args_list]
            self.assertEqual([r["expanded_context_available"] for r in reports],[False,False,True])
            self.assertEqual([r["m1_review_candidates"] for r in reports],[1,0,1])
            for r in reports:self.assertEqual(r["m1_reviews_sha256"],digest(r["m1_reviews"]))
            self.assertTrue(all(not r["execution_authorized"] for r in reports))

    def test_review_step_rejects_authorization(self):
        from fede_ninjatrader_capture import review_step
        o,h=self.history_fixture()
        result=dict(status="accepted",observation=dict(payload=dict(cut=(o.start+timedelta(minutes=1)).isoformat())))
        row=dict(status="abstain_or_review",source_model=None,execution_authorized=True,trade_signal=False)
        with patch("fede_ninjatrader_capture.observer_m1_review",return_value=[row]):
            with self.assertRaisesRegex(ValueError,"Unexpected M1 authorization"):
                review_step(result,prefix_rows=[],history=h,expanded=True)

    def test_compact_expanded_capture(self):
        from fede_2026_bound_context_review import digest
        o,h=self.history_fixture();path=self.root/"history.json";path.write_text(json.dumps(h))
        folder=self.root/"reviews";folder.mkdir()
        argv=["capture","--db",str(self.db),"--spool",str(self.spool),"--permission",str(self.permission),
            "--day","2026-12-10","--session","NY_AM","--contract","MNQZ2026","--htf-history",str(path),
            "--steps","2","--expanded-m1","--review-dir",str(folder)]
        row=dict(record_id="fixture",status="abstain_or_review",source_model=None,execution_authorized=False,trade_signal=False)
        result=dict(status="accepted",observation=dict(payload=dict(cut=(o.start+timedelta(minutes=1)).isoformat())))
        with patch("fede_ninjatrader_capture.datetime") as dt,patch("fede_ninjatrader_capture.ObserverStore") as store,patch("fede_ninjatrader_capture.NinjaTraderSpool"),patch("fede_ninjatrader_capture.Supervisor") as sup,patch("fede_ninjatrader_capture.observer_m1_review",return_value=[row]),patch("builtins.print") as printed,patch("fede_ninjatrader_capture.time.sleep"),patch.object(sys,"argv",argv):
            dt.now.return_value=o.start+timedelta(seconds=2);dt.fromisoformat.side_effect=datetime.fromisoformat
            s=store.return_value.__enter__.return_value;s.count=0;s.halt=None
            sup.return_value.step.side_effect=[result,dict(status="recovered")]
            main()
            a,b=[json.loads(c.args[0]) for c in printed.call_args_list]
            self.assertNotIn("m1_reviews",a)
            self.assertEqual(a["m1_reviews_sha256"],digest([row]))
            self.assertEqual(json.loads((folder/a["m1_review_file"]).read_bytes()),[row])
            self.assertIsNone(b["m1_review_file"])
            self.assertEqual(len(list(folder.iterdir())),1)
