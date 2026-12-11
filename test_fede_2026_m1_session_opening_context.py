import unittest
from copy import deepcopy
from datetime import date,datetime,timedelta
from fede_live_observer import Observer
from fede_2026_asia_pm_candidates import DATA,load,contiguous
from fede_2026_bound_context_review import digest
from fede_2026_model_review_contract import observer_m1_review,htf_history_ranges
from fede_2026_m1_abstention_review import review

class ExpandedOpeningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        o=Observer(day=date(2026,8,20),session="NY_AM",feed_id="fixture",
            contract="MNQU2026",input_kind="offline_replay")
        data=load(DATA);raw=contiguous(data,o.prefix_start,131)
        # Artificial subdivision preserves minute OHLC only, not native 30s evidence.
        for b in raw:
            t=b["timestamp"];op,hi,lo,cl=[round(b[k]*4) for k in ("open","high","low","close")]
            for j,prices in enumerate(((op,hi,lo,cl),(cl,cl,cl,cl))):
                start=t+timedelta(seconds=30*j)
                out=o.ingest(dict(start=start,received_at=start+timedelta(seconds=30),
                    **dict(zip(("open_ticks","high_ticks","low_ticks","close_ticks"),prices)),
                    volume=1,feed_id="fixture",contract="MNQU2026"))
        cls.output=out;cls.rows=o.rows;cls.origin=o.prefix_start
        cls.rid=next(c["record_id"] for ob in out["payload"]["observations"] if ob["cadence"]==60
            for c in ob["candidate_geometry"] if c["identity"]["gap_index"]==126 and c["identity"]["side"]==-1)
        rows=[]
        for start,end in htf_history_ranges(o.prefix_start,5):
            part=contiguous(data,start,int((end-start)/timedelta(minutes=1)))
            if part is None:raise ValueError("Missing fixture history")
            rows.extend([[b["timestamp"].isoformat(),*[round(b[k]*4) for k in ("open","high","low","close")]] for b in part])
        hp=dict(config_sha256=o.config_sha256,input_kind="offline_replay",feed_id="fixture",contract="MNQU2026",
            provenance="continuous_archive_unverified_contract",available_at=o.prefix_start.isoformat(),
            prefix_start=o.prefix_start.isoformat(),minutes=rows)
        cls.history=dict(payload=hp,payload_sha256=digest(hp))
    def row(self,h):
        return next(r for r in observer_m1_review(self.output,prefix_rows=self.rows,htf_history=h) if r["record_id"]==self.rid)
    def test_source_case_and_identity(self):
        short=self.row(None);long=self.row(self.history);x=long["expanded_opening_context"]
        self.assertNotIn("expanded_opening_context",short)
        for k in ("record_id","observer_payload_sha256","ifvg_chronology","opening_liquidity","opening_poi","opening_sequence","approach_path","source_conditions","status"):
            self.assertEqual(short[k],long[k])
        self.assertEqual(x["prepended_minutes"],810)
        self.assertEqual(x["expanded_gap_index"],936)
        self.assertEqual(x["record_id"],self.rid)
        self.assertEqual(x["opening_sequence"]["summary"]["first_strict_close"]["all_completed_before_trigger_bar"],33)
        self.assertEqual(short["opening_sequence"]["summary"]["first_strict_close"]["all_completed_before_trigger_bar"],0)
        self.assertTrue(x["history_declared_available_at_trigger"]["first_wick"])
        self.assertFalse(x["execution_authorized"])
        self.assertNotIn("session_prefix",long["htf_context"])
        a=review(output=self.output,prefix_rows=self.rows,record_id=self.rid)
        b=review(output=self.output,prefix_rows=self.rows,record_id=self.rid,htf_history=self.history)
        flag="prior_completed_joint_sequence_not_observed_at_current_trigger"
        self.assertIn(flag,a["geometry_diagnostics"])
        self.assertNotIn(flag,b["geometry_diagnostics"])
        self.assertEqual(b["opening_diagnostic_scope"],"bound_current_session")
        self.assertEqual(a["source_condition_states"],b["source_condition_states"])
        self.assertFalse(b["execution_authorized"])
    def test_history_guards(self):
        bad=deepcopy(self.history);bad["payload"]["minutes"].pop()
        with self.assertRaises(ValueError):self.row(bad)
        bad["payload_sha256"]=digest(bad["payload"])
        with self.assertRaises(ValueError):self.row(bad)
        bad=deepcopy(self.history);bad["payload"]["available_at"]=(datetime.fromisoformat(self.output["payload"]["cut"])+timedelta(seconds=1)).isoformat()
        bad["payload_sha256"]=digest(bad["payload"])
        with self.assertRaises(ValueError):self.row(bad)

    def test_earlier_trigger_late_history(self):
        from fede_2026_m1_session_opening_context import project
        from fede_2026_model_review_contract import m1_ifvg_chronology,stamp
        from fede_b2026_bracket_replay import Bar
        from fede_historical_geometry import events
        from fede_2026_source_schedule import NY
        origin=datetime(2026,8,16,18,tzinfo=NY)
        raw=contiguous(load(DATA),origin,933)
        raw=[dict(b,timestamp=stamp(b["timestamp"])) for b in raw]
        bars=[Bar(b["timestamp"],b["open"],b["high"],b["low"],b["close"]) for b in raw[810:]]
        cut=bars[-1].start+timedelta(minutes=1);idx=116;ev=events(bars,60)
        gap=next(g for g in ev if g["kind"]=="fvg_formed" and g["reference_index"]==idx)
        ident=dict(gap_index=idx,side=-1,gap_formed_at=gap["available_at"],cut=cut.isoformat())
        c=dict(identity=ident,record_id=digest(ident),gap=gap,comparators=["ifvg_first_strict_close"])
        chrono=m1_ifvg_chronology(bars=bars,cut=cut,candidate=c)
        args=dict(current_session=raw,minute_prefix=bars,cut=cut,candidate=c,chronology=chrono,
            history_sha256="fixture",history_available_at=cut.isoformat())
        x=project(**args)
        self.assertFalse(x["history_declared_available_at_trigger"]["first_wick"])
        self.assertTrue(x["history_declared_available_at_trigger"]["first_strict_close"])
        self.assertTrue(x["earlier_geometry_is_retrospective_if_history_unavailable"])
        self.assertEqual(x["record_id"],c["record_id"])
        bad=deepcopy(args);bad["current_session"][-1]["close"]+=.25
        with self.assertRaises(ValueError):project(**bad)
