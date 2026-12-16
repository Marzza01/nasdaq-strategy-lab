import unittest
from copy import deepcopy
from datetime import datetime, timedelta, timezone
from fede_m1_stop_attachment import project

ORIGIN = datetime(2026,8,17,13,30,tzinfo=timezone.utc)
MIN = timedelta(minutes=1)


def fixture(side, expanded, known):
    rows = [(103,105,100,104),(103,104,100,103),(103,104,99,102),
            (97,98,96,97),(98,101,97,100),(103,104,102,103)]
    if side == -1:
        rows = [(200-o,200-l,200-h,200-c) for o,h,l,c in rows]
    bars = [dict(timestamp=ORIGIN+i*MIN,open=o,high=h,low=l,close=c)
            for i,(o,h,l,c) in enumerate(rows)]
    geom = ORIGIN+MIN
    ref = dict(reference_id="ref",price_ticks=100,available_at=(max(geom,known) if expanded else geom).isoformat())
    stop = dict(reference=ref,price_ticks=100-side*2,buffer_ticks=2,risk_distance_ticks=6)
    d = dict(known_at=(ORIGIN+6*MIN).isoformat(),history_sha256="history" if expanded else None,structural_stop=stop)
    if expanded:
        ref["geometry_available_at"] = geom.isoformat()
        stop.update(scope="bound_current_session",history_sha256="history")
    return dict(bars=bars,declaration=d,risk=dict(side=side,entry_ticks=100+side*4,initial_stop_ticks=100-side*2),scope="bound_current_session" if expanded else "observer_prefix",history_available_at=known if expanded else None)


class StopAttachmentTests(unittest.TestCase):
    def test_local_scope(self):
        for side in (-1,1):
            q=fixture(side,False,None);before=deepcopy(q);r=project(**q)
            self.assertEqual(q,before)
            self.assertEqual(r["retrospective_geometry"],r["after_declared_availability"])
            self.assertEqual(r["after_declared_availability"]["risk_distance_ticks"],6)
            self.assertFalse(r["after_declared_availability"]["stop_fill_confirmed"])
    def test_expanded_availability_boundary(self):
        for side in (-1,1):
            for seconds in (0,60,150,180,240,360):
                with self.subTest(side=side,seconds=seconds):
                    known=ORIGIN+timedelta(seconds=seconds);q=fixture(side,True,known);r=project(**q)
                    start=max(60,((seconds+59)//60)*60)
                    self.assertEqual(r["observation_start_at"],(ORIGIN+timedelta(seconds=start)).isoformat())
                    self.assertEqual(r["reference_available_at"],max(ORIGIN+MIN,known).isoformat())
                    past=r["retrospective_geometry"]["observations"]["reference"]["events"]["first_threshold_at"]
                    self.assertEqual(past["at"],(ORIGIN+2*MIN).isoformat())
                    now=r["after_declared_availability"]["observations"]["reference"]["events"]["first_threshold_at"]
                    expected=next((ORIGIN+i*MIN for i in (2,3,4,5) if i*60>start),None)
                    self.assertEqual(now["at"],None if expected is None else expected.isoformat())
                    self.assertTrue(r["retrospective_events_are_not_timely_evidence"])
    def test_reject_binding_and_scope_errors(self):
        q=fixture(1,True,ORIGIN+3*MIN)
        for key,value in (("scope","observer_prefix"),("history_available_at",None),("history_available_at",ORIGIN+4*MIN)):
            with self.subTest(key=key,value=value),self.assertRaises(ValueError):project(**dict(q,**{key:value}))
        for key,value in (("history_sha256","foreign"),("risk_distance_ticks",7),("price_ticks",99)):
            p=deepcopy(q);p["declaration"]["structural_stop"][key]=value
            with self.subTest(key=key),self.assertRaises(ValueError):project(**p)
        p=deepcopy(q);del p["declaration"]["structural_stop"]
        with self.assertRaisesRegex(ValueError,"structural stop required"):project(**p)
        p=deepcopy(q);p["bars"]=p["bars"][1:];p["bars"][1]["timestamp"]+=MIN
        with self.assertRaises(ValueError):project(**p)

if __name__=="__main__":unittest.main()
