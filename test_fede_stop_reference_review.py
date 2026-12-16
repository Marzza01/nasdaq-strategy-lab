import unittest
from copy import deepcopy
from datetime import datetime,timedelta,timezone
from fede_stop_reference_review import review,digest

ORIGIN=datetime(2026,8,20,13,30,tzinfo=timezone.utc)


def fixture(side,cadence,selection=4):
    step=timedelta(seconds=cadence)
    values=[(100,104,97,102),(103,105,100,104),(103,104,100,103),
            (103,104,99,102),(97,98,96,97),(98,101,97,100)]
    if side==-1:values=[(200-o,200-l,200-h,200-c) for o,h,l,c in values]
    return dict(bars=[dict(timestamp=ORIGIN+i*step,open=o,high=h,low=l,close=c)
                      for i,(o,h,l,c) in enumerate(values)],cut=ORIGIN+6*step,
                side=side,cadence_seconds=cadence,reference_id="declared",reference_ticks=100,
                reference_available_at=ORIGIN+2*step,selected_at=ORIGIN+selection*step,
                entry_ticks=100+side*4,buffer_ticks=2,stop_ticks=100-side*2)


class StopReviewTests(unittest.TestCase):
    def test_event_clocks_and_buffer(self):
        for side in (-1,1):
            for cadence in (30,60):
                for selection in (2,3,4,5,6):
                    with self.subTest(side=side,cadence=cadence,selection=selection):
                        q=fixture(side,cadence,selection);before=deepcopy(q);r=review(**q);self.assertEqual(q,before)
                        step=timedelta(seconds=cadence)
                        for name,ends in (("reference",(3,3,4,5)),("buffered_stop",(5,5,5,5))):
                            events=r["observations"][name]["events"]
                            for label,end in zip(("first_threshold_at","first_contact_at","first_strict_wick_at","first_strict_close_at"),ends):
                                e=events[label];self.assertEqual(e["at"],(ORIGIN+end*step).isoformat())
                                self.assertEqual(e["relation"],"before_selection" if end<selection else "at_selection" if end==selection else "after_selection")
                                self.assertEqual(e["observed_by_selection"],end<=selection)
                        self.assertEqual(r["risk_distance_ticks"],6)
                        self.assertFalse(r["stop_fill_confirmed"]);self.assertFalse(r["execution_authorized"])
                        self.assertEqual(r["review_sha256"],digest({k:v for k,v in r.items() if k!="review_sha256"}))
    def test_gap_through_and_prefix_reproduction(self):
        for side in (-1,1):
            for cadence in (30,60):
                q=fixture(side,cadence);step=timedelta(seconds=cadence)
                # Last two bars remain entirely beyond the buffered stop until final contact.
                q["bars"][4].update(dict(zip(("open","high","low","close"),(96,97,95,96) if side==1 else (104,105,103,104))))
                r=review(**q);e=r["observations"]["buffered_stop"]["events"]
                self.assertEqual(e["first_threshold_at"]["at"],(ORIGIN+5*step).isoformat())
                self.assertEqual(e["first_contact_at"]["at"],(ORIGIN+6*step).isoformat())
                p=dict(q,bars=q["bars"][:4],cut=q["selected_at"]);a=review(**p)
                self.assertEqual(a["prefix_sha256"],r["selection_prefix_sha256"])
                for name in a["observations"]:
                    for k,v in a["observations"][name]["events"].items():
                        later=r["observations"][name]["events"][k]
                        self.assertEqual(v["at"],later["at"] if later["observed_by_selection"] else None)
    def test_invalid_inputs(self):
        q=fixture(1,60)
        for patch in (dict(side=True),dict(cadence_seconds=15),dict(buffer_ticks=-1),dict(buffer_ticks=True),
                      dict(stop_ticks=99),dict(entry_ticks=98),dict(reference_id=""),dict(reference_ticks=100.0),
                      dict(reference_available_at=ORIGIN+timedelta(minutes=5)),dict(selected_at=ORIGIN),
                      dict(selected_at=ORIGIN+timedelta(minutes=7)),dict(cut=ORIGIN+timedelta(minutes=5)),
                      dict(selected_at=q["selected_at"].replace(tzinfo=None))):
            with self.subTest(patch=patch),self.assertRaises(ValueError):review(**dict(q,**patch))
        for key,value in (("timestamp",ORIGIN),("low",105),("close",True)):
            p=deepcopy(q);p["bars"][2][key]=value
            with self.subTest(key=key),self.assertRaises(ValueError):review(**p)

if __name__=="__main__":unittest.main()
