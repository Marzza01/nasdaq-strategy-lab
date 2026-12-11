import unittest
from datetime import datetime,timedelta
from fede_2026_asia_pm_candidates import DATA,load,contiguous
from fede_2026_source_schedule import NY
from fede_b2026_bracket_replay import Bar
from fede_historical_geometry import events
from fede_2026_bound_context_review import digest
from fede_2026_m1_stop_geometry import inventory,bind_stop

class StopGeometryTests(unittest.TestCase):
    def test_source_case(self):
        origin=datetime(2026,8,17,7,30,tzinfo=NY)
        raw=contiguous(load(DATA),origin,123)
        bars=[Bar(b["timestamp"],b["open"],b["high"],b["low"],b["close"]) for b in raw]
        for n,idx in ((121,116),(123,116),(123,121)):
            bs=bars[:n];cut=origin+timedelta(minutes=n);ev=events(bs,60)
            g=next(e for e in ev if e["kind"]=="fvg_formed" and e["reference_index"]==idx)
            i=dict(gap_index=idx,side=-1,gap_formed_at=g["available_at"],cut=cut.isoformat())
            c=dict(identity=i,record_id=digest(i),gap=g,comparators=sorted(e["kind"] for e in ev if
                e["reference_index"]==idx and e["index"]==n-1 and e["kind"].startswith("ifvg_first_")))
            inv=inventory(bars=bs,cut=cut,candidate=c)
            refs=inv["references"]
            self.assertEqual(len({r["reference_id"] for r in refs}),len(refs))
            self.assertTrue(all(datetime.fromisoformat(r["available_at"])<=cut for r in refs))
            self.assertEqual(next(r["price_ticks"] for r in refs if r["kind"]=="opening_to_cut_extreme"),
                round(max(b.high for b in bs[120:])*4))
            self.assertTrue(any(r["kind"]=="poi_upper" and r["provenance"]["timeframe_minutes"]==30 for r in refs))
            self.assertEqual(any(r["kind"]=="first_strict_close_observed_at_bar_extreme" for r in refs),n==123)
            self.assertIsNone(inv["source_stop_selected"])
            with self.assertRaises(ValueError):inventory(bars=bs,cut=cut-timedelta(minutes=1),candidate=c)
    def test_directional_buffer(self):
        for side in (-1,1):
            inv=dict(side=side,references=[dict(reference_id="r",price_ticks=400)])
            entry=400+side*8;stop=400-side*2
            self.assertEqual(bind_stop(inv,reference_id="r",buffer_ticks=2,entry_ticks=entry,stop_ticks=stop)["risk_distance_ticks"],10)
            for bad in (-1,True,1.5):
                with self.assertRaises(ValueError):bind_stop(inv,reference_id="r",buffer_ticks=bad,entry_ticks=entry,stop_ticks=stop)
            with self.assertRaises(ValueError):bind_stop(inv,reference_id="foreign",buffer_ticks=2,entry_ticks=entry,stop_ticks=stop)
            with self.assertRaises(ValueError):bind_stop(inv,reference_id="r",buffer_ticks=2,entry_ticks=entry,stop_ticks=stop+1)
