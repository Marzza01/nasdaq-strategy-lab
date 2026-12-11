import unittest
from datetime import datetime,timedelta
from copy import deepcopy
from fede_2026_m1_trigger_session_context import reconstruct,from_observer
from fede_2026_m1_session_opening_context import project
from fede_2026_bound_context_review import digest
from fede_2026_model_review_contract import stamp,m1_ifvg_chronology
from fede_2026_asia_pm_candidates import DATA,load,contiguous
from fede_b2026_bracket_replay import Bar
from fede_historical_geometry import events
from fede_2026_source_schedule import NY

W="first_wick_observed_at"
C="first_strict_close_observed_at"

class TriggerSessionTests(unittest.TestCase):
    def test_separate_prefixes_and_late_history(self):
        origin=datetime(2026,8,16,18,tzinfo=NY)
        raw=[dict(b,timestamp=stamp(b["timestamp"])) for b in contiguous(load(DATA),origin,933)]
        bars=[Bar(b["timestamp"],b["open"],b["high"],b["low"],b["close"]) for b in raw[810:]]
        cut=bars[-1].start+timedelta(minutes=1);idx=116
        gap=next(g for g in events(bars,60) if g["kind"]=="fvg_formed" and g["reference_index"]==idx)
        ident=dict(gap_index=idx,side=-1,gap_formed_at=gap["available_at"],cut=cut.isoformat())
        c=dict(identity=ident,record_id=digest(ident),gap=gap,comparators=["ifvg_first_strict_close"])
        chrono=m1_ifvg_chronology(bars=bars,cut=cut,candidate=c)
        args=dict(current_session=raw,minute_prefix=bars,cut=cut,candidate=c,chronology=chrono,
            history_sha256="fixture",history_available_at=bars[0].start.isoformat())
        result=reconstruct(**args)
        w,cl=(result["snapshots"][k] for k in (W,C))
        self.assertEqual(w["expanded_minutes"],931)
        self.assertEqual(cl["expanded_minutes"],933)
        self.assertEqual(datetime.fromisoformat(w["cut"]).astimezone(NY).strftime("%H:%M"),"09:31")
        self.assertEqual(datetime.fromisoformat(cl["cut"]).astimezone(NY).strftime("%H:%M"),"09:33")
        self.assertIsNone(w["chronology"][C])
        self.assertEqual(cl["chronology"],chrono)
        self.assertEqual(w["original_record_id"],c["record_id"])
        self.assertNotEqual(w["reconstructed_identity_sha256"],c["record_id"])
        self.assertEqual(cl["reconstructed_identity_sha256"],c["record_id"])
        for s in (w,cl):
            self.assertEqual(s["snapshot_sha256"],digest({k:v for k,v in s.items() if k!="snapshot_sha256"}))
            self.assertFalse(s["geometry"]["execution_authorized"])
        self.assertFalse(w["geometry"]["opening_sequence"]["summary"]["first_strict_close"]["trigger_observed"])
        expected=project(**args);expected.pop("record_id")
        self.assertEqual(cl["geometry"],expected)
        # Reconstruct from an independently truncated decision, not just the
        # later review; the earlier geometry must be identical.
        n=w["completed_minutes"];early_cut=datetime.fromisoformat(w["cut"])
        early_identity=dict(ident,cut=w["cut"])
        early_candidate=dict(c,identity=early_identity,record_id=digest(early_identity),comparators=["ifvg_first_wick"])
        early_bars=bars[:n]
        early=reconstruct(**dict(args,current_session=raw[:810+n],minute_prefix=early_bars,
            cut=early_cut,candidate=early_candidate,
            chronology=m1_ifvg_chronology(bars=early_bars,cut=early_cut,candidate=early_candidate)))
        self.assertIsNone(early["snapshots"][C])
        self.assertEqual(early["snapshots"][W]["geometry"],w["geometry"])
        self.assertEqual(early["snapshots"][W]["chronology"],w["chronology"])
        late=reconstruct(**dict(args,history_available_at=cut.isoformat()))["snapshots"]
        self.assertEqual(late[W]["status"],"history_not_declared_available_at_trigger")
        self.assertIsNone(late[W]["geometry"])
        self.assertEqual(late[C]["status"],"completed_prefix_geometry_only")
        bad=deepcopy(args);bad["current_session"][-1]["close"]+=.25
        with self.assertRaises(ValueError):reconstruct(**bad)

    def test_same_bar_and_bound_history(self):
        from test_fede_2026_m1_session_opening_context import ExpandedOpeningTests
        ExpandedOpeningTests.setUpClass()
        x=ExpandedOpeningTests
        args=dict(output=x.output,prefix_rows=x.rows,record_id=x.rid,htf_history=x.history)
        r=from_observer(**args)
        w,cl=(r["snapshots"][k] for k in (W,C))
        self.assertEqual(w["cut"],cl["cut"])
        self.assertEqual(w["geometry"],cl["geometry"])
        self.assertEqual(w["expanded_minutes"],941)
        self.assertNotEqual(w["snapshot_sha256"],cl["snapshot_sha256"])
        self.assertEqual(cl["geometry"]["opening_sequence"]["summary"]["first_strict_close"]["all_completed_before_trigger_bar"],33)
        self.assertFalse(r["actual_receipt_authenticated"])
        bad=deepcopy(args);bad["htf_history"]["payload"]["minutes"].pop()
        with self.assertRaises(ValueError):from_observer(**bad)
        with self.assertRaises(ValueError):from_observer(**dict(args,htf_history=None))

    def test_preopening_wick_kept_without_opening_projection(self):
        origin=datetime(2026,9,15,18,tzinfo=NY)
        raw=contiguous(load(DATA),origin,1020)
        bars=[Bar(b["timestamp"],b["open"],b["high"],b["low"],b["close"]) for b in raw[810:]]
        ev=events(bars,60)
        wick={e["reference_index"]:e for e in ev if e["kind"]=="ifvg_first_wick"}
        close=next(e for e in ev if e["kind"]=="ifvg_first_strict_close" and e["reference_index"] in wick
            and wick[e["reference_index"]]["index"]<119<=e["index"]<209)
        idx=close["reference_index"];n=close["index"]+1;bars=bars[:n];raw=raw[:810+n]
        cut=bars[-1].start+timedelta(minutes=1)
        gap=next(e for e in ev if e["kind"]=="fvg_formed" and e["reference_index"]==idx)
        ident=dict(gap_index=idx,side=close["side"],gap_formed_at=gap["available_at"],cut=cut.isoformat())
        c=dict(identity=ident,record_id=digest(ident),gap=gap,comparators=["ifvg_first_strict_close"])
        chrono=m1_ifvg_chronology(bars=bars,cut=cut,candidate=c)
        result=reconstruct(current_session=raw,minute_prefix=bars,cut=cut,candidate=c,chronology=chrono,
            history_sha256="fixture",history_available_at=bars[0].start.isoformat())
        w,cl=(result["snapshots"][k] for k in (W,C))
        self.assertEqual(w["status"],"outside_current_source_window")
        self.assertEqual(w["cut"],chrono[W])
        self.assertIsNone(w["geometry"])
        self.assertEqual(cl["status"],"completed_prefix_geometry_only")
        self.assertFalse(result["execution_authorized"])
